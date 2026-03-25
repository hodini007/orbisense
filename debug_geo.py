from orbit_engine import OrbitEngine
from tle_loader import fetch_tles
from skyfield.api import wgs84

def check_geo_visibility():
    engine = OrbitEngine()
    sats = fetch_tles('Weather')
    
    # Dhaka
    lat = 23.6850
    lon = 90.3563
    observer = wgs84.latlon(lat, lon)
    t = engine.ts.now()

    targets = ["METEOSAT-10 (MSG-3)", "HIMAWARI-8"]
    
    print(f"Observer: {lat}, {lon}")
    
    for name in targets:
        sat = next((s for s in sats if name in s.name), None)
        if not sat:
            print(f"Could not find {name}")
            continue
            
        print(f"\nChecking {sat.name}...")
        
        # Check current position
        geo = sat.at(t)
        alt, az, dist = (sat - observer).at(t).altaz()
        print(f"Current Alt: {alt.degrees:.2f} deg, Az: {az.degrees:.2f} deg")
        
        if alt.degrees > 0:
            print("Status: CURRENTLY VISIBLE")
        else:
            print("Status: BELOW HORIZON")
            
        # Run pass calculation
        passes = engine.calculate_passes(sat, lat, lon, days=1)
        print(f"Calculated Passes (Next 24h): {passes}")

if __name__ == "__main__":
    check_geo_visibility()
