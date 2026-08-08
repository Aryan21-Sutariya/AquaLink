import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from config.regions import MARINE_REGIONS

def run_tests():
    ids = set()
    coords = set()
    failed = False
    
    print("--- Region Configuration Validation ---")
    
    for key, data in MARINE_REGIONS.items():
        print(f"\nEvaluating: {data['display_name']} ({data['id']})")
        print(f"Coordinates: Lat {data['latitude']}, Lon {data['longitude']}")
        print(f"Reasoning: {data['reasoning']}")
        
        # Uniqueness of ID
        if data['id'] in ids:
            print(f"FAILED: ID {data['id']} is duplicated.")
            failed = True
        ids.add(data['id'])
        
        # Display name check
        if not data.get('display_name'):
            print("FAILED: Missing display name.")
            failed = True
            
        # Bounds check
        lat = data['latitude']
        lon = data['longitude']
        if not (-90 <= lat <= 90):
            print(f"FAILED: Latitude {lat} out of bounds.")
            failed = True
        if not (-180 <= lon <= 180):
            print(f"FAILED: Longitude {lon} out of bounds.")
            failed = True
            
        # Duplicate coordinates check
        coord_pair = (lat, lon)
        if coord_pair in coords:
            print(f"FAILED: Duplicate coordinates {coord_pair}.")
            failed = True
        coords.add(coord_pair)
        
    print("\n--- Summary ---")
    print(f"Total Regions Processed: {len(MARINE_REGIONS)}")
    print(f"Validation Result: {'SUCCESS' if not failed else 'FAILED'}")
    print("Network requests made: 0")

if __name__ == "__main__":
    run_tests()
