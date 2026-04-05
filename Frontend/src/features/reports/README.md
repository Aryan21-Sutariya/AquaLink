# Reports Module

## Overview
The Reports Module allows users to configure, generate, and download custom analytics documentation of their marine platforms. It offers tools for customizing data ranges, visualizing high-level system reporting metrics, and tracking historical exports.

## Components
- `ReportsLayout.jsx`: The primary dashboard structuring the Quick Actions, generation configurations, and download panels in a cohesive responsive grid layout.
- `components/QuickActions.jsx`: Displays the top shortcuts for commonly generated dataset reports.
- `components/StatCards.jsx`: Outputs macro-level counters for reports generated and automated workflows.
- `components/ReportConfiguration.jsx`: The active form wrapper controlling the parameters for a new report request.
- `components/TrendSnapshot.jsx`: Visualizes system volume/performance over the last 6 months using an interactive AreaChart from Recharts.
- `components/ExportFormats.jsx`: Contains the file-type download selection buttons.
- `components/RecentReports.jsx`: A quick-history list showing the final rendered reports available for immediate re-download.

## Integration Guidelines
To fully integrate this frontend module with a backend database reporting engine:

1. **Generation Trigger Options**
   - In `ReportConfiguration.jsx`, bind the `Generate Report` onClick event. Form state (Title, Range, Type, and the boolean `sections` checkbox array) should be packaged and sent off to your async worker backend (`POST /api/reports/generate`). 
   - A websocket or long-polling task should ideally report progress back to the user until a file payload is ready.

2. **Fetching Download Files**
   - `ExportFormats.jsx` or `RecentReports.jsx` elements should fire `GET /api/reports/download/{id}`. The browser will handle downloading the provided MIME type natively.

3. **Dynamic Recharts Data**
   - Connect the AreaChart in `TrendSnapshot.jsx` to live aggregation endpoints instead of static objects to visualize genuine historical traffic or survey trends on your server.
