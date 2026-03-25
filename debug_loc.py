from orbit_engine import OrbitEngine
from tle_loader import fetch_tles
from skyfield.api import wgs84
import datetime

def debug_loc():
    print("Initializing...")
    engine = OrbitEngine()
    sats = fetch_tles('Weather')
    
    # User coordinates from screenshot
    lat = 54.17
    lon = 26.52
    
    print(f"Checking for Observer: {lat}, {lon}")
    
    # Test specific satellite if possible, or just scan all
    # Let's find a NOAA sat
    target = next((s for s in sats if "NOAA 19" in s.name), sats[0])
    print(f"Targeting: {target.name}")
    
    # Check 1: Calculate Passes (Single)
    passes = engine.calculate_passes(target, lat, lon, days=1)
    print(f"Simple Pass Check (24h): {passes}")
    
    # Check 2: Scanner (All)
    print("Running Scanner (7 days, 0 min el)...")
    results = engine.find_all_passes(sats, lat, lon, hours=168, min_elevation=0)
    
    print(f"Scanner Results: {len(results)} found.")
    for res in results[:5]:
        print(f" - {res['name']}: {res['rise_time']} (Max Alt: {res['max_alt']:.1f})")

if __name__ == "__main__":
    debug_loc()
