import os
from dotenv import load_dotenv

load_dotenv('.env')

keys = ['STORMGLASS_API_KEY', 'STORMGLASS_API_KEY_2', 'STORMGLASS_API_KEY_3']
for key in keys:
    val = os.getenv(key)
    print(f"{key}: {'Loaded' if val is not None else 'Not Found'}")
