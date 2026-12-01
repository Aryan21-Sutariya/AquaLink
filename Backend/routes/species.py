import logging
import io
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from auth.deps import get_current_user
from ml_models.species_inference import identify_uploaded_fish

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/identify", summary="Identify species from uploaded image")
async def identify_species(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    # Validate MIME type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported media type: {file.content_type}. Only images are accepted."
        )

    MAX_SIZE = 10 * 1024 * 1024
    image_bytes = await file.read()
    if len(image_bytes) > MAX_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({len(image_bytes) // 1024} KB). Maximum is 10 MB."
        )
    
    if len(image_bytes) == 0:
        raise HTTPException(status_code=400, detail="Empty upload")
        
    logger.info(f"Analyzing image: {file.filename} ({len(image_bytes)} bytes)")
    
    try:
        file_stream = io.BytesIO(image_bytes)
        result = identify_uploaded_fish(file_stream)
        return result
    except Exception as e:
        logger.error(f"Inference failed: {e}")
        raise HTTPException(status_code=500, detail="Error analyzing image. Image may be corrupt or unsupported.")
