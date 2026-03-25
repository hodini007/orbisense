from orbit_engine import OrbitEngine
from tle_loader import fetch_tles

def debug_noaa_scanner():
    print("Fetching NOAA TLEs...")
    sats = fetch_tles('NOAA')
    print(f"Loaded {len(sats)} satellites.")
    
    if not sats:
        print("No satellites found.")
        return

    engine = OrbitEngine()
    lat = 23.6850
    lon = 90.3563
    
    print("Running find_all_passes_v2 for NOAA (7 days, 0 deg)...")
    results = engine.find_all_passes_v2(sats, lat, lon, hours=168, min_elevation=0)
    
    print(f"Found {len(results)} passes.")
    
    # Filter for NOAA 19 only
    sats = [s for s in sats if "NOAA 19" in s.name]
    print(f"Testing with {len(sats)} satellites (NOAA 19 only).")

    print("Running find_all_passes_v2 for NOAA (7 days, 0 deg)...")
    results = engine.find_all_passes_v2(sats, lat, lon, hours=168, min_elevation=0)
    
    print(f"Found {len(results)} passes.")
    for res in results:
        print(res)

if __name__ == "__main__":
    debug_noaa_scanner()
