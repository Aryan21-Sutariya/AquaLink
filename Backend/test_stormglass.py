import os
import httpx
import asyncio
import time
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv('.env')

API_KEY = os.getenv('STORMGLASS_API_KEY')
BASE_URL = "https://api.stormglass.io/v2/weather/point"

async def test_stormglass():
    if not API_KEY:
        print("Error: STORMGLASS_API_KEY is not configured in .env.")
        return

    lat = 18.5204
    lon = 72.8500
    params = "waterTemperature,waveHeight,wavePeriod,windSpeed,windDirection,currentSpeed,currentDirection"
    
    # 1 year historical
    end_date = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    start_date = end_date - timedelta(days=365)
    
    start = start_date.isoformat().replace("+00:00", "")
    if not start.endswith('Z'): start += "Z"
    end = end_date.isoformat().replace("+00:00", "")
    if not end.endswith('Z'): end += "Z"
    
    req_params = {
        "lat": lat,
        "lng": lon,
        "params": params,
        "start": start,
        "end": end
    }
    
    print("Executing 1-Year Stormglass Diagnostic...")
    start_time = time.time()
    
    async with httpx.AsyncClient() as client:
        response = await client.get(
            BASE_URL,
            params=req_params,
            headers={"Authorization": API_KEY}
        )
        
        elapsed = time.time() - start_time
        print(f"HTTP Status: {response.status_code}")
        print(f"Response Time: {elapsed:.3f} s")
        print(f"Requested Start: {start}")
        print(f"Requested End: {end}")
        
        print("--- HTTP Headers ---")
        for k, v in response.headers.items():
             print(f"{k}: {v}")
        print("--------------------")

        if response.status_code == 200:
            data = response.json()
            hours = data.get("hours", [])
            print(f"Entries Returned: {len(hours)}")
            print(f"Approximate Size (bytes): {len(response.content)}")
            
            if len(hours) >= 2:
                hr1 = datetime.fromisoformat(hours[0]['time'].replace('Z', '+00:00'))
                hr2 = datetime.fromisoformat(hours[1]['time'].replace('Z', '+00:00'))
                diff = (hr2 - hr1).total_seconds() / 3600
                print(f"Time Resolution: {diff} hours")
                
                print(f"First Entry Time: {hours[0]['time']}")
                print(f"Last Entry Time: {hours[-1]['time']}")
        else:
            print("Request Failed.")
            try: print(response.json())
            except: print(response.text)

if __name__ == "__main__":
    asyncio.run(test_stormglass())
