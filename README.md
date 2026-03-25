# OrbiSense - Technical Documentation

This document provides a detailed breakdown of the **OrbiSense** application from a programming perspective. It explains the architecture, the technology stack, and how each component functions "under the hood."

## 1. Technology Stack

The project relies on a few core Python libraries, each serving a distinct purpose:

| Library | Purpose |
| :--- | :--- |
| **CustomTkinter** (`customtkinter`) | Provides the modern, dark-mode GUI. It wraps the standard `tkinter` library to offer rounded corners, specific color themes, and high-DPI scaling. |
| **Skyfield** (`skyfield`) | The physics engine. It handles all orbital mechanics calculations (SGP4 propagation), coordinate transformations (TEME to WGS84), and time handling. |
| **Matplotlib** (`matplotlib`) | Used for the 2D Ground Track map. We embed a Matplotlib figure into the Tkinter window to render the dynamic map. |
| **Requests** (`requests`) | Handles HTTP requests to fetch fresh TLE (Two-Line Element) data from CelesTrak. |
| **Numpy** (`numpy`) | Used by Skyfield and Matplotlib for efficient vector math operations (processing arrays of time/position data). |

---

## 2. Architecture Overview

The application follows a modular design, separating the **UI (View)** from the **Physics/Logic (Model)**.

```mermaid
graph TD
    A["Main.py (UI Layer)"] -->|"User Input: Lat/Lon, Sat Selection"| B["OrbitEngine.py (Physics Layer)"]
    A -->|"Request Update"| C["TLE Loader (Data Layer)"]
    B -->|"SGP4 Propagation"| D["Skyfield Library"]
    C -->|"Fetch/Cache TLEs"| E["CelesTrak API"]
    B -->|"Return: Pass Times, Az/El, Ground Track"| A
```

### Key Modules:
1.  **`tle_loader.py`**: Handles data acquisition and caching.
2.  **`orbit_engine.py`**: The "brain" that performs math and physics calculations.
3.  **`main.py`**: The "face" that handles user interaction and visualization.

---

## 3. Detailed Code Breakdown

### Part 1: Data Loading (`tle_loader.py`)

**Goal:** Fetch satellite orbital data (TLEs) without spamming the server.

*   **Caching Mechanism:**
    *   The script checks a local folder `tle_cache`.
    *   It implements a "Time-to-Live" (TTL) check: `if file_age > 86400: os.remove(filepath)`. This ensures we only download new data once every 24 hours.
*   **Skyfield Integration:**
    *   We use `load.tle_file(url, ...)` from Skyfield. This function parses the funny-looking 3-line text format of TLEs into usable Python objects (`EarthSatellite`).
*   **Categories:**
    *   The `TLE_SOURCES` dictionary maps user-friendly names (e.g., "Weather", "NOAA") to specific CelesTrak URLs.

### Part 2: Physics Engine (`orbit_engine.py`)

**Goal:** accurately predict where a satellite is effectively.

*   **SGP4 Propagation (`satellite.at(t)`):**
    *   This is the core math. It takes the TLE (Keplerian elements + drag) and a specific time `t`, and calculates the satellite's position in 3D space (ECI coordinates).
*   **Coordinate Frames:**
    *   Satellites live in "Geocentric" space (Earth-centered).
    *   We verify visibility using `wgs84.latlon(lat, lon)` to create a `Topos` (Observer) object on the Earth's surface.
    *   `satellite - observer`: This vector math calculates the relative position (Azimuth, Elevation, Distance) from *you* to the *satellite*.
*   **Event Finding (`find_events`):**
    *   Instead of checking every second "Is it visible?", Skyfield uses a root-finding algorithm to mathematically solve for the exact moments the elevation crosses 0 degrees.
    *   it returns 3 types of events: `0` (Rise), `1` (Culminate/Peak), `2` (Set).

### Part 3: User Interface (`main.py`)

**Goal:** Display data and maps responsively.

*   **Async Threading:**
    *   **Problem:** Calculating orbit paths for the next 7 days for 50 satellites takes time (e.g., 2-3 seconds). If we do this on the main thread, the button freezes and the window says "Not Responding."
    *   **Solution:** We use `threading.Thread(target=...)`. using `self.after(0, callback)` to safely push the results back to the UI thread once the calculation is done. Tkinter is *not* thread-safe, so this "dispatch" pattern is crucial.

*   **The Scanner Logic (`scan_all_satellites`):**
    *   This iterates through *every* loaded satellite.
    *   It runs `find_events` for the next 7 days.
    *   It calculates a "Score" (`Max Elevation * Duration`).
    *   Finally, it sorts the list so the best viewing opportunities define the top of the list.

*   **Visualization (`init_map_plot`):**
    *   We create a Matplotlib figure.
    *   `FigureCanvasTkAgg` connects this figure to a Tkinter widget.
    *   To draw the "Ground Track" (the curved line on the map), we calculate the satellite's Lat/Lon for the *past* 90 minutes and *future* 90 minutes (`get_ground_track`), creating a trail that shows where it's been and where it's going.

## 4. Key Algorithms

### "Visibility" Check
How do we know if you can see it?
1.  **Geometric Limit:** The Earth is round. If the satellite is below the horizon (Elevation < 0°), the Earth blocks the view.
2.  **Constraint:** In `orbit_engine.py`, we set `altitude_degrees=min_elevation`.
    *   `0°` = Theoretically visible on a flat ocean.
    *   `10°` = Realistic visibility (clearing trees/buildings).

### The "Next Pass" Loop
When you click "Check Passes":
1.  Get `t0` (Now) and `t1` (Now + 7 Days).
2.  Run `find_events(t0, t1)`.
3.  Loop through events:
    *   If "Rise": Save start time.
    *   If "Set": Save end time -> **Close the loop** -> Add to "Valid Passes" list.
4.  Return the formatted list to the UI.
