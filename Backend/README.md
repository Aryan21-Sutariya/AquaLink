# AquaLink Nexus — Backend

This folder contains all backend microservices for the AquaLink Nexus platform.
Each service is an independent FastAPI application with its own dependencies and port.

---

## Services

| Service | Folder | Port | Purpose |
|---|---|---|---|
| Dataset Search | `datasetSearch/` | 8000 | Searches marine datasets via SerpAPI |
| Species Identification | `speciesId/` | 8001 | ML inference — 46-class marine species CNN |

---

## Quick Start

### 🚀 Run All Services (Recommended)
You can run all backend microservices simultaneously in a single terminal using the unified runner script:
```bash
cd Backend
python run_all.py
```
*(This starts both Dataset Search on port 8000 and Species Identification on port 8001)*

---

### Run Individually Quick Start

### Dataset Search
```bash
cd datasetSearch
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Species Identification
```bash
cd speciesId
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

---

## Service READMEs
- `datasetSearch/README.md` — Dataset Search setup & integration
- `speciesId/README.md` — Species Identification setup, API, & database integration guide
