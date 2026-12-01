from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from auth.deps import get_current_user
from database.connection import get_db
from database.models import Region, MarineObservation
from services.reports_groq import generate_marine_report
import math
from datetime import datetime
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/api/reports", tags=["Reports & Analytics"])

class ReportRequest(BaseModel):
    region: str
    timeframe_label: str
    start_date: str
    end_date: str
    parameters: List[str]

def pearson_r(x, y):
    if len(x) < 2: return None
    n = len(x)
    sum_x = sum(x)
    sum_y = sum(y)
    sum_x2 = sum(v*v for v in x)
    sum_y2 = sum(v*v for v in y)
    sum_xy = sum(a*b for a,b in zip(x,y))
    
    numerator = n * sum_xy - sum_x * sum_y
    denom_sq = (n * sum_x2 - sum_x**2) * (n * sum_y2 - sum_y**2)
    if denom_sq <= 0: return 0.0
    return numerator / math.sqrt(denom_sq)

def get_strength_relationship(r_value):
    if r_value is None: return "Insufficient data"
    abs_r = abs(r_value)
    if abs_r >= 0.7: strength = "Strong"
    elif abs_r >= 0.4: strength = "Moderate"
    else: strength = "Weak"
    
    direction = "Positive" if r_value > 0 else "Negative"
    if abs_r < 0.1: direction = "Neutral"
    return f"{strength} {direction}"

def calculate_trend_direction(vals):
    if len(vals) < 4: return "Stable"
    mid = len(vals) // 2
    first_half = vals[:mid]
    second_half = vals[mid:]
    avg1 = sum(first_half) / len(first_half)
    avg2 = sum(second_half) / len(second_half)
    
    diff = avg2 - avg1
    abs_diff = abs(diff)
    
    # Simple relative threshold for significance
    threshold = avg1 * 0.02 if avg1 != 0 else 0.5
    
    if abs_diff < threshold: return "Stable"
    return "Increasing" if diff > 0 else "Decreasing"

