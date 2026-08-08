"""
AquaLink Nexus Region Definitions
These coordinates signify isolated representative centroids used specifically for constrained Stormglass sampling.
Do NOT use these as true volumetric boundaries.
"""

MARINE_REGIONS = {
    "arabian_sea": {
        "id": "arabian_sea",
        "display_name": "Arabian Sea",
        "latitude": 18.5204,
        "longitude": 72.8500,
        "reasoning": "Standard user-supplied test coordinate bounding Mumbai / Arabian Sea."
    },
    "indian_ocean": {
        "id": "indian_ocean",
        "display_name": "Indian Ocean",
        "latitude": -15.0000,
        "longitude": 80.0000,
        "reasoning": "Central Indian Basin, neutral latitude commonly used for overarching Indian Ocean telemetry."
    },
    "pacific_ocean": {
        "id": "pacific_ocean",
        "display_name": "Pacific Ocean",
        "latitude": 0.0000,
        "longitude": -140.0000,
        "reasoning": "Equatorial Pacific coordinate widely utilized in ENSO baseline measurements."
    },
    "atlantic_ocean": {
        "id": "atlantic_ocean",
        "display_name": "Atlantic Ocean",
        "latitude": 15.0000,
        "longitude": -45.0000,
        "reasoning": "Mid-Atlantic centralized location clear of terrestrial distortions."
    },
    "arctic_ocean": {
        "id": "arctic_ocean",
        "display_name": "Arctic Ocean",
        "latitude": 85.0000,
        "longitude": 0.0000,
        "reasoning": "Central Arctic polar boundary representative of pure Arctic surface conditions."
    },
    "southern_ocean": {
        "id": "southern_ocean",
        "display_name": "Southern Ocean",
        "latitude": -60.0000,
        "longitude": 0.0000,
        "reasoning": "Latitude -60 is the formal international treaty boundary marking the Southern Ocean."
    },
    "mediterranean_sea": {
        "id": "mediterranean_sea",
        "display_name": "Mediterranean Sea",
        "latitude": 35.0000,
        "longitude": 18.0000,
        "reasoning": "Central Ionian Sea representing a deep, unified Mediterranean telemetry anchor."
    }
}
