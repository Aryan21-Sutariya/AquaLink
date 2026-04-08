TRUSTED_DOMAINS = [
    "noaa.gov",
    "nasa.gov",
    "kaggle.com",
    "data.gov",
    "copernicus.eu",
    "whoi.edu",
    "marine.copernicus.eu"
]

def filter_trusted_domains(results: list) -> list:
    """
    Filters the SERP list so that only specific authorized domains are returned.
    """
    filtered = []
    for item in results:
        link = item.get("link", "").lower()
        if any(domain in link for domain in TRUSTED_DOMAINS):
            filtered.append(item)
    return filtered
