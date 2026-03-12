# Aqualink Nexus - Data Ingestion Feature

## Overview
This feature module implements the Data Ingestion interface for the AquaLink Nexus frontend. It provides a structured UI for uploading marine research data, configuring metadata, monitoring validation pipelines, and viewing upload history.

## Folder Structure
```
src/features/dataIngestion/
├── components/                 
│   ├── DataConfiguration.jsx   # Form for survey date, location, etc.
│   ├── FileUploadArea.jsx      # Drag & Drop upload zone
│   ├── ValidationPipeline.jsx  # Status list for data quality checks
│   ├── RecommendedFormats.jsx  # List of acceptable formats
│   └── RecentUploads.jsx       # History of uploaded files
├── DataIngestionLayout.jsx     # Main composition layout
└── README.md                   # Documentation
```

## Backend Integration Points

1. **File Upload** (`FileUploadArea.jsx`):
   Connect the "Browse Files" and dropzone to a multipart form-data endpoint like `POST /api/v1/ingestion/upload`.

2. **Validation Pipeline** (`ValidationPipeline.jsx`):
   Stream ongoing status updates via WebSocket or long-polling from an endpoint like `GET /api/v1/ingestion/status/:jobId` to reflect the progress of tasks such as 'Format validation' and 'Metadata extraction'.

3. **Recent Uploads** (`RecentUploads.jsx`):
   Fetch history data from `GET /api/v1/ingestion/history` returning an array of objects `{ "name": "...", "time": "..." }` and map to the list.
