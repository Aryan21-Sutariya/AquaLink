import os
import asyncio
import logging
from datetime import datetime, timezone
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from database.connection import SessionLocal
from database.models import Region
from config.regions import MARINE_REGIONS
from services.stormglass_collector import fetch_weather, fetch_bio, merge_observations, store_observations
from services.stormglass_key_manager import key_manager

logger = logging.getLogger(__name__)

# Tracking mutex to prevent overlapping collection payloads if the API degrades
_is_collecting = False

async def collect_latest_stormglass_data():
    global _is_collecting
    if _is_collecting:
        logger.warning("Stormglass async collection already in progress. Skipping overlapping schedule block.")
        return {"status": "skipped", "reason": "collection_already_in_progress"}
        
    _is_collecting = True
    logger.info("Initializing 15-Minute Stormglass Background Collection.")
    print("[SCHEDULER] Collection cycle started")
    
    db = SessionLocal()
    
    try:
        from datetime import timedelta
        from sqlalchemy import func
        from database.models import MarineObservation
        now = datetime.now(timezone.utc)
        target_hour = now.replace(minute=0, second=0, microsecond=0)
        
        start_date = now - timedelta(hours=1)
        end_date = target_hour
        
        start_str = start_date.isoformat().replace("+00:00", "")
        if not start_str.endswith('Z'): start_str += "Z"
        
        end_str = end_date.isoformat().replace("+00:00", "")
        if not end_str.endswith('Z'): end_str += "Z"

        for region_key, r_info in MARINE_REGIONS.items():
            region_name = r_info['display_name']
            print(f"[SCHEDULER] Region: {region_name}")
            
            # Upsert DB Region constraints if missing (grace failure)
            region = db.query(Region).filter(Region.name == region_name).first()
            if not region:
                region = Region(name=region_name, description=r_info['reasoning'])
                db.add(region)
                db.commit()
                db.refresh(region)
                
            latest_db_time = db.query(func.max(MarineObservation.timestamp)).filter(MarineObservation.region_id == region.id).scalar()
            
            print(f"[SCHEDULER] Target hour: {target_hour.isoformat()}")
            print(f"[SCHEDULER] Latest DB timestamp: {latest_db_time.isoformat() if latest_db_time else 'None'}")
            
            if latest_db_time and latest_db_time >= target_hour:
                print("[SCHEDULER] Target hour already represented in DB -> skip live collection")
                print("[SCHEDULER] Stormglass request: SKIPPED")
                continue
                
            print("[SCHEDULER] Stormglass request: MADE")
                
            try:
                # Key rotation occurs gracefully here
                api_key = key_manager.get_available_key()
            except Exception as ke:
                logger.error(f"Stormglass scheduler aborted mapping: {ke}")
                continue
                
            lat = r_info['latitude']
            lon = r_info['longitude']
            
            try:
                logger.info(f"Stormglass polling -> {region_name} @ {start_str} to {end_str}")
                weather_data = await fetch_weather(lat, lon, start_str, end_str, api_key)
                bio_data = await fetch_bio(lat, lon, start_str, end_str, api_key)
                
                merged = merge_observations(weather_data, bio_data)
                
                if merged:
                    latest_api_time = max(datetime.fromisoformat(item["time"].replace('Z', '+00:00')) for item in merged)
                else:
                    latest_api_time = None
                    
                print(f"[SCHEDULER] Latest Stormglass timestamp: {latest_api_time.isoformat() if latest_api_time else 'None'}")
                
                live_count = sum(1 for item in merged if (not latest_db_time) or (datetime.fromisoformat(item["time"].replace('Z', '+00:00')) > latest_db_time))
                
                res = store_observations(db, merged, region.id, lat, lon)
                historical_count = max(0, res['inserted'] - live_count)
                
                print(f"[SCHEDULER] New live observation: {'YES' if live_count > 0 else 'NO'}")
                print(f"[SCHEDULER] Historical gaps inserted: {historical_count}")
                print(f"[SCHEDULER] Duplicate observations skipped: {res['skipped_duplicates']}")
                
            except Exception as e:
                err_msg = str(e)
                logger.error(f"[FAILED] {region_name}: {err_msg}")
                # Properly route Stormglass HTTP 429 exhaustion logic without incorrectly blocking 402 empty regions
                if "429" in err_msg:
                    logger.warning(f"Stormglass Exhaustion (HTTP 429). Masking key temporarily.")
                    key_manager.mark_key_rate_limited(api_key)
                continue
                
    except Exception as exc:
        logger.error(f"Global collection scheduler encountered critical error: {exc}")
    finally:
        db.close()
        _is_collecting = False
        logger.info("Stormglass scheduled run concluded.")
    return {"status": "completed"}

_scheduler = None

def init_scheduler():
    global _scheduler
    interval_minutes = int(os.getenv("STORMGLASS_COLLECTION_INTERVAL_MINUTES", "15"))
    logger.info(f"Establishing independent APScheduler Matrix: Interval = {interval_minutes}m")
    
    _scheduler = AsyncIOScheduler()
    _scheduler.add_job(
        collect_latest_stormglass_data,
        IntervalTrigger(minutes=interval_minutes),
        id="aqualink_stormglass_crawler",
        replace_existing=True,
        max_instances=1
    )
    _scheduler.start()

def shutdown_scheduler():
    global _scheduler
    if _scheduler:
        _scheduler.shutdown()
        logger.info("Independent APScheduler shut down securely.")
