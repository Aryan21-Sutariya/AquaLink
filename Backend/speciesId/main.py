# Backend/speciesId/main.py
# FastAPI microservice for AquaLink Nexus — Species Identification
# Runs on port 8001 (dataset search runs on 8000)

import logging
from fastapi import FastAPI, File, Query, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import model_loader
import groq_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AquaLink Nexus — Species Identification API",
    description=(
        "FastAPI microservice that wraps the trained AquaLinkSpeciesCNN "
        "(EfficientNet-B0 + CBAM) to identify marine species from uploaded images."
    ),
    version="1.0.0",
)

# ── CORS — allow React dev server ────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],           # lock to http://localhost:5173 in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Startup: pre-warm the model so first request is fast ─────────────────────
@app.on_event("startup")
async def startup_warmup():
    logger.info("Pre-loading species CNN model …")
    info = model_loader.get_model_info()
    logger.info(f"Model ready: {info['modelVersion']} | device={info['device']} | classes={info['numClasses']}")


# ─────────────────────────────────────────────────────────────────────────────
# GET /health
# ─────────────────────────────────────────────────────────────────────────────
@app.get("/health", summary="Model health & metadata")
async def health():
    """
    Returns live status of the loaded ML model including version,
    number of classes, compute device, and uptime timestamp.
    """
    try:
        return model_loader.get_model_info()
    except Exception as e:
        logger.error(f"/health failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────────────────────────────────────────
# GET /classes
# ─────────────────────────────────────────────────────────────────────────────
@app.get("/classes", summary="List all 46 trained species")
async def list_classes():
    """
    Returns the ordered list of class labels the model was trained on.
    Useful for populating Species Database tab.
    """
    try:
        classes = model_loader.get_class_list()
        return {"classes": classes, "count": len(classes)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────────────────────────────────────────
# POST /analyze
# ─────────────────────────────────────────────────────────────────────────────
@app.post("/analyze", summary="Identify species from an uploaded image")
async def analyze(
    file: UploadFile = File(..., description="Image file (JPEG / PNG / WEBP)")
):
    """
    Accepts a multipart image upload and returns top-5 species predictions
    with confidence scores, common names, family, and habitat tags.

    **Frontend integration**:
    ```js
    const form = new FormData();
    form.append('file', imageFile);
    const res = await fetch('http://localhost:8001/analyze', {
      method: 'POST', body: form
    });
    const data = await res.json();
    // data.predictions[0] → top prediction
    ```
    """
    # Validate MIME type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported media type: {file.content_type}. Only images are accepted."
        )

    # Guard against oversized files (10 MB)
    MAX_SIZE = 10 * 1024 * 1024
    image_bytes = await file.read()
    if len(image_bytes) > MAX_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({len(image_bytes) // 1024} KB). Maximum is 10 MB."
        )

    logger.info(f"Analyzing image: {file.filename} ({len(image_bytes)} bytes)")

    try:
        result = model_loader.predict(image_bytes, top_k=5)
        logger.info(
            f"Top prediction: {result['topPrediction']['commonName']} "
            f"({result['topPrediction']['confidence']}%) "
            f"in {result['processingTimeMs']} ms"
        )
        return result
    except Exception as e:
        logger.error(f"Inference failed: {e}")
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")


# ─────────────────────────────────────────────────────────────────────────────
# GET /species/info
# ─────────────────────────────────────────────────────────────────────────────
@app.get("/species/info", summary="Rich species profile from Groq LLM")
async def species_info(
    name:          str = Query(..., description="classLabel from /analyze (e.g. amphiprion_ocellaris)"),
    scientific:    str = Query(..., description="Display scientific name"),
    common:        str = Query("",  description="Common name"),
    family:        str = Query("",  description="Family"),
):
    """
    Uses the Groq LLM (Llama-3.3-70b) to produce a rich ecological profile for
    a species, including regions, temperature range, IUCN conservation status,
    description, diet, behavior, and interesting facts.

    Results are in-memory cached so repeated calls for the same species are instant.

    **Frontend integration**:
    ```js
    const params = new URLSearchParams({
      name: prediction.classLabel,
      scientific: prediction.scientificName,
      common: prediction.commonName,
      family: prediction.family,
    });
    const res = await fetch(`http://localhost:8001/species/info?${params}`);
    const profile = await res.json();
    ```
    """
    logger.info(f"/species/info requested for: {name}")
    try:
        profile = groq_service.get_species_info(
            class_label=name,
            scientific_name=scientific,
            common_name=common,
            family=family,
        )
        return {
            "classLabel":     name,
            "scientificName": scientific,
            "commonName":     common,
            "family":         family,
            "profile":        profile,
        }
    except ValueError as e:
        # GROQ_API_KEY not configured
        logger.error(f"Config error: {e}")
        raise HTTPException(status_code=503, detail=str(e))
    except RuntimeError as e:
        logger.error(f"Groq call failed: {e}")
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error in /species/info: {e}")
        raise HTTPException(status_code=500, detail=str(e))
