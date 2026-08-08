import os
import sys
import asyncio
from datetime import datetime, timezone
import traceback

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from dotenv import load_dotenv

load_dotenv('.env')

from database.connection import SessionLocal
from database.models import Region, MarineObservation
from services.stormglass_collector import fetch_weather, fetch_bio, merge_observations, store_observations
from services.stormglass_key_manager import StormglassKeyManager
from config.regions import MARINE_REGIONS
from sqlalchemy import func

async def run_collector():
    # Forced starting position to Key 2 (Index 1) preventing immediate depletion of Key 1
    key_manager = StormglassKeyManager(start_index=1)
    
    targets = ["pacific_ocean", "atlantic_ocean", "arctic_ocean", "southern_ocean", "mediterranean_sea"]
    
    start_str = "2026-07-29T00:00:00Z"
    end_str = "2026-08-08T00:00:00Z"

    db = SessionLocal()
    total_req_count = 0
    total_inserted = 0
    
    try:
        print("======== PHASE 2D: 5-REGION OBSERVATION SEEDING ========\n")
        
        for t_idx in targets:
            conf = MARINE_REGIONS[t_idx]
            lat = conf['latitude']
            lon = conf['longitude']
            r_name = conf['display_name']
            
            print(f"--- Processing Region: {r_name} ---")
            
            # Ensure DB integration
            region = db.query(Region).filter(Region.name == r_name).first()
            if not region:
                region = Region(name=r_name, description=conf['reasoning'])
                db.add(region)
                db.commit()
                db.refresh(region)
                
            try:
                # WEATHER FETCH 
                w_key = key_manager.get_available_key()
                w_label = next((t["env_name"] for t in key_manager._keys if t["value"] == w_key), "Unknown")
                
                print(f"[{r_name}] Fetching Weather via {w_label}")
                weather_data = await fetch_weather(lat, lon, start_str, end_str, w_key)
                total_req_count += 1
                
                # BIO FETCH
                b_key = key_manager.get_available_key()
                b_label = next((t["env_name"] for t in key_manager._keys if t["value"] == b_key), "Unknown")
                
                print(f"[{r_name}] Fetching Bio via {b_label}")
                bio_data = await fetch_bio(lat, lon, start_str, end_str, b_key)
                total_req_count += 1
                
                # MERGE & STORE
                print(f"[{r_name}] Merging datasets...")
                merged_data = merge_observations(weather_data, bio_data)
                
                db_results = store_observations(db, merged_data, region.id, lat, lon)
                total_inserted += db_results['inserted']
                
                # METRICS LOGGING PER REGION
                print(f"Region: {r_name}")
                print(f"Weather records: {len(weather_data)}")
                print(f"Bio records: {len(bio_data)}")
                print(f"Merged records: {len(merged_data)}")
                print(f"Inserted records: {db_results['inserted']}")
                print(f"Skipped/updated records: {db_results['skipped_duplicates']}")
                
                if merged_data:
                    times = [datetime.fromisoformat(item["time"].replace('Z', '+00:00')) for item in merged_data]
                    print(f"Earliest timestamp: {min(times)}")
                    print(f"Latest timestamp: {max(times)}")
                    
                print(f"Weather success: TRUE (via {w_label})")
                print(f"Bio success: TRUE (via {b_label})\n")
                
            except Exception as loop_e:
                print(f"[{r_name}] FATAL ERROR: Halting ingestion for this region natively. Reason: {loop_e}")
                # We stop processing this specific region explicitly, continuing sequence cautiously
                traceback.print_exc()
                continue
                
        print("======== FINAL GLOBAL SUMMARY ========")
        print(f"Total external Stormglass HTTP requests: {total_req_count} / Expected: {len(targets) * 2}")
        print(f"Total observations inserted dynamically: {total_inserted}")
        
        all_regions = ["Arabian Sea", "Indian Ocean"] + [MARINE_REGIONS[x]["display_name"] for x in targets]
        
        print("\n--- Introspection Across All Associated Geographies ---")
        for final_name in all_regions:
            r = db.query(Region).filter(Region.name == final_name).first()
            if not r: 
                continue
                
            total = db.query(MarineObservation).filter(MarineObservation.region_id == r.id).count()
            mint = db.query(func.min(MarineObservation.timestamp)).filter(MarineObservation.region_id == r.id).scalar()
            maxt = db.query(func.max(MarineObservation.timestamp)).filter(MarineObservation.region_id == r.id).scalar()
            has_temp = db.query(MarineObservation).filter(MarineObservation.region_id == r.id, MarineObservation.temperature != None).count()
            has_wave = db.query(MarineObservation).filter(MarineObservation.region_id == r.id, MarineObservation.wave_height != None).count()
            has_sal = db.query(MarineObservation).filter(MarineObservation.region_id == r.id, MarineObservation.salinity != None).count()
            has_do = db.query(MarineObservation).filter(MarineObservation.region_id == r.id, MarineObservation.dissolved_oxygen != None).count()
            
            print(f"- {final_name}: {total} rows. Temporal limits [{mint} to {maxt}]")
            print(f"    (Populations: Temp={has_temp}, Wave={has_wave}, Sal={has_sal}, DO={has_do})")

    except Exception as e:
        print(f"Critically aborted processing routine: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(run_collector())
