import os
import httpx
import logging
from datetime import datetime, timezone
from geoalchemy2.elements import WKTElement
from sqlalchemy.orm import Session
from database.models import MarineObservation, Region

logger = logging.getLogger(__name__)

WEATHER_URL = "https://api.stormglass.io/v2/weather/point"
BIO_URL = "https://api.stormglass.io/v2/bio/point"

WEATHER_PARAMS = "waterTemperature,waveHeight,wavePeriod,windSpeed,windDirection,currentSpeed,currentDirection"
BIO_PARAMS = "salinity,ph,chlorophyll,oxygen"

def extract_primary_value(param_data):
    if not isinstance(param_data, dict):
        return None
    # Favor 'sg' (Stormglass unified composite) if available, otherwise fallback to whatever is populated
    return param_data.get('sg') or list(param_data.values())[0] if param_data else None

async def fetch_weather(lat: float, lon: float, start: str, end: str, api_key: str):
    async with httpx.AsyncClient() as client:
        res = await client.get(
            WEATHER_URL,
            params={"lat": lat, "lng": lon, "params": WEATHER_PARAMS, "start": start, "end": end},
            headers={"Authorization": api_key}
        )
        res.raise_for_status()
        return res.json().get("hours", [])

async def fetch_bio(lat: float, lon: float, start: str, end: str, api_key: str):
    async with httpx.AsyncClient() as client:
        res = await client.get(
            BIO_URL,
            params={"lat": lat, "lng": lon, "params": BIO_PARAMS, "start": start, "end": end},
            headers={"Authorization": api_key}
        )
        res.raise_for_status()
        return res.json().get("hours", [])

def merge_observations(weather_data: list, bio_data: list):
    bio_map = {item["time"]: item for item in bio_data}
    merged = []
    
    for w in weather_data:
        t_key = w["time"]
        b = bio_map.get(t_key, {})
        
        merged_item = {
            "time": t_key,
            "waterTemperature": extract_primary_value(w.get("waterTemperature")),
            "waveHeight": extract_primary_value(w.get("waveHeight")),
            "wavePeriod": extract_primary_value(w.get("wavePeriod")),
            "windSpeed": extract_primary_value(w.get("windSpeed")),
            "windDirection": extract_primary_value(w.get("windDirection")),
            "currentSpeed": extract_primary_value(w.get("currentSpeed")),
            "currentDirection": extract_primary_value(w.get("currentDirection")),
            
            "salinity": extract_primary_value(b.get("salinity")),
            "pH": extract_primary_value(b.get("ph")),
            "chlorophyll": extract_primary_value(b.get("chlorophyll")),
            "dissolved_oxygen": extract_primary_value(b.get("oxygen")),
        }
        merged.append(merged_item)
        
    return merged

def store_observations(db: Session, merged_data: list, region_id: int, lat: float, lon: float):
    if not merged_data:
        return {"inserted": 0, "skipped_duplicates": 0}
        
    loc_point = WKTElement(f"POINT({lon} {lat})", srid=4326)
    
    # Extract bounds
    times = [datetime.fromisoformat(item["time"].replace('Z', '+00:00')) for item in merged_data]
    start_ts, end_ts = min(times), max(times)
    
    # Safely guard duplicates
    existing = db.query(MarineObservation.timestamp).filter(
        MarineObservation.region_id == region_id,
        MarineObservation.timestamp >= start_ts,
        MarineObservation.timestamp <= end_ts
    ).all()
    
    existing_timestamps = {e[0] for e in existing}
    
    inserted = 0
    skipped_duplicates = 0
    
    with db.begin_nested():
        for item in merged_data:
            dt = datetime.fromisoformat(item["time"].replace('Z', '+00:00'))
            if dt in existing_timestamps:
                skipped_duplicates += 1
                continue
                
            obs = MarineObservation(
                region_id=region_id,
                timestamp=dt,
                latitude=lat,
                longitude=lon,
                location=loc_point,
                temperature=item["waterTemperature"],
                salinity=item["salinity"],
                ph=item["pH"],
                dissolved_oxygen=item["dissolved_oxygen"],
                chlorophyll=item["chlorophyll"],
                wave_height=item["waveHeight"],
                wave_period=item["wavePeriod"],
                wind_speed=item["windSpeed"],
                wind_direction=item["windDirection"],
                current_speed=item["currentSpeed"],
                current_direction=item["currentDirection"],
                source="stormglass_phase2a"
            )
            db.add(obs)
            inserted += 1
            
    db.commit()
    
    return {"inserted": inserted, "skipped_duplicates": skipped_duplicates}
