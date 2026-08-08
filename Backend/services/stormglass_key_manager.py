import os
import logging

logger = logging.getLogger(__name__)

class StormglassKeyManager:
    """
    Manages multiple Stormglass API keys asynchronously to gracefully navigate HTTP 429 quota exhaustion.
    Implements a round-robin deterministic selection matrix. 
    Values are inherently masked and only retained implicitly in active application memory.
    """
    def __init__(self, start_index=0):
        self._keys = []
        self._current_index = start_index
        self._load_keys()
        
    def _load_keys(self):
        # Standard configuration anchors
        env_names = ['STORMGLASS_API_KEY', 'STORMGLASS_API_KEY_2', 'STORMGLASS_API_KEY_3']
        for name in env_names:
            val = os.getenv(name)
            if val and val.strip():
                self._keys.append({
                    "env_name": name,
                    "value": val.strip(),
                    "status": "available"
                })

    def get_available_key(self) -> str:
        """
        Retrieves an available API key using a determinisic round-robin rotation strategy.
        Skips automatically any keys flagged gracefully as rate_limited.
        """
        if not self._keys:
            raise Exception("All configured Stormglass API keys are currently unavailable.")
            
        attempts = 0
        num_keys = len(self._keys)
        
        while attempts < num_keys:
            idx = self._current_index % num_keys
            item = self._keys[idx]
            
            # Step forward eagerly for the next round-robin run
            self._current_index += 1
            attempts += 1
            
            if item["status"] == "available":
                return item["value"]
                
        raise Exception("All configured Stormglass API keys are currently unavailable.")

    def mark_key_rate_limited(self, current_key_value: str):
        """
        Marks an API key as exhausted safely if an HTTP 429 Limit is triggered natively by Stormglass endpoints.
        Do NOT invoke on HTTP 400/401/403/500 errors.
        """
        for item in self._keys:
            if item["value"] == current_key_value:
                item["status"] = "rate_limited"
                return

    def get_telemetry(self):
        """
        Yields safe telemetry status of key pools strictly masking actual values.
        """
        return [{"env_name": k["env_name"], "status": k["status"]} for k in self._keys]

# Globally instantiated singleton strictly for the application memory space
# The configurable start_index permits shifting the initial key upon execution.
key_manager = StormglassKeyManager()
