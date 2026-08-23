import logging
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import uvicorn
import os
from fastapi.staticfiles import StaticFiles

load_dotenv()

from datasetSearch.router import router as dataset_router
from speciesId.router import router as species_router
from auth.router import router as auth_router
from routes.marine_analytics import router as marine_router
from routes.reports import router as reports_router
from routes.species import router as new_species_router

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "data_ingestion"))
from data_ingestion.app.api.routes.upload import router as upload_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AquaLink Nexus - Unified Backend API",
    description="Unified backend connecting Dataset Search, Species Identification, and Authentication.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Merge everything to root, so endpoints keep their original names.
# This avoids breaking frontend configurations requiring exact endpoints.
app.include_router(dataset_router, tags=["Dataset Search"])
app.include_router(species_router, tags=["Species Identification"])
app.include_router(auth_router, tags=["Authentication"])
app.include_router(marine_router)
app.include_router(reports_router)

app.include_router(new_species_router, prefix="/api/species", tags=["Species Route"])
app.include_router(upload_router, tags=["Data Ingestion"])

# Mount visualizations artifact directory
vis_dir = os.path.join(os.path.dirname(__file__), "data_ingestion", "app", "temp", "visualizations")
os.makedirs(vis_dir, exist_ok=True)
app.mount("/visualizations", StaticFiles(directory=vis_dir), name="visualizations")

from database.connection import get_db

@app.get("/api/health/database", tags=["Health"])
def health_check_database(db: Session = Depends(get_db)):
    try:
        from sqlalchemy import text
        res = db.execute(text("SELECT 1")).scalar()
        if res == 1:
            return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}

@app.on_event("startup")
async def startup_event():
    try:
        from speciesId.router import startup_warmup
        await startup_warmup()
    except Exception as e:
        logger.error(f"Startup warmup failed: {e}")
        
    try:
        from services.scheduler import init_scheduler
        init_scheduler()
    except Exception as e:
        logger.error(f"Failed starting background scheduler: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    try:
        from services.scheduler import shutdown_scheduler
        shutdown_scheduler()
    except Exception as e:
        logger.error(f"Failed cleanly shutting down scheduler: {e}")

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
