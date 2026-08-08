import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from dotenv import load_dotenv

load_dotenv('.env')

from database.connection import SessionLocal
from database.models import MarineObservation
from sqlalchemy import func, text

def report():
    db = SessionLocal()
    
    total = db.query(MarineObservation).count()
    
    print(f"Total MarineObservations Inserted: {total}")
    if total > 0:
        mint = db.query(func.min(MarineObservation.timestamp)).scalar()
        maxt = db.query(func.max(MarineObservation.timestamp)).scalar()
        print(f"Earliest Timestamp: {mint}")
        print(f"Latest Timestamp: {maxt}")
        
        has_temp = db.query(MarineObservation).filter(MarineObservation.temperature != None).count()
        has_sal = db.query(MarineObservation).filter(MarineObservation.salinity != None).count()
        has_ph = db.query(MarineObservation).filter(MarineObservation.ph != None).count()
        has_do = db.query(MarineObservation).filter(MarineObservation.dissolved_oxygen != None).count()
        has_chlo = db.query(MarineObservation).filter(MarineObservation.chlorophyll != None).count()
        has_wave = db.query(MarineObservation).filter(MarineObservation.wave_height != None).count()
        
        print(f"Records containing temperature: {has_temp}")
        print(f"Records containing salinity: {has_sal}")
        print(f"Records containing ph: {has_ph}")
        print(f"Records containing dissolved oxygen: {has_do}")
        print(f"Records containing chlorophyll: {has_chlo}")
        print(f"Records containing wave height: {has_wave}")
        
    db.close()

if __name__ == '__main__':
    report()
