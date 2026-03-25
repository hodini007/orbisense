# OrbiSense - Project Overview

## 1. How the Program Works

The **OrbiSense** application is a generalized Python application designed to track and predict the visibility of *any* Earth-orbiting satellites, including Weather, Amateur Radio, and Space Stations, operating through the following core mechanisms:

*   **Orbital Data Retrieval:** The system automatically fetches the latest **Two-Line Element (TLE)** sets from CelesTrak. These TLEs are the standard format for describing the orbit of Earth-orbiting satellites.
*   **Physics Engine:** It utilizes the `skyfield` library to perform high-precision **SGP4 (Simplified General Perturbations-4)** propagation. This mathematical model simulates the satellite's movement in orbit around the Earth, accounting for gravitational perturbations and atmospheric drag.
*   **Observer-Centric Calculation:** The user inputs their specific ground coordinates (Latitude/Longitude). The program then calculates the geometric relationship between the observer and the satellite to determine:
    *   **Azimuth & Elevation:** Where to look in the sky.
    *   **Visibility Windows:** The precise start (Rise) and end (Set) times when the satellite is above the horizon.
*   **Dual-Mode Visualization:**
    *   **Ground Track Map:** A 2D map showing the satellite's path across the Earth's surface relative to the observer.
    *   **Pass Predictions:** A detailed list of upcoming visible passes for the next 7 days.

## 2. How It Can Be Helpful

This tool provides critical utility for weather monitoring, amateur radio, and disaster preparedness:

*   **Cyclone Monitoring Support:** By tracking satellites capable of weather imaging (like NOAA and Meteor series), users can know exactly when fresh overhead imagery of a developing cyclone is available.
*   **Direct Data Reception:** for enthusiasts using **APT (Automatic Picture Transmission)** or **HRPT** antennas to receive live weather images, knowing the exact peak elevation and duration of a pass is crucial for antenna pointing.
*   **Optimization:** The "Scanner" feature allows users to scan *all* active weather satellites to find the best possible viewing window, ensuring they don't miss a critical data acquisition opportunity.

## 3. Difference from Traditional Methods

| Feature | Traditional Method (Websites/Static Tables) | OrbiSense (This Program) |
| :--- | :--- | :--- |
| **Interactivity** | Often provides static lists of times. | **Interactive & Real-time:** You can click to see different satellites, view live positions on a map, and scan dynamically. |
| **Efficiency** | Requires manually checking each satellite one by one to see which is visible. | **Automated Scanning:** The "Scan All" feature instantly checks almost every weather satellite and ranks them by viewing quality (Max Elevation & Duration). |
| **Context** | Usually just gives "Rise/Set" times. | **Visual Context:** Shows the ground track, helping you understand *why* the pass looks the way it does (e.g., "Is it passing to my East or West?"). |
| **Privacy & Offline** | Requires constant internet and server requests for every calculation. | **Local Processing:** Once TLE data is cached, all calculations happen locally on your machine, ensuring privacy and speed. |

### VS Windy.com

While **Windy.com** is an excellent tool for visualizing *processed* weather data, **OrbiSense** serves a different, complementary purpose:

*   **Data Source vs. Data Acquisition:** Windy displays weather model data (ECMWF, GFS) and satellite imagery that has *already* been captured, processed, and uploaded to servers. **OrbiSense** tells you *when* the satellite is actually flying over your head.
*   **Direct Reception:** Windy cannot help you receive satellite signals. **OrbiSense** is essential for radio hobbyists (using RTL-SDR) who want to intercept the raw signal.
*   **Real-Time Geometry:** Windy shows the weather map. This tool shows the *satellite's* physical position and geometry relative to you.
