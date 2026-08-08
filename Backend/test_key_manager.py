import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Override environment arbitrarily prior to dotenv loading, guaranteeing deterministic 3-key tests 
# purely inside application memory without risking unpopulated real keys locally.
os.environ['STORMGLASS_API_KEY'] = 'fake_key_1_masked'
os.environ['STORMGLASS_API_KEY_2'] = 'fake_key_2_masked'
os.environ['STORMGLASS_API_KEY_3'] = 'fake_key_3_masked'

from dotenv import load_dotenv
load_dotenv('.env', override=False) # Ensure we don't clobber the mocked vars above if they didn't exist

from services.stormglass_key_manager import StormglassKeyManager

def verify():
    print("--- Testing Key Manager Initialization ---")
    manager = StormglassKeyManager(start_index=0)
    
    telemetry = manager.get_telemetry()
    print(f"Total active keys mapped: {len(telemetry)}")
    
    print("\n--- Testing Round-Robin Execution ---")
    for i in range(5):
        key = manager.get_available_key()
        label = next((t["env_name"] for t in manager._keys if t["value"] == key), "Unknown")
        print(f"Round {i+1} Selection -> Servicing Label: {label}")
        
    print("\n--- Simulating 429 Rate Limit ---")
    # Simulate marking the 2nd key limited via the explicit value
    manager.mark_key_rate_limited('fake_key_2_masked')
    print("Triggering HTTP 429 exhaustion signal explicitly on Key 2...")
    
    print("\n--- Re-Testing Valid Selection Pathing ---")
    for i in range(4):
        key = manager.get_available_key()
        label = next((t["env_name"] for t in manager._keys if t["value"] == key), "Unknown")
        print(f"Round {i+1} Selection -> Servicing Label: {label}")
        
    print("\nScript finished natively. 0 external network requests executed.")

if __name__ == '__main__':
    verify()
