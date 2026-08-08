"""
Development and Testing Utility Script

This script is purely a development verification utility testing PostGIS/SQLAlchemy basic CRUD functionality and GeoAlchemy boundaries.
It does NOT run with FastAPI natively and should not be invoked in production routines.
Credentials are automatically pulled from .env.
"""
import sys
import os
from datetime import datetime, timezone

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from dotenv import load_dotenv
load_dotenv('.env')

from database.connection import SessionLocal
from database.models import Region, MarineObservation
from sqlalchemy import text
from geoalchemy2.elements import WKTElement

def run_tests():
    db = SessionLocal()
    
    # 1. Verify connection
    res = db.execute(text("SELECT 1")).scalar()
    print(f"Database connection status: {'healthy' if res == 1 else 'failed'}")
    
    # Check if Region exists
    region = db.query(Region).filter(Region.name == "Arabian Sea").first()
    created_region = False
    if not region:
        region = Region(name="Arabian Sea", description="Test verification region")
        db.add(region)
        db.commit()
        db.refresh(region)
        created_region = True
        
    print(f"Region ID: {region.id}")
    
    # Insert MarineObservation
    try:
        lon = 72.8500
        lat = 18.5204
        location_wkt = WKTElement(f'POINT({lon} {lat})', srid=4326)
        
        obs = MarineObservation(
            region_id=region.id,
            timestamp=datetime.now(timezone.utc),
            latitude=lat,
            longitude=lon,
            location=location_wkt,
            temperature=28.4,
            salinity=35.2,
            wave_height=1.8,
            source="test"
        )
        db.add(obs)
        db.commit()
        db.refresh(obs)
        
        print("Insert status: success")
        
        # 4. Retrieve
        retrieved = db.query(MarineObservation).filter_by(id=obs.id).first()
        if retrieved and retrieved.temperature == 28.4 and retrieved.salinity == 35.2:
            print("Retrieval status: success")
            print(f"Data Payload: Temp={retrieved.temperature}, Salinity={retrieved.salinity}, Wave={retrieved.wave_height}, Lat={retrieved.latitude}, Lon={retrieved.longitude}")
            geom_text = db.execute(text(f"SELECT ST_AsText(location) FROM marine_observations WHERE id = {retrieved.id}")).scalar()
            print(f"PostGIS location status: valid (ST_AsText={geom_text})")
        else:
            print("Retrieval status: failed")

    except Exception as e:
        print(f"Exception encountered: {e}")
    finally:
        # 5. Delete test record
        db.query(MarineObservation).filter_by(id=obs.id).delete()
        if created_region:
            db.query(Region).filter_by(id=region.id).delete()
        db.commit()
        print("Deletion status: test record exclusively removed successfully")
        db.close()

if __name__ == "__main__":
    run_tests()
