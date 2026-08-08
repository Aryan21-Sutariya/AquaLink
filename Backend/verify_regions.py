import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from dotenv import load_dotenv
load_dotenv('.env')

from database.connection import SessionLocal
from database.models import Region, MarineObservation
from sqlalchemy import func, text

def run():
    db = SessionLocal()
    regions = db.query(Region).order_by(Region.id).all()
    count_arabian = 0
    count_indian = 0
    
    print("--- REGION ANALYSIS ---")
    for r in regions:
        print(f"\nRegion ID: {r.id} | Name: {r.name}")
        if r.name == "Arabian Sea": count_arabian +=1
        if r.name == "Indian Ocean": count_indian +=1
        
        has_boundary = r.boundary is not None
        print(f" Boundary Populated: {has_boundary}")
        if has_boundary:
            srid, gtype = db.execute(text(f"SELECT ST_SRID(boundary), GeometryType(boundary) FROM regions WHERE id = {r.id}")).fetchone()
            print(f" Geometry Type: {gtype}, SRID: {srid}")
        else:
            print(" Geometry Type: N/A, SRID: N/A")
            
        obs_count = db.query(MarineObservation).filter_by(region_id=r.id).count()
        print(f" MarineObservation Count: {obs_count}")
        
        if obs_count > 0:
            mint = db.query(func.min(MarineObservation.timestamp)).filter_by(region_id=r.id).scalar()
            maxt = db.query(func.max(MarineObservation.timestamp)).filter_by(region_id=r.id).scalar()
            print(f" Timestamp Range: {mint} to {maxt}")

    print("\n--- UNIQUENESS CHECKS ---")
    print(f"Arabian Sea Unique: {'YES' if count_arabian == 1 else 'NO (' + str(count_arabian) + ')'}")
    print(f"Indian Ocean Unique: {'YES' if count_indian == 1 else 'NO (' + str(count_indian) + ')'}")

    print("\n--- OBSERVATION COORDINATES ASSOCIATED TO REGIONS ---")
    distinct_coords = db.execute(text(
        "SELECT r.name, m.latitude, m.longitude "
        "FROM marine_observations m "
        "JOIN regions r ON m.region_id = r.id "
        "GROUP BY r.name, m.latitude, m.longitude"
    )).fetchall()
    
    for row in distinct_coords:
        print(f"{row[0]}: Lat {row[1]}, Lon {row[2]}")

if __name__ == '__main__':
    run()
