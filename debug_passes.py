from orbit_engine import OrbitEngine
from tle_loader import fetch_tles
from skyfield.api import wgs84, load

def debug_passes():
    print("Initializing OrbitEngine...")
    engine = OrbitEngine()
    
    print("Fetching TLEs...")
    # Try 'Weather' category first as in the app
    sats = fetch_tles('Weather')
    if not sats:
        print("No satellites fetched!")
        return

    # Pick a common satellite, e.g., NOAA 19 or just the first one
    target_sat = None
    for sat in sats:
        if "NOAA" in sat.name or "METEOR" in sat.name:
            target_sat = sat
            break
    
    if not target_sat:
        target_sat = sats[0]
        
    print(f"Testing with Satellite: {target_sat.name}")
    
    # Default coordinates from app (Dhaka, Bangladesh)
    lat = 23.6850
    lon = 90.3563
    print(f"Observer: {lat}, {lon}")
    
    # Test 1: Standard Check (3 days)
    print("\n--- Test 1: Standard 3 Days ---")
    passes = engine.calculate_passes(target_sat, lat, lon, days=3)
    print(f"Found {len(passes)} passes.")
    for p in passes:
        print(p)
        
    # Test 2: Extended Check (7 days)
    print("\n--- Test 2: Extended 7 Days ---")
    passes_7 = engine.calculate_passes(target_sat, lat, lon, days=7)
    print(f"Found {len(passes_7)} passes.")

    # Test 3: Lower Elevation (0 degrees)
    print("\n--- Test 3: Min Elevation 0 deg ---")
    passes_0 = engine.calculate_passes(target_sat, lat, lon, days=3, min_elevation=0)
    print(f"Found {len(passes_0)} passes.")

    # Test 4: Find All Passes (Scanner)
    print("\n--- Test 4: Find All Passes (Scanner) ---")
    # Test with first 5 satellites
    subset = sats[:5]
    results = engine.find_all_passes(subset, lat, lon, hours=24*7)
    print(f"Scanner found passes for {len(results)}/{len(subset)} satellites.")
    for res in results:
        print(f" - {res['name']}: Max Alt {res['max_alt']:.1f}, Rise {res['rise_time']}")

if __name__ == "__main__":
    debug_passes()
