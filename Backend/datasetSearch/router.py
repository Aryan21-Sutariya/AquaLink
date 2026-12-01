from fastapi import APIRouter, Depends, Query, HTTPException
from auth.deps import get_current_user
from datasetSearch.services.search_service import call_serpapi, process_results
from datasetSearch.utils.filters import filter_trusted_domains
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/search")
async def search(
    query: str = Query(..., min_length=1, description="Search term for marine datasets"),
    current_user: dict = Depends(get_current_user),
):
    logger.info(f"Received search query: {query}")
    if not query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    try:
        # Step 1: Call SerpAPI with modified query
        raw_results = call_serpapi(query)
        
        # Step 2: Format and extract required fields
        processed = process_results(raw_results)
        
        # Step 3: Filter by trusted marine domains
        filtered_results = filter_trusted_domains(processed)
        
        # Optional: Rank preferred domains (NOAA and NASA prioritize)
        def rank(item):
            link = item.get("link", "").lower()
            if "noaa.gov" in link or "nasa.gov" in link:
                return 0
            return 1
            
        filtered_results.sort(key=rank)
        
        # Step 4: Constrain length to top 10
        final_results = filtered_results[:10]
        
        logger.info(f"Returning {len(final_results)} results for query: {query}")
        return {"results": final_results}
        
    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
