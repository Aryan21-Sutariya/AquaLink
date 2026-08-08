import os
import sys
import asyncio
from datetime import datetime, timedelta, timezone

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
    # Instantiate manager forcing start position rigidly to Key 2 (Index 1) safely dodging exhausted Key 1 constraints.
    key_manager = StormglassKeyManager(start_index=1)
    
    region_config = MARINE_REGIONS['indian_ocean']
    lat = region_config['latitude']
    lon = region_config['longitude']
    region_name = region_config['display_name']
    
    end_date = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    start_date = end_date - timedelta(days=10)
    
    start_str = start_date.isoformat().replace("+00:00", "")
    if not start_str.endswith('Z'): start_str += "Z"
    
    end_str = end_date.isoformat().replace("+00:00", "")
    if not end_str.endswith('Z'): end_str += "Z"

    db = SessionLocal()
    
    try:
        region = db.query(Region).filter(Region.name == region_name).first()
        if not region:
            region = Region(name=region_name, description=region_config['reasoning'])
            db.add(region)
            db.commit()
            db.refresh(region)
            print(f"Created isolated test region {region_name} (ID: {region.id})")
        
        req_count = 0 
        
        # Pull key explicitly via safe label parsing so we never log keys directly natively.
        w_key = key_manager.get_available_key()
        w_label = next((t["env_name"] for t in key_manager._keys if t["value"] == w_key), "Unknown")
        print(f"Fetching Weather via {w_label} ({start_str} to {end_str})")
        weather_data = await fetch_weather(lat, lon, start_str, end_str, w_key)
        req_count += 1
        
        b_key = key_manager.get_available_key()
        b_label = next((t["env_name"] for t in key_manager._keys if t["value"] == b_key), "Unknown")
        print(f"Fetching Bio via {b_label}...")
        bio_data = await fetch_bio(lat, lon, start_str, end_str, b_key)
        req_count += 1
        
        print("Merging...")
        merged_data = merge_observations(weather_data, bio_data)
        
        print("Storing...")
        db_results = store_observations(db, merged_data, region.id, lat, lon)
        
        print("--- Execution Summary ---")
        print(f"API Keys Consumed: Weather: {w_label} | Bio: {b_label}")
        print(f"Total External API Requests Fired: {req_count}")
        print(f"Weather Rows Evaluated: {len(weather_data)}")
        print(f"Bio Rows Evaluated: {len(bio_data)}")
        print(f"Merged Time-slices Compiled: {len(merged_data)}")
        print(f"Records Added to PostgreSQL via SQLAlchemy: {db_results['inserted']}")
        print(f"Records Skipped based on preexisting coordinates/timestamp duplication checks: {db_results['skipped_duplicates']}")
        
        print("\n--- Deep Database Introspection: Indian Ocean Region ---")
        total = db.query(MarineObservation).filter(MarineObservation.region_id == region.id).count()
        if total > 0:
            mint = db.query(func.min(MarineObservation.timestamp)).filter(MarineObservation.region_id == region.id).scalar()
            maxt = db.query(func.max(MarineObservation.timestamp)).filter(MarineObservation.region_id == region.id).scalar()
            has_temp = db.query(MarineObservation).filter(MarineObservation.region_id == region.id, MarineObservation.temperature != None).count()
            has_sal = db.query(MarineObservation).filter(MarineObservation.region_id == region.id, MarineObservation.salinity != None).count()
            has_ph = db.query(MarineObservation).filter(MarineObservation.region_id == region.id, MarineObservation.ph != None).count()
            has_do = db.query(MarineObservation).filter(MarineObservation.region_id == region.id, MarineObservation.dissolved_oxygen != None).count()
            has_chlo = db.query(MarineObservation).filter(MarineObservation.region_id == region.id, MarineObservation.chlorophyll != None).count()
            has_wave = db.query(MarineObservation).filter(MarineObservation.region_id == region.id, MarineObservation.wave_height != None).count()
            
            print(f"Total MarineObservations stored exclusively under {region_name}: {total}")
            print(f"Earliest Boundary Timestamp: {mint}")
            print(f"Latest Boundary Timestamp: {maxt}")
            print(f"Populated -> Temperature: {has_temp}, Salinity: {has_sal}, pH: {has_ph}, Dissolved_Oxygen: {has_do}, Chlorophyll: {has_chlo}, Wave_Height: {has_wave}")
            
    except Exception as e:
        print(f"Error encountered legitimately halting extraction safely bounds metrics appropriately: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(run_collector())
