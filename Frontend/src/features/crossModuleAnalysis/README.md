# Cross-Module Analysis Module

## Overview
The Cross-Module Analysis dashboard connects datasets across various AquaLink modules (Oceanographic, Species Identification, Spatial Mapping) to uncover significant environmental and biological correlations. This provides scientists and analysts with visual representations of complex interactions (e.g., how water temperature impacts species abundance).

## Components
- `CrossModuleLayout.jsx`: Main routed container, rendering the filter controls and dynamically switching out views via tabs (Correlations, Temporal Trends, etc.).
- `components/FilterControls.jsx`: Offers parameters (Species, Region, Time Range) letting the user scope their multi-variate search.
- `components/CorrelationMatrix.jsx`: A quick-read table ranking different correlations by positive/negative strength via colored progress bars.
- `components/AbundanceScatterChart.jsx`: Using Recharts, maps the raw overlapping distribution parameters on an X/Y axis (e.g., Temperature vs Abundance) to visualize the curve.
- `components/AnalysisStats.jsx`: High-level aggregated statistics covering the volume of data currently scoped.

## Integration Guidelines
To fully integrate this frontend module with the data engine:

1. **Filtering API**
   - The interactions in `FilterControls.jsx` (onchange events) should be debounced and fired to a common endpoint (e.g., `POST /api/analytics/cross-module`) which returns the full suite of correlations and plot points expected by the bottom components.

2. **Recharts Data formatting**
   - `AbundanceScatterChart.jsx` expects an array of point objects:
     ```json
     [
       { "temp": 18, "abundance": 42 },
       { "temp": 24, "abundance": 90 }
     ]
     ```
   - Ensure the backend scales the data down effectively (e.g., binning) so that millions of points are not passed to Recharts at once, preserving browser rendering framerates.

3. **Matrix Data format**
   - `CorrelationMatrix.jsx` maps over variables:
     ```json
     [
       { "label": "Temperature x Abundance", "value": 0.85, "color": "bg-emerald-500" }
     ]
     ```
   - Colors should be determined client-side based on the `value`, so your API should simply provide the `float` correlation factor (e.g. Pearson's r), and the frontend `getColorForCorrelation(r)` utility will handle assigning the correct Tailwind class.
