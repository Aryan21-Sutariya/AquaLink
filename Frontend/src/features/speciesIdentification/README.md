# Species Identification Module

## Overview
The Species Identification module provides an interface for users to upload or search marine species images. The AI model processes the images and displays them in a grid, showing scientific names, common names, classification confidence, and behavioral tags.

## Components
- `SpeciesIdentificationLayout.jsx`: Main routing layout displaying the header, search/upload bar, tabs, and the active grid.
- `components/SearchBar.jsx`: Input for text searches and the 'Upload Image' call to action.
- `components/AIStatusBar.jsx`: Displays the current AI model version and training statistics.
- `components/SpeciesGrid.jsx`: Iterates over identified species data to build stylized cards containing images, taxonomy, confidence badges, and tags. Displays placeholder state for pending analysis.

## Integration Guidelines
To fully integrate this frontend module with the backend AI service, please use the following patterns:

1. **Species Grid Data API**
   - **Expects**: The `SpeciesGrid.jsx` needs an array of objects representing identified species. Currently rendered using mock data.
   - **Data Format**:
     ```json
     [
       {
         "id": "uuid",
         "scientificName": "Amphiprion ocellaris",
         "commonName": "Clownfish",
         "family": "Pomacentridae",
         "match": 98,
         "tags": ["Coral Reefs", "Tropical Waters"],
         "image": "https://url-to-image.jpg"
       }
     ]
     ```
   - **Action**: Fetch this from a `GET /api/species/recent` or similar analytics endpoint upon component mount.

2. **Image Upload API**
   - **Action**: Bind the `Upload Image` button in `SearchBar.jsx` to an invisible `<input type="file" />`.
   - **Endpoint**: Submit `FormData` to `POST /api/species/analyze`. The backend inference server should process the image and return the data object (as formatted above), which can then dynamically appear as a new card in the top-left slot of the grid.

3. **Pending Pipeline**
   - If an analysis takes time, transition a specific box into the "Awaiting Classification" loading state before rendering the card content once the Socket/Polling response arrives.
