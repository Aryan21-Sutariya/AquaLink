import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from dotenv import load_dotenv

load_dotenv('.env')
from services.stormglass_key_manager import StormglassKeyManager

def run():
    manager = StormglassKeyManager(start_index=0)
    print(f"Active Key Count: {len(manager._keys)}")
    
    for item in manager._keys:
        if "2" in item["env_name"]:
            label = "Key 2"
        elif "3" in item["env_name"]:
            label = "Key 3"
        else:
            label = "Key 1"
        print(f"Loaded: {label}")
        
    print("Network requests made: 0")

if __name__ == "__main__":
    run()
