# Spatial Mapping & GIS Module

## Overview
The Spatial Mapping & GIS module provides an interface for users to visualize and analyze geospatial marine data. It features interactive layers, satellite views, and data toggles (such as Bathymetry, Habitat Zones, and protected areas).

## Components
- `SpatialMappingLayout.jsx`: Main routing layout, framing the stats and splitting the view into the sidebar and map area grids.
- `components/StatCards.jsx`: Shows high-level coverage areas, active station counts, and species mapped numbers.
- `components/Sidebar.jsx`: The left column providing user control over map layers (opacity ranges, toggles) and export options.
- `components/MapArea.jsx`: Renders the main `Leaflet` driven satellite map display with overlay widgets and custom SVG pins dynamically reflecting layer states.

## Integration Guidelines

1. **Map Tile Layers**
   - The map uses an Esri World Imagery satellite layer by default.
   - For backend/DevOps: If deploying into environments with strict internet access, ensure the GIS basemap tile URLs are updated to point to internal Web Map Service (WMS) endpoints.

2. **GeoJSON & Vector Layers**
   - Currently, map markers are driven by a mock array of coordinates.
   - **Backend Requirement**: Provide geographical endpoints (`GET /api/gis/layers/{type}`) returning GeoJSON polygons and MultiPoints matching the requested Sidebar layers (Bathymetry contours, Habitat zone polygons, etc).
   
3. **Data Exporting**
   - **Action**: Bind the `Export` buttons in `Sidebar.jsx`. 
   - PNG export can be hooked up directly to a Leaflet-image or HTML2Canvas plugin on the frontend.
   - GeoJSON export should trigger a download of the active layers fetched directly from the backend, to ensure data completeness.
