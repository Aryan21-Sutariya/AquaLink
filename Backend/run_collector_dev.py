import os
import sys
import asyncio
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from dotenv import load_dotenv

load_dotenv('.env')

from database.connection import SessionLocal
from database.models import Region
from services.stormglass_collector import fetch_weather, fetch_bio, merge_observations, store_observations

async def run_collector():
    api_key = os.getenv('STORMGLASS_API_KEY')
    if not api_key:
        print("Missing API KEY")
        return

    lat = 18.5204
    lon = 72.8500
    region_name = "Arabian Sea"
    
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
            region = Region(name=region_name, description="Test bounds for Phase 2A Stormglass diagnostics.")
            db.add(region)
            db.commit()
            db.refresh(region)
            print(f"Created isolated test region {region_name} (ID: {region.id})")
            
        print(f"Fetching Weather... ({start_str} to {end_str})")
        weather_data = await fetch_weather(lat, lon, start_str, end_str, api_key)
        
        print("Fetching Bio...")
        bio_data = await fetch_bio(lat, lon, start_str, end_str, api_key)
        
        print("Merging...")
        merged_data = merge_observations(weather_data, bio_data)
        
        print("Storing...")
        db_results = store_observations(db, merged_data, region.id, lat, lon)
        
        out = {
            "region": region_name,
            "weather_records": len(weather_data),
            "bio_records": len(bio_data),
            "merged_records": len(merged_data),
            "inserted": db_results["inserted"],
            "updated": 0,
            "skipped_duplicates": db_results["skipped_duplicates"],
            "status": "success"
        }
        
        print(out)
        
    except Exception as e:
        print(f"Error encountered: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(run_collector())
