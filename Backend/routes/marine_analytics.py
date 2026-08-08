from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, text
from database.connection import get_db
from database.models import Region, MarineObservation
from datetime import datetime, timedelta
from typing import Optional, List

router = APIRouter(prefix="/api/marine", tags=["Marine Analytics"])

# Allowed fields mapping dynamically for endpoint filters
AVAILABLE_PARAMS = {
    "temperature", "salinity", "ph", "dissolved_oxygen", "chlorophyll",
    "wave_height", "wave_period", "wind_speed", "wind_direction",
    "current_speed", "current_direction"
}

@router.get("/regions")
def get_regions(db: Session = Depends(get_db)):
    """Return all configured regions bridging natively inside db"""
    output = []
    regions = db.query(Region).all()
    for r in regions:
        # Avoid pulling full tables natively mapping optimized count instead
        obs_count = db.query(MarineObservation).filter(MarineObservation.region_id == r.id).count()
        latest = None
        earliest = None
        station_count = 0
        
        if obs_count > 0:
            mint = db.query(func.min(MarineObservation.timestamp)).filter(MarineObservation.region_id == r.id).scalar()
            maxt = db.query(func.max(MarineObservation.timestamp)).filter(MarineObservation.region_id == r.id).scalar()
            earliest = mint.isoformat() if mint else None
            latest = maxt.isoformat() if maxt else None
            station_count = db.query(MarineObservation.latitude, MarineObservation.longitude)\
                              .filter(MarineObservation.region_id == r.id).distinct().count()
            
        output.append({
            "region_id": r.id,
            "region_name": r.name,
            "has_observations": obs_count > 0,
            "observation_count": obs_count,
            "station_count": station_count,
            "earliest_timestamp": earliest,
            "latest_timestamp": latest
        })
    return output

@router.get("/latest")
def get_latest(region: Optional[str] = None, db: Session = Depends(get_db)):
    """Yield latest observation targeting single or spanning all populated regions"""
    if region:
        r_model = db.query(Region).filter(Region.name == region).first()
        if not r_model: raise HTTPException(status_code=404, detail="Invalid region")
        
        obs = db.query(MarineObservation)\
                .filter(MarineObservation.region_id == r_model.id)\
                .order_by(desc(MarineObservation.timestamp))\
                .first()
                
        if not obs: return {}
        return _format_obs(obs, r_model.name)
        
    # Region omitted -> return latest per active region natively extracting
    regions = db.query(Region).all()
    latest_arr = []
    for r in regions:
        obs = db.query(MarineObservation)\
                .filter(MarineObservation.region_id == r.id)\
                .order_by(desc(MarineObservation.timestamp))\
                .first()
        if obs: latest_arr.append(_format_obs(obs, r.name))
        
    return latest_arr

