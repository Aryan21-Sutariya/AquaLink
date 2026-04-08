import os
import requests
from dotenv import load_dotenv

# Ensure we always load the .env in the same directory as this file
env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path=env_path, override=True)

SERP_API_URL = "https://serpapi.com/search.json"

# Simple in-memory dictionary cache to prevent redundant API calls
_search_cache = {}

def call_serpapi(query: str) -> dict:
    """
    Appends marine/ocean keywords, checks the cache, and calls SerpAPI.
    """
    # Fetch dynamically so it always gets the latest
    SERP_API_KEY = os.getenv("SERP_API_KEY")
    if not SERP_API_KEY or SERP_API_KEY == "your_serpapi_key_here":
        raise Exception("SERP_API_KEY environment variable is not configured. Add it to .env")
        
    modified_query = f"{query} dataset ocean marine data file csv netcdf"
    
    # Check simple cache
    if modified_query in _search_cache:
        print("Using cached API results for:", modified_query)
        return _search_cache[modified_query]
        
    params = {
        "q": modified_query,
        "api_key": SERP_API_KEY,
        "engine": "google"
    }
    
    response = requests.get(SERP_API_URL, params=params)
    
    if response.status_code != 200:
        raise Exception(f"SerpAPI Error ({response.status_code}): {response.text}")
        
    data = response.json()
    if "error" in data:
        raise Exception(f"SerpAPI responded with error: {data['error']}")
        
    # Store raw data in cache
    _search_cache[modified_query] = data
    return data

def process_results(data: dict) -> list:
    """
    Extracts title, link, snippet, and source (displayed_link) from SerpAPI data.
    """
    organic_results = data.get("organic_results", [])
    processed = []
    
    for item in organic_results:
        processed.append({
            "title": item.get("title", "No title"),
            "link": item.get("link", ""),
            "snippet": item.get("snippet", ""),
            "source": item.get("displayed_link", ""),
            "type": "Dataset"
        })
        
    return processed
