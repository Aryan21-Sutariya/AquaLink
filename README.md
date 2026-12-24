# AquaLink Nexus

**Live Deployment:** [https://aqualink-nexus.vercel.app/](https://aqualink-nexus.vercel.app/)


[![Live Demo](https://img.shields.io/badge/Live%20Demo-AquaLink%20Nexus-0ea5e9?style=for-the-badge&logo=vercel&logoColor=white)](https://aqualink-nexus.vercel.app/)

AquaLink Nexus is a full-stack marine intelligence and oceanographic analytics platform that unifies live ocean telemetry, dataset ingestion and validation, AI-assisted marine species identification, spatial mapping, cross-parameter correlation analysis, and automated scientific reporting into a single web application.

---

## A. Project Overview

### Problem Statement
Marine and oceanographic data is fragmented across disparate sources, file formats, and specialized tools—ranging from live weather/bio-oceanographic APIs and regional buoy/telemetry feeds to tabular research CSV/Excel datasets, species image archives, and external scientific repositories. Researchers often have to switch between separate scripts, GIS viewers, spreadsheets, and ML tools to inspect and correlate marine conditions.

### Project Objectives
- Centralize regional marine telemetry and researcher-uploaded datasets in a structured geospatial database.
- Provide an automated, fail-safe data ingestion pipeline with deterministic validation, preprocessing, visualization, and advisory AI schema/recommendation support.
- Enable real-time oceanographic monitoring and interactive GIS visualization across major ocean regions.
- Support AI-driven marine species identification from images alongside ecological profile generation.
- Provide cross-parameter correlation analysis and AI-assisted scientific report generation with client-side exports.
- Offer targeted discovery of external marine datasets from trusted scientific domains.

### How the Platform Addresses the Problem
AquaLink Nexus combines a **React + Vite** single-page application with a unified **FastAPI** backend backed by **Supabase PostgreSQL + PostGIS**. A background **APScheduler** job periodically ingests live weather and bio-oceanographic observations from the **Stormglass API** across seven configured ocean regions, while interactive modules allow researchers to upload custom datasets, identify marine species with **DINOv2 + FAISS** and **PyTorch CNN** models, explore spatial data on **Leaflet** maps, and generate structured reports via **Groq** and **Google Gemini** APIs.

### Intended Users and Use Cases
- **Marine & Oceanographic Researchers**: Monitor regional sea surface temperature, salinity, pH, dissolved oxygen, chlorophyll, wave height, wind, and currents; upload and validate field datasets; analyze pairwise parameter relationships.
- **Marine Biologists & Ecologists**: Identify marine fish/species from uploaded imagery, browse cataloged species classes, and retrieve ecological profiles.
- **Environmental Analysts & Students**: Search trusted scientific portals (NOAA, NASA, Copernicus, WHOI, Kaggle, Data.gov) for marine datasets and generate downloadable summary reports (JSON, CSV, PDF print).

---

## B. Key Features and Modules

### 1. Dashboard (`Frontend/src/features/dashboard`)
- **Implemented**:
  - Region selector populated from `/api/marine/regions` (defaults to `Arabian Sea` when available).
  - Live summary KPI cards displaying latest observation metrics (temperature, salinity, pH, dissolved oxygen, chlorophyll, wave height, etc.) via `/api/marine/latest`.
  - Pairwise comparison charts (`salinity` vs. `temperature` and `dissolved_oxygen` vs. `chlorophyll`) powered by Recharts and `/api/marine/comparison`.
  - Automatic background polling every 15 minutes.
- **Planned**:
  - Multi-region side-by-side comparison widgets and persistent user-customized dashboard layouts.

### 2. Data Ingestion (`Frontend/src/features/dataIngestion` & `Backend/data_ingestion`)
- **Implemented**:
  - File upload interface (`POST /datasets/upload`) supporting `.csv`, `.xlsx`, and `.xls` files (up to 512 MB and 1,000,000 rows by default).
  - Multi-stage deterministic pipeline: file persistence, validation, column/module compatibility evaluation, preprocessing, and dataset summary generation.
  - Optional advisory **Google Gemini** AI stages (controlled by `ENABLE_AI_SCHEMA_ASSISTANCE` and `ENABLE_AI_RECOMMENDATIONS`): schema mapping suggestions for unresolved columns (verified by Python before acceptance) and 3–4 researcher recommendations with deterministic fallbacks.
  - Deterministic Python/Matplotlib static visualizations served from `/visualizations` (e.g., sampling locations, temperature distributions, temperature-salinity relationships).
  - Automatic cleanup retaining the most recent upload artifact sets in temporary storage.
- **Planned**:
  - Direct NetCDF/GeoJSON ingestion and automated persistence of uploaded rows into core PostGIS observation tables.

### 3. Oceanographic Analysis (`Frontend/src/features/oceanographicAnalysis`)
- **Implemented**:
  - Region-filtered environmental monitoring view backed by `/api/marine/regions` and `/api/marine/latest`.
  - Parameter filter controls for `temperature`, `salinity`, `ph`, `dissolved_oxygen`, `chlorophyll`, and `wave_height`.
  - Interactive metric cards and spatial map integration with 15-minute background refresh.
- **Planned**:
  - Historical time-slider playback and multi-depth profile visualizations.

### 4. Species Identification (`Frontend/src/features/speciesIdentification`)
- **Implemented**:
  - Image upload and classification via `POST /api/species/identify` using a frozen **DINOv2 (`dinov2_vits14`)** vision backbone and **FAISS** similarity index (`aqualink_production.index`, `aqualink_metadata.pkl`) covering **382 species**, with an open-set low-confidence warning threshold (< 65%).
  - Legacy/secondary 46-class PyTorch CNN endpoints (`GET /health`, `GET /classes`, `POST /analyze`) used for live AI status monitoring and browsing the Species Database tab.
  - Rich ecological profile generation (`GET /species/info`) powered by the **Groq** LLM API (`GROQ_MODEL`, defaulting to `openai/gpt-oss-120b`).
  - Client-side search filtering over returned predictions and species classes.
- **Planned**:
  - Persisting user species identifications and geolocation sightings directly into the `species_observations` PostGIS table.

### 5. Spatial Mapping and GIS (`Frontend/src/features/oceanographicAnalysis/components/MapPanel.jsx` & `Backend/database/models.py`)
- **Implemented**:
  - Interactive **Leaflet** map rendering regional observation coordinates (`latitude`, `longitude`) with parameter-based color scaling and CARTO Voyager basemap tiles (`mapProviders.js`).
  - Backend **PostGIS** geometry columns (`SRID 4326`) on `regions`, `marine_observations`, `monitoring_stations`, `species_observations`, and `spatial_layers`, plus `/api/marine/map` endpoint returning geospatial observation records.
- **Planned**:
  - Rendering vector polygon boundaries from `regions.boundary` and overlay layers from `spatial_layers` (e.g., bathymetry, habitat zones) directly on the map.

### 6. Cross-Module Analysis (`Frontend/src/features/crossModuleAnalysis`)
- **Implemented**:
  - Configurable region, time-window (in days), and X/Y marine parameter selectors.
  - Pairwise time-series comparison chart (`ComparisonLineChart`) and summary statistics (`AnalysisStats`) backed by `/api/marine/comparison`.
  - Automatic 15-minute background refresh.
- **Planned**:
  - Cross-correlating oceanographic parameters directly with species abundance observations (`species_observations`).

### 7. Reports (`Frontend/src/features/reports` & `Backend/routes/reports.py`)
- **Implemented**:
  - Configurable report generation (`POST /api/reports/generate`) for a selected region, date range, and parameter list.
  - Local server-side computation of descriptive statistics (min, max, average, variance), trend direction (`Increasing`, `Decreasing`, `Stable`), and pairwise Pearson correlation coefficients.
  - Structured narrative generation (`executive_summary`, `key_insights`, `trend_interpretation`, `correlation_interpretation`, `notable_conditions`, `recommendations`, `data_quality_comment`) via **Groq** (`services/reports_groq.py`) constrained to the computed mathematical envelope.
  - Stateless client-side exports in **JSON**, **CSV** (observations), and **PDF** (via browser `window.print()`).
  - Session-level recent reports history.
- **Planned**:
  - Persistent report storage in the database and server-side formatted PDF/DOCX export.

### 8. Data Search (`Frontend/src/features/datasetSearch` & `Backend/datasetSearch`)
- **Implemented**:
  - Marine dataset discovery (`GET /search?query=...`) powered by **SerpAPI** (`engine=google`) with in-memory query caching.
  - Automatic domain filtering restricted to trusted scientific sources: `noaa.gov`, `nasa.gov`, `kaggle.com`, `data.gov`, `copernicus.eu`, `whoi.edu`, and `marine.copernicus.eu`, prioritizing `noaa.gov` and `nasa.gov` results (up to top 10).
- **Planned**:
  - Saving discovered external datasets into the `dataset_sources` database table and one-click import into Data Ingestion.

---

## C. Technology Stack

| Category | Technologies |
|---|---|
| **Frontend** | React 18 (`^18.2.0`), Vite (`^5.2.0`), Tailwind CSS (`^3.4.1`), PostCSS, Autoprefixer, Lucide React (`^0.360.0`), `@supabase/supabase-js` (`^2.45.0`) |
| **Backend** | Python 3.12, FastAPI (`0.128.0`), Uvicorn (`0.40.0`), Pydantic Settings (`>=2.0.0`), APScheduler (`3.11.3`), HTTPX (`0.28.1`), Requests (`2.32.5`), python-dotenv (`1.0.1`), python-multipart (`0.0.6`) |
| **Database and GIS** | PostgreSQL (Supabase), PostGIS (`SRID 4326`), SQLAlchemy (`2.0.45`), GeoAlchemy2 (`0.20.0`), Alembic (`1.19.0`), `psycopg2-binary` (`2.9.11`), `asyncpg` (`0.31.0`) |
| **AI / ML** | PyTorch (`2.11.0`), Torchvision (`0.26.0`), DINOv2 (`dinov2_vits14` via `torch.hub`), FAISS CPU (`1.15.0`), Pillow (`10.3.0`), NumPy (`2.2.6`), Pandas (`2.2.2`) |
| **External APIs and Integrations** | Stormglass Weather & Bio API (`v2`), Supabase Auth, Groq LLM API (`groq==1.0.0`), Google Gemini API (`google-genai==0.3.0`), SerpAPI |
| **Visualization** | Recharts (`^2.12.3`), Leaflet (`^1.9.4`), React-Leaflet (`^4.2.1`), CARTO Voyager Map Tiles, Matplotlib (`3.10.6`) |
| **Development and Deployment Tools** | Git, Python `venv`, npm, Vite CLI |

---

## D. System Architecture

```mermaid
flowchart LR
    User["Researcher / User"] -->|"Browser (HTTPS/HTTP)"| FE["React + Vite Frontend\n(Auth, Dashboard, GIS, Upload, Search, Reports)"]

    FE -->|"Supabase Auth (Session/JWT)"| SupaAuth["Supabase Auth"]
    FE -->|"REST API (port 8000)"| API["FastAPI Unified Backend\n(Backend/main.py)"]

    subgraph BackendServices["FastAPI Modules & Services"]
        API --> Marine["Marine Analytics & Reports\n(/api/marine, /api/reports)"]
        API --> Ingestion["Data Ingestion Pipeline\n(/datasets/upload + /visualizations)"]
        API --> Species["Species Identification\n(/api/species/identify, /health, /classes, /species/info)"]
        API --> Search["Dataset Search\n(/search)"]
        API --> Auth["Auth Verification\n(/auth)"]
        Sched["APScheduler\n(15-min Collector)"]
    end

    Sched -->|"Weather & Bio Telemetry"| SG["Stormglass API v2"]
    Sched -->|"Store Observations"| DB[("Supabase PostgreSQL\n+ PostGIS")]
    Marine -->|"SQLAlchemy / GeoAlchemy2"| DB

    Ingestion -->|"Pandas / Matplotlib"| Vis["Static Plots\n(/visualizations)"]
    Ingestion -->|"Advisory Schema & Recommendations"| Gemini["Google Gemini API"]

    Species -->|"DINOv2 + FAISS / PyTorch CNN"| ML["Local ML Models & Index"]
    Species -->|"Ecological Profiles"| Groq["Groq LLM API"]
    Marine -->|"Structured Report Narrative"| Groq

    Search -->|"Marine Dataset Queries"| Serp["SerpAPI (Google)"]
```

---

## E. Repository Structure

```text
Aqualink/
├── Backend/
│   ├── main.py                      # Unified FastAPI entry point, router registration, CORS, scheduler lifecycle
│   ├── requirements.txt             # Python dependencies
│   ├── alembic.ini                  # Alembic migration configuration
│   ├── alembic/                     # Database migrations (initial PostGIS/SQLAlchemy schema)
│   ├── auth/                        # Authentication routes and token verification service
│   ├── config/                      # Configured ocean region centroids (regions.py)
│   ├── data_ingestion/              # Modular dataset upload, validation, preprocessing, Matplotlib & Gemini pipeline
│   ├── database/                    # SQLAlchemy engine, session management, and ORM/GeoAlchemy2 models
│   ├── datasetSearch/               # SerpAPI integration and trusted marine domain filtering
│   ├── ml_models/                   # DINOv2 + FAISS species inference engine and saved index/metadata
│   ├── routes/                      # Marine analytics (/api/marine), reports (/api/reports), species (/api/species)
│   ├── services/                    # Stormglass collector, key manager, APScheduler, Groq report generator
│   └── speciesId/                   # 46-class species CNN loader, /health, /classes, /analyze, and Groq /species/info
├── Frontend/
│   ├── package.json                 # Node dependencies and Vite scripts
│   ├── vite.config.js               # Vite configuration
│   ├── tailwind.config.js           # Tailwind CSS theme configuration
│   └── src/
│       ├── App.jsx                  # Root application shell, Supabase session gating, module navigation
│       ├── lib/supabaseClient.js    # Supabase browser client initialization
│       ├── components/              # Shared Navbar and StatCard components
│       └── features/                # Feature modules: landing, auth, dashboard, dataIngestion,
│                                    # oceanographicAnalysis, speciesIdentification, crossModuleAnalysis,
│                                    # reports, datasetSearch
├── data/                            # Dataset files and species class_names.json
├── ml_models/                       # Saved model directories (anomaly_lstm, species_cnn, wave_cnnlstm, saved)
└── README.md                        # Project documentation
```

---

## F. Prerequisites

Verified against the local development environment and dependency manifests:

- **Python**: `3.12.x` (tested with Python `3.12.8`)
- **Node.js**: `v18+` or `v22+` (tested with `v22.20.0`)
- **npm**: `10+` (tested with `11.0.0`)
- **PostgreSQL / Supabase**: Supabase PostgreSQL instance with the **PostGIS** extension enabled
- **Git**: `2.x` (tested with `git version 2.51.0.windows.2`)

---

## G. Installation and Local Setup

All commands below are verified for **Windows PowerShell**.

### 1. Clone the repository
```powershell
git clone <your-repository-url>
cd Aqualink
```

### 2. Create and activate the Python virtual environment
```powershell
cd Backend
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install backend requirements
```powershell
pip install -r requirements.txt
```

### 4. Configure backend environment
Create `Backend\.env` (do not commit this file) and populate the required variables listed in [Section H](#h-environment-variables).

### 5. Configure frontend environment
Create `Frontend\.env` (do not commit this file) and populate the Supabase variables listed in [Section H](#h-environment-variables).

### 6. Install frontend dependencies
Open a second PowerShell terminal from the repository root:
```powershell
cd Frontend
npm install
```

### 7. Start the backend server
From `Backend\` with the virtual environment activated:
```powershell
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```
*(Alternatively, `python main.py` starts Uvicorn on `127.0.0.1:8000` with reload enabled.)*

### 8. Start the frontend development server
From `Frontend\`:
```powershell
npm run dev
```

---

## H. Environment Variables

> **Security Notice**: Never commit `.env` files, API keys, database passwords, or tokens to a public repository. Keep all secrets in local `.env` files excluded by `.gitignore`.

### Backend (`Backend/.env`)

| Variable Name | Purpose | Required / Optional |
|---|---|---|
| `DATABASE_URL` | PostgreSQL / Supabase connection string (`postgresql://...` or `postgres://...`) | Required for DB, analytics, & reports |
| `STORMGLASS_API_KEY` | Primary Stormglass API key for scheduled ocean telemetry collection | Required for live collection |
| `STORMGLASS_API_KEY_2` | Secondary Stormglass key for automatic HTTP 429 rotation | Optional |
| `STORMGLASS_API_KEY_3` | Tertiary Stormglass key for automatic HTTP 429 rotation | Optional |
| `STORMGLASS_COLLECTION_INTERVAL_MINUTES` | Background Stormglass polling interval in minutes (default: `15`) | Optional |
| `GROQ_API_KEY` | Groq API key for species ecological profiles and structured marine reports | Required for AI reports & species info |
| `GROQ_MODEL` | Groq model identifier (default: `openai/gpt-oss-120b`) | Optional |
| `GEMINI_API_KEY` | Google Gemini API key for advisory ingestion schema & recommendation stages | Optional (needed if AI flags enabled) |
| `ENABLE_AI_SCHEMA_ASSISTANCE` | Enable Gemini schema mapping in Data Ingestion (`true`/`false`, default: `false`) | Optional |
| `ENABLE_AI_RECOMMENDATIONS` | Enable Gemini researcher recommendations in Data Ingestion (`true`/`false`, default: `false`) | Optional |
| `SERP_API_KEY` | SerpAPI key for marine dataset search (`/search`) | Required for Dataset Search |
| `MODEL_PATH` | Path to the 46-class species CNN weights (default: `../../ml_models/saved/species_cnn.pt`) | Optional |
| `CLASS_NAMES_PATH` | Path to `class_names.json` (default: `../../data/class_names.json`) | Optional |
| `SUPABASE_URL` | Optional backend reference to Supabase URL for `/auth/status` | Optional |
| `PORT` | Backend port reference | Optional |

### Frontend (`Frontend/.env`)

| Variable Name | Purpose | Required / Optional |
|---|---|---|
| `VITE_SUPABASE_URL` | Supabase project URL for authentication | Required for Auth |
| `VITE_SUPABASE_PUBLISHABLE_KEY` | Supabase public/publishable client key (fallback: `VITE_SUPABASE_ANON_KEY`) | Required for Auth |

---

## I. Database Setup

AquaLink Nexus uses **Supabase PostgreSQL** with **PostGIS** (`SRID 4326`) managed via **SQLAlchemy**, **GeoAlchemy2**, and **Alembic**.

### Database Requirements
- Ensure the **PostGIS** extension is enabled on your PostgreSQL/Supabase database (`CREATE EXTENSION IF NOT EXISTS postgis;`).
- Set `DATABASE_URL` in `Backend/.env`. Note that `Backend/database/connection.py` automatically normalizes `postgres://` prefixes to `postgresql://`.

### Existing Schema (Alembic Revision `598917d47af6`)
The initial migration (`Backend/alembic/versions/598917d47af6_initial_schema.py`) defines the following tables:
- `regions` — Ocean regions with `GEOMETRY` boundary (`SRID 4326`)
- `marine_observations` — Time-series oceanographic & weather observations (`temperature`, `salinity`, `ph`, `dissolved_oxygen`, `chlorophyll`, `wave_height`, `wave_period`, `wind_speed`, `wind_direction`, `current_speed`, `current_direction`, `location` `POINT`)
- `monitoring_stations` — Station metadata and `POINT` coordinates
- `species` — Cataloged species metadata (`common_name`, `scientific_name`, `family`, `genus`, `habitat`)
- `species_observations` — Georeferenced species sightings (`POINT`, `timestamp`, `abundance`)
- `spatial_layers` — GIS layer geometries (`bathymetry`, `habitat_zones`, etc.)
- `dataset_sources` — External dataset metadata records
- `data_ingestion_records` — Ingestion audit and validation summaries

### Running Migrations
From `Backend\` with `venv` activated and `DATABASE_URL` configured:
```powershell
alembic upgrade head
```

> **Supabase Free Tier Note**: Supabase Free projects automatically pause after a period of inactivity. If database connections time out or fail, open the Supabase Dashboard and **resume/restore** the project before starting the backend.

---

## J. Running the Application

Start both services in separate terminals:
- **Backend API**: `http://127.0.0.1:8000`
- **Frontend App**: `http://localhost:5173` (default Vite dev server)
- **Interactive API Docs (Swagger UI)**: `http://127.0.0.1:8000/docs`
- **Health Check Endpoints**:
  - Database health: `GET http://127.0.0.1:8000/api/health/database`
  - Species ML model health: `GET http://127.0.0.1:8000/health`

### Frontend–Backend Communication
The React frontend communicates directly with the FastAPI backend over HTTP (`http://127.0.0.1:8000` / `http://localhost:8000`) using `fetch()` calls, with CORS middleware enabled on FastAPI (`allow_origins=["*"]`). Static ingestion plots are served directly from `http://127.0.0.1:8000/visualizations`.

---

## K. API Reference

| Module | Method | Endpoint | Purpose |
|---|---|---|---|
| Health | `GET` | `/api/health/database` | Verify PostgreSQL/Supabase connectivity |
| Marine Analytics | `GET` | `/api/marine/regions` | List configured ocean regions and observation counts |
| Marine Analytics | `GET` | `/api/marine/latest` | Fetch latest observation for one or all active regions |
| Marine Analytics | `GET` | `/api/marine/history` | Fetch chronological parameter time-series for a region |
| Marine Analytics | `GET` | `/api/marine/comparison` | Fetch paired parameter values for correlation charts |
| Marine Analytics | `GET` | `/api/marine/map` | Fetch geospatial observation points for map rendering |
| Marine Analytics | `GET` | `/api/marine/summary` | Fetch high-level platform observation counts and latest metrics |
| Reports | `POST` | `/api/reports/generate` | Compute statistics/correlations and generate a Groq AI marine report |
| Data Ingestion | `POST` | `/datasets/upload` | Upload CSV/Excel dataset through validation, preprocessing, plots, and AI stages |
| Species ID | `POST` | `/api/species/identify` | Identify species from an uploaded image (DINOv2 + FAISS, 382 species) |
| Species ID | `GET` | `/health` | Check loaded 46-class CNN model status and metadata |
| Species ID | `GET` | `/classes` | List trained species class labels |
| Species ID | `POST` | `/analyze` | Identify species from an uploaded image (46-class CNN) |
| Species ID | `GET` | `/species/info` | Generate ecological species profile via Groq LLM |
| Dataset Search | `GET` | `/search` | Search trusted marine dataset domains via SerpAPI |
| Authentication | `GET` | `/auth/status` | Check backend auth configuration status |
| Authentication | `GET` | `/auth/me` | Return authenticated user payload for a Bearer token |
| Authentication | `POST` | `/auth/verify` | Verify a token payload |

---

## L. Troubleshooting

- **Missing Python dependencies**: Ensure the virtual environment is activated (`.\venv\Scripts\Activate.ps1` inside `Backend\`) and run `pip install -r requirements.txt`.
- **`pydantic-settings` import error**: `Backend/data_ingestion/app/core/config.py` requires `pydantic-settings>=2.0.0`. Install it inside the active `venv` via `pip install pydantic-settings>=2.0.0` or `pip install -r requirements.txt`.
- **Backend startup failures**: Run `uvicorn main:app --reload` from inside the `Backend\` directory (not the repository root) so relative imports (`routes`, `database`, `speciesId`, `data_ingestion`) resolve correctly. Note that `speciesId/router.py` runs `startup_warmup()` on boot, and `ml_models/species_inference.py` loads `dinov2_vits14` via `torch.hub` (requires internet on first run to cache weights).
- **Database connection failures**: Verify `DATABASE_URL` in `Backend\.env` is valid and PostGIS is enabled. Test with `GET http://127.0.0.1:8000/api/health/database`.
- **Supabase paused projects**: Free-tier Supabase projects pause after inactivity. Log into the Supabase dashboard, resume the project, and wait 1–2 minutes before retrying backend requests.
- **Missing environment variables**: Check that `Backend\.env` and `Frontend\.env` exist and contain the required keys (`DATABASE_URL`, `GROQ_API_KEY`, `SERP_API_KEY`, `STORMGLASS_API_KEY`, `VITE_SUPABASE_URL`, `VITE_SUPABASE_PUBLISHABLE_KEY`). Restart Vite (`npm run dev`) after editing `Frontend\.env`.
- **Frontend API connection errors**: Confirm the FastAPI backend is running on port `8000` (`http://127.0.0.1:8000`). Note that `SpeciesIdentificationLayout` calls `http://localhost:8000` while other modules call `http://127.0.0.1:8000`; ensure both resolve locally.
- **npm installation / build failures**: Run `npm install` inside `Frontend\`. If Vite or Tailwind builds fail due to stale artifacts, delete `Frontend\node_modules` and `Frontend\dist`, then re-run `npm install` and `npm run build`.

---

## M. Future Scope (Planned)

The following enhancements are planned and not yet implemented:
- Full PostGIS vector polygon rendering (`regions.boundary` and `spatial_layers`) on the interactive Leaflet map.
- Direct ingestion of uploaded research datasets into core `marine_observations` and `species_observations` database tables.
- Cross-module correlation between environmental parameters and georeferenced species abundance records.
- Persistent database storage for generated reports and server-side PDF/DOCX export.
- Strict Supabase JWT signature verification in `Backend/auth/services/auth_service.py` using `SUPABASE_JWT_SECRET`.
- Unifying frontend API base URLs behind a `VITE_API_BASE_URL` environment variable for production deployment.

---

## N. Contributing

1. Fork or clone the repository.
2. Create a feature branch (`git checkout -b feature/your-feature-name`).
3. Make your changes and keep backend/frontend changes scoped and documented.
4. Test locally (verify FastAPI endpoints via `/docs` and run `npm run build` in `Frontend/`).
5. Submit a pull request with a clear description of your changes.

---

## O. License

Licensing for this repository has not yet been specified (no `LICENSE` file is currently present).