@router.get("/history")
def get_history(
    region: str, 
    start: Optional[datetime] = None, 
    end: Optional[datetime] = None,
    parameters: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Chronological time-series slicing natively fetching ONLY explicitly requested parameters."""
    r_model = db.query(Region).filter(Region.name == region).first()
    if not r_model: raise HTTPException(status_code=404, detail="Invalid region")
    
    # 10 Day default backward looking bound if bounds are omitted natively
    if not start or not end:
        maxt = db.query(func.max(MarineObservation.timestamp)).filter(MarineObservation.region_id == r_model.id).scalar()
        if maxt:
            end = maxt
            start = maxt - timedelta(days=10)
    
    query = db.query(MarineObservation).filter(MarineObservation.region_id == r_model.id)
    if start: query = query.filter(MarineObservation.timestamp >= start)
    if end: query = query.filter(MarineObservation.timestamp <= end)
    
    query = query.order_by(MarineObservation.timestamp)
    rows = query.all()
    
    # Parse explicit limits safely preventing injection
    filter_keys = set()
    if parameters:
        filter_keys = {x.strip().lower() for x in parameters.split(",") if x.strip().lower() in AVAILABLE_PARAMS}

    output = []
    for r in rows:
        base = {"timestamp": r.timestamp.isoformat()}
        if not filter_keys:
            # Everything
            full = _format_obs(r, region)
            full.pop("region", None)
            full.pop("latitude", None)
            full.pop("longitude", None)
            base.update(full)
        else:
            for k in filter_keys:
                base[k] = getattr(r, k, None)
        output.append(base)
        
    return output

@router.get("/comparison")
def get_comparison(
    parameter_x: str,
    parameter_y: str,
    region: Optional[str] = None,
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Optimized pairwise pulling eliminating cross-module logic explicitly against Database levels."""
    if parameter_x not in AVAILABLE_PARAMS or parameter_y not in AVAILABLE_PARAMS:
        raise HTTPException(status_code=400, detail="Invalid comparison parameters")

    col_x = getattr(MarineObservation, parameter_x)
    col_y = getattr(MarineObservation, parameter_y)

    # Natively query restricting only items possessing both targets safely 
    query = db.query(MarineObservation.timestamp, col_x, col_y)\
             .filter(col_x.isnot(None), col_y.isnot(None))
             
    if region:
        r_model = db.query(Region).filter(Region.name == region).first()
        if not r_model: raise HTTPException(status_code=404, detail="Invalid region")
        query = query.filter(MarineObservation.region_id == r_model.id)
        
    if start: query = query.filter(MarineObservation.timestamp >= start)
    if end: query = query.filter(MarineObservation.timestamp <= end)
             
    rows = query.order_by(MarineObservation.timestamp).all()
             
    output = []
    for r in rows:
        output.append({
            "timestamp": r[0].isoformat() if r[0] else None,
            parameter_x: r[1],
            parameter_y: r[2]
        })
    return output

@router.get("/map")
def get_map(
    region: Optional[str] = None,
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Geographic array mapping seamlessly resolving raw standard Point coordinates."""
    query = db.query(MarineObservation, Region.name.label("region_name")).join(Region)
    
    if region:
        r_model = db.query(Region).filter(Region.name == region).first()
        if not r_model: raise HTTPException(status_code=404, detail="Invalid region")
        query = query.filter(MarineObservation.region_id == r_model.id)
        
    if start: query = query.filter(MarineObservation.timestamp >= start)
    if end: query = query.filter(MarineObservation.timestamp <= end)
    
    rows = query.all()
    
    output = []
    for obs, r_name in rows:
        output.append({
            "latitude": obs.latitude,
            "longitude": obs.longitude,
            "timestamp": obs.timestamp.isoformat() if obs.timestamp else None,
            "region": r_name,
            "temperature": obs.temperature,
            "salinity": obs.salinity,
            "pH": obs.ph,
            "dissolved_oxygen": obs.dissolved_oxygen,
            "chlorophyll": obs.chlorophyll,
            "wave_height": obs.wave_height
        })
    return output

@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    """High level aggregated dashboard metrics directly natively querying PostGIS elements"""
    total_obs = db.query(MarineObservation).count()
    active_regions = db.query(func.count(func.distinct(MarineObservation.region_id))).scalar()
    
    latest_timestamp = None
    if total_obs > 0:
        latest = db.query(MarineObservation).order_by(desc(MarineObservation.timestamp)).first()
        if latest:
            latest_timestamp = latest.timestamp.isoformat()
            latest_temp = latest.temperature
            latest_wave = latest.wave_height
    else:
        latest_temp = None
        latest_wave = None

    return {
        "total_observations": total_obs,
        "active_regions": active_regions,
        "latest_observation_timestamp": latest_timestamp,
        "latest_temperature": latest_temp,
        "latest_wave_height": latest_wave,
    }

def _format_obs(obs: MarineObservation, region_name: str) -> dict:
    return {
        "region": region_name,
        "timestamp": obs.timestamp.isoformat() if obs.timestamp else None,
        "latitude": obs.latitude,
        "longitude": obs.longitude,
        "temperature": obs.temperature,
        "salinity": obs.salinity,
        "pH": obs.ph,
        "dissolved_oxygen": obs.dissolved_oxygen,
        "chlorophyll": obs.chlorophyll,
        "wave_height": obs.wave_height,
        "wave_period": obs.wave_period,
        "wind_speed": obs.wind_speed,
        "wind_direction": obs.wind_direction,
        "current_speed": obs.current_speed,
        "current_direction": obs.current_direction
    }
