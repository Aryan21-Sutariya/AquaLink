# Aqualink Nexus - Dashboard Feature

## Overview
This feature module implements the main Analytics Dashboard for AquaLink Nexus frontend. 
It follows a component-based structure utilizing React, Tailwind CSS, Recharts for data visualization, and Lucide for icons.
The theme is a dark ocean-inspired aesthetic, using deep navy, cyan (`#00E5FF`), and teal (`#00D1B2`).

## Folder Structure
```
src/features/dashboard/
├── components/          # Dashboard specific sub-components
│   ├── TopNav.jsx       # The global navigation sidebar/top bar
│   ├── StatCards.jsx    # The row of high-level overview metrics (Active Datasets, etc.)
│   └── ChartPanel.jsx   # Data visualization grid containing the Recharts graph panels
├── DashboardLayout.jsx  # The main composition layout tying together the UI
└── README.md            # This documentation file
```

## Backend Integration Points

To integrate this module with real backend data, replace the static arrays currently used in the components:

1. **Stat Cards Data** (`StatCards.jsx`):
   Create an endpoint `GET /api/v1/dashboard/stats` yielding data:
   ```json
   {
       "activeDatasets": 1247,
       "datasetsTrend": "+12% from last month",
       "speciesIdentified": 342,
       "oceanographicParams": 23,
       "monitoringStations": 156,
       "stationsOperationalPercent": 98
   }
   ```
   Map these key metrics dynamically in `StatCards.jsx`.

2. **Oceanographic Charts** (`ChartPanel.jsx`):
   Create an endpoint `GET /api/v1/dashboard/ocean-metrics?timeframe=1Y` yielding:
   ```json
   [
     { "month": "Jan", "salinity": 34.0, "chlorophyll": 1.8, "do": 8.5 },
     ...
   ]
   ```
   Pass the array to the `data` prop of both `<LineChart>` elements.

## Styling Implementation Details
- Styles heavily utilize generic `Tailwind CSS`.
- Reusable classes like `.glass-panel` and `.card-hover` are defined centrally in `src/index.css` via `@apply`.
- Animations exist via group-hover scales and pseudo-element shadows configured for modern sleek aesthetics.

## Installation / Setup
In the `Frontend` root directory:
1. Initialize dependencies using:
   `npm install`
2. Run development server:
   `npm run dev`
