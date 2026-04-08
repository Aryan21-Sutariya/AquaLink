# Dataset Search Feature

## Overview
This feature provides a robust search interface for querying and discovering external marine and oceanography datasets across the web. It is designed to match the dark ocean UI aesthetic of the AquaLink Nexus platform.

## Architecture
- **Pages**: `pages/DatasetSearch.jsx` (Main page container and state management)
- **Components**:
  - `components/SearchBar.jsx`: The hero search input with examples and submit logic.
  - `components/ResultCard.jsx`: A reusable card displaying dataset snippets, tags, sources, and external links.
  - `components/Loader.jsx`: A skeleton loader representing the loading state when executing a semantic search.

## State Management
- Utilizing React `useState` hooks for handling the search `query`, search `results`, `isLoading` state, and `hasSearched` toggle.
- For backend integration, move state logic to custom hooks e.g., `useDatasetSearch()`.

## Backend & Database Integration Guide

### 1. API Endpoints Needed
When integrating the backend, you'll need the following endpoints:
- `GET /api/v1/datasets/search?q={query}`
  Returns a list of datasets matching the query.
  
**Expected Payload:**
```json
{
  "status": "success",
  "data": [
    {
      "id": "123",
      "title": "Fish Dataset – Kaggle",
      "link": "https://kaggle.com/...",
      "snippet": "A dataset of fish species images...",
      "source": "kaggle.com",
      "tag": "Dataset"
    }
  ],
  "meta": {
    "totalCount": 14,
    "took": 120
  }
}
```

### 2. Implementation Steps
1. In `pages/DatasetSearch.jsx`, locate the `handleSearch` function.
2. Replace the `setTimeout` mock API call with a real `fetch` or `axios` request to your backend endpoints.
3. Remove the `MOCK_DATA` static array.
4. Update the data mappings if the backend returns a slightly different shape.

### 3. Database Schema Recommendations
If you plan to cache or index these datasets in your own database, a recommended PostgreSQL/MongoDB schema is:
- `id` (UUID or ObjectId)
- `title` (String, Indexed)
- `url` (String, Unique)
- `snippet_description` (Text)
- `domain_source` (String)
- `type_tag` (Enum: Dataset, API, Research)
- `metadata` (JSONB / Map for extra tags, categories)

## Styling
- Utilizes pure **Tailwind CSS**.
- **Dark Theme Palette**: 
  - Backgrounds: `#06142B`, `#0A1F3D`, `#0F2A4F`
  - Accents: `#00E5FF`, `#00D1B2`
  - Text: `#E6F7FF`, `#9CC7E6`
- **Effects**: Hover scaling, border glows, and custom pulse animations for loaders.
