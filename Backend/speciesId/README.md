# Species Identification API — Backend

FastAPI microservice that serves the trained **AquaLinkSpeciesCNN** model for marine species identification.

- **Port**: `8001` (Dataset Search runs on `8000`)
- **Framework**: FastAPI + Uvicorn
- **Model**: EfficientNet-B0 + CBAM attention, 46 species classes
- **Weight file**: `ml_models/saved/species_cnn.pt` (17 MB)

---

## Quick Start

```bash
cd Backend/speciesId

# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the server
uvicorn main:app --reload --port 8001
```

Open `http://localhost:8001/docs` for the auto-generated Swagger UI.

---

## API Reference

### `GET /health`
Returns model status, version, device, and class count.

```json
{
  "modelVersion": "AquaLinkSpeciesCNN-EfficientNetB0-CBAM",
  "numClasses": 46,
  "device": "cpu",
  "status": "online"
}
```

### `GET /classes`
Returns the ordered list of 46 class labels the model was trained on.

### `POST /analyze`
Upload an image (JPEG/PNG/WEBP, max 10 MB) and receive top-5 species predictions.

**Request**: `multipart/form-data`, field name `file`

**Response**:
```json
{
  "predictions": [
    {
      "rank": 1,
      "scientificName": "Amphiprion Ocellaris",
      "classLabel": "amphiprion_ocellaris",
      "commonName": "Clownfish",
      "family": "Pomacentridae",
      "tags": ["Coral Reefs", "Tropical"],
      "confidence": 98.4
    }
  ],
  "topPrediction": { "..." },
  "processingTimeMs": 124,
  "modelVersion": "AquaLinkSpeciesCNN-EfficientNetB0-CBAM"
}
```

---

## Project Structure

```
Backend/speciesId/
├── main.py           # FastAPI routes
├── model_loader.py   # Singleton model load + predict()
├── model_arch.py     # AquaLinkSpeciesCNN definition (copy of ml_models/)
├── requirements.txt
├── .env              # MODEL_PATH, CLASS_NAMES_PATH, PORT
└── README.md
```

---

## Environment Variables (`.env`)

| Variable          | Default                                    | Description |
|-------------------|--------------------------------------------|-------------|
| `MODEL_PATH`      | `../../ml_models/saved/species_cnn.pt`     | Path to saved weights |
| `CLASS_NAMES_PATH`| `../../data/class_names.json`              | Path to class names JSON |
| `PORT`            | `8001`                                     | Uvicorn port |

---

## Frontend Integration

The React frontend (`Frontend/src/features/speciesIdentification/`) calls:
- `GET http://localhost:8001/health` — on component mount (AIStatusBar)
- `GET http://localhost:8001/classes` — Species Database tab
- `POST http://localhost:8001/analyze` — on image upload (SpeciesIdentificationLayout)

See `Frontend/src/features/speciesIdentification/README.md` for full frontend docs.

---

## Database Integration (Future)

When adding a database layer:

1. Add `motor` (async MongoDB) or `asyncpg` (PostgreSQL) to `requirements.txt`
2. Create `Backend/speciesId/db/` with:
   - `connection.py` — async database client singleton
   - `models.py` — Pydantic models for DB documents
   - `repository.py` — CRUD helpers
3. In `main.py /analyze`, after prediction call `repository.save_identification(result)`:
   ```python
   {
     "id": uuid4(),
     "timestamp": datetime.utcnow(),
     "imageUrl": "<saved to S3/MinIO>",
     "topClass": result["topPrediction"]["classLabel"],
     "confidence": result["topPrediction"]["confidence"],
     "allPredictions": result["predictions"]
   }
   ```
4. Add `GET /recent?limit=8` endpoint for the frontend grid pre-population
5. Add `GET /database?page=N&limit=20` for Species Database tab with occurrence stats

---

## Notes

- The model is **pre-warmed on startup** — first request will be fast (~100–200 ms on CPU)
- CUDA is used automatically if available
- File size is guarded at **10 MB** server-side
- CORS is open (`"*"`) — lock to `http://localhost:5173` in production
