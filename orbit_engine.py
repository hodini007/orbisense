from skyfield.api import Topos, load, wgs84
from datetime import timedelta
import numpy as np

ts = load.timescale()

class OrbitEngine:
    """
    Core propagation engine using Skyfield.
    
    Standard: SGP4/SDP4 (Simplified General Perturbations)
    - Automatically switches between SGP4 (Near-Earth, <225 mins) and SDP4 (Deep Space, >=225 mins).
    - Uses TLEs (Two-Line Elements) as input mean elements.
    - Accounts for J2/J3/J4 harmonics, Atmospheric Drag, and Solar/Lunar gravity (SDP4).
    """
    def __init__(self):
        self.ts = ts

    def calculate_passes(self, satellite, lat, lon, days=3, min_elevation=10):
        """
        Calculates upcoming passes for a satellite over a location.
        """
        try:
            observer = wgs84.latlon(lat, lon)
            t0 = self.ts.now()
            t1 = t0 + timedelta(days=days)
            
            t, events = satellite.find_events(observer, t0, t1, altitude_degrees=min_elevation)
            
            pass_list = []
            # Events: 0=Rise, 1=Culminate, 2=Set
            
            current_pass = {}
            for ti, event in zip(t, events):
                name = ('rise', 'culminate', 'set')[event]
                time_str = ti.utc_strftime('%Y-%m-%d %H:%M:%S UTC')
                
                if event == 0: # Rise
                    current_pass = {'rise': time_str, 'rise_obj': ti}
                elif event == 1: # Culminate
                    current_pass['culminate'] = time_str
                elif event == 2: # Set
                    current_pass['set'] = time_str
                    if 'rise' in current_pass:
                        pass_list.append(current_pass)
                    current_pass = {}

            if not pass_list:
                # Check if it's always visible or always hidden
                alt, _, _ = (satellite - observer).at(t0).altaz()
                if alt.degrees > min_elevation:
                    return "VISIBLE" 
                else:
                    return "BELOW_HORIZON"
                    
            return pass_list
            
        except Exception as e:
            print(f"Pass calculation error for {satellite.name}: {e}")
            return []

    def find_all_passes(self, satellites, lat, lon, hours=24, min_elevation=10):
        """
        Scans a list of satellites and returns the next pass for each, if it exists within the window.
        Returns a list of dicts with pass info and 'score' for sorting.
        """
        observer = wgs84.latlon(lat, lon)
        t0 = self.ts.now()
        t1 = t0 + timedelta(hours=hours)
        
        valid_passes = []
        
        for sat in satellites:
            try:
                # Check if satellite is decayed (simple check if mean motion is huge or other params?)
                # Skyfield usually handles it, but let's be safe.
                
                t, events = sat.find_events(observer, t0, t1, altitude_degrees=min_elevation)
                # print(f"DEBUG: {sat.name} - Events: {len(events)}")
                
                # Check if we have a full pass (Rise -> Set)
                pass_found = False
                rise_time = None
                max_alt = 0
                
                # Simple logic: iterate events
                for ti, event in zip(t, events):
                    # print(f"  Event: {event} at {ti.utc_strftime('%H:%M:%S')}")
                    if event == 0: # Rise
                        rise_time = ti
                    elif event == 1: # Max
                        # Approximate max alt logic if needed, or just trust event
                        # To get actual degrees, we compute at 'ti'
                        try:
                            alt, az, dist = (sat - observer).at(ti).altaz()
                            max_alt = alt.degrees
                        except Exception as e:
                            # Fallback if precise calculation fails
                            # print(f"Calc error: {e}")
                            max_alt = 0.0
                    elif event == 2 and rise_time is not None: # Set
                        duration = (ti.utc_datetime() - rise_time.utc_datetime()).total_seconds()
                        
                        valid_passes.append({
                            'satellite': sat,
                            'name': sat.name,
                            'rise_time': rise_time.utc_strftime('%H:%M:%S'),
                            'max_alt': max_alt,
                            'duration': duration,
                            'score': max_alt * duration # Basic scoring metric
                        })
                        pass_found = True
                        break # Just get the first/next pass
                
            except Exception as e:
                # import traceback
                # print(f"Error processing {sat.name}: {e}")
                # traceback.print_exc()
                continue
                
        # Sort by Max Altitude (Closest) descending
        valid_passes.sort(key=lambda x: x['max_alt'], reverse=True)
        return valid_passes

    def get_ground_track(self, satellite, duration_minutes=180):
        """
        Returns Lat/Lon/Alt arrays for visualization (Past 90 mins -> Future 90 mins).
        """
        try:
            t0 = self.ts.now()
            t0_dt = t0.utc_datetime()
            
            # Create a time range: -90 mins to +90 mins
            start_time = t0_dt - timedelta(minutes=duration_minutes/2)
            
            # Sample every minute
            times = [start_time + timedelta(minutes=i) for i in range(duration_minutes)]
            t_vector = self.ts.from_datetimes(times)
            
            geocentric = satellite.at(t_vector)
            subpoint = wgs84.subpoint(geocentric)
            
            lats = subpoint.latitude.degrees
            lons = subpoint.longitude.degrees
            alts = subpoint.elevation.km
            
            return lats, lons, alts
        except Exception:
            return [], [], []

    def get_current_position(self, satellite):
        try:
            t = self.ts.now()
            geocentric = satellite.at(t)
            subpoint = wgs84.subpoint(geocentric)
            return subpoint.latitude.degrees, subpoint.longitude.degrees, subpoint.elevation.km
        except Exception:
             return 0, 0, 0

