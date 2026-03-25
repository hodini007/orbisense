from orbit_engine import OrbitEngine
from tle_loader import fetch_tles
from skyfield.api import wgs84, load
from datetime import timedelta

def debug_logic():
    print("Fetching NOAA TLEs...")
    sats = fetch_tles('NOAA')
    
    # Find NOAA 19
    sat = next((s for s in sats if "NOAA 19" in s.name), None)
    if not sat:
        print("NOAA 19 not found")
        return

    print(f"Testing logic for {sat.name}")
    
    # Replicate find_all_passes logic exactly
    lat = 23.6850
    lon = 90.3563
    observer = wgs84.latlon(lat, lon)
    
    ts = load.timescale()
    t0 = ts.now()
    t1 = t0 + timedelta(hours=168)
    min_elevation = 0
    
    print(f"Time range: {t0.utc_strftime('%Y-%m-%d %H:%M:%S')} to {t1.utc_strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        t, events = sat.find_events(observer, t0, t1, altitude_degrees=min_elevation)
        print(f"Events found: {len(events)}")
        
        rise_time = None
        max_alt = 0
        
        for ti, event in zip(t, events):
            print(f"Event: {event} at {ti.utc_strftime('%H:%M:%S')}")
            
            if event == 0: # Rise
                rise_time = ti
                print("  -> Rise set")
            elif event == 1: # Max
                alt, az, dist = (sat - observer).at(ti).altaz()
                max_alt = alt.degrees
                print(f"  -> Max alt: {max_alt}")
            elif event == 2 and rise_time: # Set
                duration = (ti.utc_datetime() - rise_time.utc_datetime()).total_seconds()
                print(f"  -> Pass found! Duration: {duration}")
                break
            elif event == 2:
                print("  -> Set without Rise (ignored)")
                
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    debug_logic()
