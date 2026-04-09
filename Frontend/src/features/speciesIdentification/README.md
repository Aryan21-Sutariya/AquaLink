# Species Identification Module

## Overview
The Species Identification module provides an AI-powered interface for users to upload marine species images and receive real-time predictions from the trained **AquaLinkSpeciesCNN** model (EfficientNet-B0 backbone + CBAM attention, 46 species classes).

---

## Component Architecture

```
speciesIdentification/
├── SpeciesIdentificationLayout.jsx   # State hub — owns upload/analysis lifecycle
└── components/
    ├── SearchBar.jsx       # File input + text search, image preview
    ├── AIStatusBar.jsx     # Live model health from GET /health
    ├── SpeciesGrid.jsx     # Results grid — skeletons, result cards, empty slots
    └── SpeciesDatabase.jsx # Species Database tab — searchable 46-class table
```

---

## Backend API (Backend/speciesId/ — port 8001)

| Method | Endpoint    | Purpose |
|--------|-------------|---------|
| GET    | `/health`   | Model version, device, class count |
| GET    | `/classes`  | Ordered list of 46 class labels |
| POST   | `/analyze`  | Upload image → top-5 predictions |

### `/analyze` Response Schema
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
  "topPrediction": { /* same shape as above */ },
  "processingTimeMs": 124,
  "modelVersion": "AquaLinkSpeciesCNN-EfficientNetB0-CBAM"
}
```

---

## Data Flow

```
User selects image via Upload button
          │  File object
          ▼
SpeciesIdentificationLayout.jsx
  • creates object URL for preview
  • POSTs FormData to http://localhost:8001/analyze
          │
          ▼
Backend/speciesId/main.py
  model_loader.predict(image_bytes)
          │  JSON
          ▼
SpeciesGrid.jsx  ←  results prop
  • top prediction card with confidence bar
  • 4 alternative prediction cards
```

---

## Running the Backend

```bash
cd Backend/speciesId
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

Verify: `GET http://localhost:8001/health`

---

## Database Integration (Future)

When connecting a database (MongoDB / PostgreSQL):

1. **Save identification logs**
   ```
   POST /analyze  →  save { userId, timestamp, imageHash, topPrediction, allPredictions }
   ```
2. **Recent identifications feed** (`Image Identification` tab)
   - Add endpoint `GET /api/species/recent?limit=8`
   - On `SpeciesIdentificationLayout` mount, fetch and pre-populate `results` state
3. **Species Database tab enrichment**
   - Replace `/classes` fetch with `GET /api/species/database?page=N&limit=20`
   - Add occurrence counts, last-seen timestamps, geolocation of sightings
4. **Image storage**
   - Store uploaded image in S3/MinIO → save URL in DB
   - Display saved images in result cards from DB URL, not the temporary object URL

---

## Supported Species (46 classes)

| Scientific Name | Common Name | Primary Habitat |
|---|---|---|
| amphiprion_ocellaris | Clownfish | Coral Reefs |
| Istiophorus_platypterus | Indo-Pacific Sailfish | Open Ocean |
| Mola_mola | Ocean Sunfish | Open Ocean |
| Pterois_miles | Devil Firefish | Coral Reefs |
| Lates_calcarifer | Barramundi | Estuarine |
| Xiphias_gladius | Swordfish | Open Ocean |
| *(40 more — see SpeciesDatabase tab)* | | |
