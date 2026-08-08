import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv('.env')

def run():
    url = os.getenv('DATABASE_URL')
    if not url:
        return "No DB URL"
    
    engine = create_engine(url)
    with engine.connect() as conn:
        print("Checking tables...")
        tables = conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema='public';")).fetchall()
        print(f"Tables present: {[t[0] for t in tables]}")
        
        print("\nChecking PostGIS configurations (SRID 4326):")
        cols = conn.execute(text("SELECT f_table_name, f_geometry_column, srid, type FROM geometry_columns WHERE f_table_name IN ('regions', 'marine_observations', 'monitoring_stations', 'species_observations', 'spatial_layers');")).fetchall()
        for col in cols:
            print(f"Table: {col[0]}, Column: {col[1]}, SRID: {col[2]}, Type: {col[3]}")

if __name__ == '__main__':
    run()
