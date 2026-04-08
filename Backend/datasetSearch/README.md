# Dataset Search Backend

This is the microservice backend responsible for the Dataset Search functionality in AquaLink Nexus.
It searches google via SerpAPI, applying precise ocean/marine database keywords and whitelisting specific trusted sources (NASA, NOAA, and Copernicus, etc). 

## Setup Instructions

1. Ensure Python 3.10+ is installed.
2. Open a terminal in this directory (`d:\S055 Aryan Sutariya\Aqualink\Backend\datasetSearch`).
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create an API account at [SerpAPI](https://serpapi.com/) to get a key.
5. In your `.env` file, replace `your_serpapi_key_here` with your actual SerpAPI key.

## Run Server

Launch the development API backend using `uvicorn`:
```bash
uvicorn main:app --reload
```
The API server will run at `http://127.0.0.1:8000`.

## Testing

```bash
curl http://127.0.0.1:8000/search?query=SST%20arabian%20sea
```

## Frontend Integration Tips

In your frontend `pages/DatasetSearch.jsx` edit the `handleSearch` function:

```javascript
  const handleSearch = async () => {
    if (!query.trim()) return;
    
    setIsLoading(true);
    setHasSearched(true);
    
    try {
      const response = await fetch(`http://127.0.0.1:8000/search?query=${encodeURIComponent(query)}`);
      const data = await response.json();
      
      setResults(data.results || []);
    } catch (error) {
      console.error("Failed to fetch API:", error);
      setResults([]);
    } finally {
      setIsLoading(false);
    }
  };
```

*Note: Ensure both React and FastAPI servers are simultaneously running!*
