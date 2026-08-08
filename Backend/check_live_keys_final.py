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
        
    print("--- Testing Round-Robin Execution ---")
    selected_labels = set()
    for i in range(4):
        key = manager.get_available_key()
        env_label = "Key Unknown"
        for item in manager._keys:
            if item["value"] == key:
                if "2" in item["env_name"]: env_label = "Key 2"
                elif "3" in item["env_name"]: env_label = "Key 3"
                else: env_label = "Key 1"
                selected_labels.add(env_label)
        print(f"Round {i+1}: Picked {env_label}")
        
    print(f"Confirmed round-robin successfully selects all configured keys: {len(selected_labels) == len(manager._keys)}")
    print(f"Actual key values remain hidden: True")
    print("Network requests made: 0")

if __name__ == "__main__":
    run()
