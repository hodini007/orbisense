import requests
import os
from skyfield.api import Loader, EarthSatellite

# Cache directory
CACHE_DIR = "tle_cache"
if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)

load = Loader(CACHE_DIR)

# CelesTrak URLs
TLE_SOURCES = {
    "Weather": "https://celestrak.org/NORAD/elements/gp.php?GROUP=weather&FORMAT=tle",
    "NOAA": "https://celestrak.org/NORAD/elements/gp.php?GROUP=noaa&FORMAT=tle",
    "Earth Resources": "https://celestrak.org/NORAD/elements/gp.php?GROUP=resource&FORMAT=tle",
    "Active": "https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=tle",
    "Space Stations": "https://celestrak.org/NORAD/elements/gp.php?GROUP=stations&FORMAT=tle",
    "Starlink": "https://celestrak.org/NORAD/elements/gp.php?GROUP=starlink&FORMAT=tle",
    "Amateur Radio": "https://celestrak.org/NORAD/elements/gp.php?GROUP=amateur&FORMAT=tle"
}

def fetch_tles(category="Weather"):
    """
    Fetches TLEs for a given category. 
    Returns a list of EarthSatellite objects.
    """
    url = TLE_SOURCES.get(category)
    if not url:
        raise ValueError(f"Category {category} not found.")
    
    # Check if we should re-download (simple daily strategy or always check)
    # Skyfield loader handles Basic caching, but for TLEs we often want fresh ones.
    # We'll use Skyfield's load.tle which handles caching nicely or requests for explicit control.
    
    print(f"Loading TLEs for {category}...")
    
    # Using Skyfield's loader to manage the file
    filename = f"{category.lower().replace(' ', '_')}.txt"
    filepath = os.path.join(CACHE_DIR, filename)
    
    # Check if file is older than 1 day, if so, delete to force refresh
    import time
    if os.path.exists(filepath):
        file_age = time.time() - os.path.getmtime(filepath)
        if file_age > 86400: # 24 hours
             os.remove(filepath)

    try:
        # download=True will fetch if missing
        satellites = load.tle_file(url, filename=filename) 
        
        # load.tle_file returns a list of EarthSatellite objects in recent Skyfield versions
        if isinstance(satellites, list):
            sat_list = satellites
        else:
            # Fallback for older versions or dict return
            sat_list = list(satellites.values())
            
        print(f"Loaded {len(sat_list)} satellites.")
        return sat_list
        
    except Exception as e:
        print(f"Error loading TLEs: {e}")
        class DummySat:
            def __init__(self, err): self.name = err
        return [DummySat(f"Fail: {str(e)[:40]}")]

def get_satellite_names(category="Weather"):
    sats = fetch_tles(category)
    return [s.name for s in sats]