@router.post("/generate")
def generate_report(req: ReportRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    r_model = db.query(Region).filter(Region.name == req.region).first()
    if not r_model: raise HTTPException(status_code=404, detail="Invalid region")
    
    # Parse dates for expected observations (hourly bounding)
    try:
        sd = datetime.fromisoformat(req.start_date.replace("Z", "+00:00"))
        ed = datetime.fromisoformat(req.end_date.replace("Z", "+00:00"))
        duration_hours = max(1, int((ed - sd).total_seconds() / 3600))
        # Ensure it aligns naturally with daily seed (1 observation / 10 days = 240)
        expected_obs = duration_hours
    except:
        expected_obs = 240

    # 1. Fetch Raw Observations limiting only requested chronological constraints natively
    query = db.query(MarineObservation).filter(MarineObservation.region_id == r_model.id)
    query = query.filter(MarineObservation.timestamp >= req.start_date)
    query = query.filter(MarineObservation.timestamp <= req.end_date)
    
    rows = query.order_by(MarineObservation.timestamp).all()
    obs_count = len(rows)
    
    if obs_count == 0:
        raise HTTPException(status_code=404, detail="No observations found for this configuration")

    completeness = min(100.0, round((obs_count / expected_obs) * 100, 1))

    # 2. Extract Data Matrix
    valid_params = set(req.parameters)
    matrix = {p: [] for p in valid_params}
    
    raw_observations = []
    
    # For Notable Conditions
    # We want argmax tracking inside one loop iteratively safely
    max_track = {p: {"val": -9999.0, "ts": None} for p in valid_params}
    min_track = {p: {"val": 9999.0, "ts": None} for p in valid_params}
    
    for r in rows:
        obs_dict = {"timestamp": r.timestamp.isoformat()}
        for p in valid_params:
            val = getattr(r, p, None)
            if val is not None:
                matrix[p].append(val)
                obs_dict[p] = val
                
                if val > max_track[p]["val"]: max_track[p] = {"val": val, "ts": r.timestamp.isoformat()}
                if val < min_track[p]["val"]: min_track[p] = {"val": val, "ts": r.timestamp.isoformat()}

        raw_observations.append(obs_dict)

    # 3. Calculate Scientific Statistics Locally
    statistics = {}
    for p in valid_params:
        vals = matrix[p]
        if len(vals) > 0:
            avg = sum(vals) / len(vals)
            variance = sum((x - avg)**2 for x in vals) / len(vals) if len(vals)>1 else 0
            
            statistics[p] = {
                "min": round(min(vals), 2),
                "max": round(max(vals), 2),
                "average": round(avg, 2),
                "standard_deviation": round(math.sqrt(variance), 2),
                "trend_direction": calculate_trend_direction(vals),
                "data_points": len(vals)
            }

    # Extract specific notable conditions logically if requested variables present
    notable_conditions = []
    if "temperature" in valid_params and max_track["temperature"]["ts"]:
        notable_conditions.append({
            "metric": "Highest Temperature",
            "value": round(max_track["temperature"]["val"], 2),
            "timestamp": max_track["temperature"]["ts"]
        })
        notable_conditions.append({
            "metric": "Lowest Temperature",
            "value": round(min_track["temperature"]["val"], 2),
            "timestamp": min_track["temperature"]["ts"]
        })
    if "wave_height" in valid_params and max_track["wave_height"]["ts"]:
        notable_conditions.append({
            "metric": "Highest Wave Height",
            "value": round(max_track["wave_height"]["val"], 2),
            "timestamp": max_track["wave_height"]["ts"]
        })
    if "dissolved_oxygen" in valid_params and min_track["dissolved_oxygen"]["ts"]:
        notable_conditions.append({
            "metric": "Lowest Dissolved Oxygen",
            "value": round(min_track["dissolved_oxygen"]["val"], 2),
            "timestamp": min_track["dissolved_oxygen"]["ts"]
        })
    if "chlorophyll" in valid_params and max_track["chlorophyll"]["ts"]:
        notable_conditions.append({
            "metric": "Highest Chlorophyll",
            "value": round(max_track["chlorophyll"]["val"], 2),
            "timestamp": max_track["chlorophyll"]["ts"]
        })

    # 4. Compute Pairwise Pearson Correlations
    correlations = []
    param_list = list(valid_params)
    for i in range(len(param_list)):
        for j in range(i+1, len(param_list)):
            p1 = param_list[i]
            p2 = param_list[j]
            mapped_x = []
            mapped_y = []
            for r in raw_observations:
                v1 = r.get(p1)
                v2 = r.get(p2)
                if v1 is not None and v2 is not None:
                    mapped_x.append(v1)
                    mapped_y.append(v2)
            
            r_val = pearson_r(mapped_x, mapped_y)
            if r_val is not None:
                r_val = round(r_val, 2)
            correlations.append({
                "pair": f"{p1} vs {p2}",
                "parameter_x": p1,
                "parameter_y": p2,
                "r_value": r_val,
                "relationship": get_strength_relationship(r_val)
            })

    # 5. Build Compact LLM Envelope (No raw rows)
    llm_envelope = {
        "region": r_model.name,
        "timeframe": req.timeframe_label,
        "observation_count": obs_count,
        "expected_observation_count": expected_obs,
        "completeness": completeness,
        "parameter_statistics": statistics,
        "notable_conditions": notable_conditions,
        "correlations": correlations
    }

    # 6. Execute Generative Groq Context
    try:
        ai_report = generate_marine_report(llm_envelope)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # 7. Return Full Assembled API Struct safely avoiding DB storage
    return {
        "report_metadata": {
            "region": r_model.name,
            "start_date": req.start_date,
            "end_date": req.end_date,
            "timeframe": req.timeframe_label,
            "observation_count": obs_count,
            "expected_observation_count": expected_obs,
            "completeness_percentage": completeness
        },
        "statistics": statistics,
        "correlations": correlations,
        "notable_conditions": notable_conditions,
        "ai_report": ai_report,
        "observations": raw_observations
    }
