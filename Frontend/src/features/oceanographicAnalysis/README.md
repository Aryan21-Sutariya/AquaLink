# Oceanographic Analysis Module

## Overview
The Oceanographic Analysis Module is designed to provide real-time marine environmental monitoring. It displays essential parameters such as Surface Temperature, Salinity, Wave Height, and the status of Active Stations. A primary feature is the interactive map which visualizes active measurement stations and their reported parameter ranges.

## Folder Structure
- `OceanographicLayout.jsx`: The main layout component serving the Oceanographic Analysis feature, containing tabs and the overarching dashboard layout.
- `components/StatCards.jsx`: Displays key summary statistics at the top of the interface.
- `components/MapPanel.jsx`: Implements the interactive `react-leaflet` map along with dynamic markers and legends.
- `components/FiltersPanel.jsx`: Houses the parameter toggles and the station status summary block on the side panel.

## Integration Guidelines for Backend Developers
The UI currently relies on hardcoded data. To fully integrate this component with a live backend:

1. **StatCards Data**
   - The UI currently maps over a `stats` array in `StatCards.jsx`.
   - **Backend Requirement:** Provide an endpoint (e.g., `GET /api/oceanographic/summary`) that returns real-time metrics for Temperature, Salinity, Wave Height, and Station States.

2. **Map Stations Data**
   - In `MapPanel.jsx`, the map renders markers based on `mockStations`.
   - **Backend Requirement:** Provide a geographical JSON array or GeoJSON feature collection (e.g., `GET /api/oceanographic/stations`) representing physical sensors in the ocean.
   - **Data Format Needed per Station:**
     ```json
     {
       "id": "uuid",
       "name": "Station Name",
       "lat": 19.0760,
       "lng": 72.8777,
       "temp": 28,
       "status": "active"
     }
     ```

3. **Parameter Filtering**
   - `FiltersPanel.jsx` contains parameter filters (Temperature, Salinity, etc.).
   - **Backend Requirement:** The frontend will pass chosen parameter queries to the stations endpoint. The backend should handle these filters and potentially return updated data (or layered density data).

4. **Dependencies**
   - We use `react-leaflet` and `leaflet` for mapping.
   - Ensure the frontend receives proper CORS headers to fetch tiles or map data if relying on an internal geoserver in the future.
