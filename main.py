import customtkinter as ctk
import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import numpy as np
import threading
import os

# Internal imports
from tle_loader import fetch_tles, TLE_SOURCES
from orbit_engine import OrbitEngine
from PIL import Image
import sys
import os

# Fix for Skyfield running in PyInstaller --noconsole where sys.stdout is None
if sys.stdout is None:
    class DummyStream:
        def write(self, data): pass
        def flush(self): pass
    sys.stdout = DummyStream()
    sys.stderr = DummyStream()

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

# Constants
scale = 1.0
TEXTURE_PATH = resource_path('earth_texture.jpg')
LOGO_PATH = resource_path('logo.png')
ICON_PATH = resource_path('logo.ico')

# Setup Theme
ctk.set_appearance_mode("Dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("dark-blue")  # Themes: "blue" (standard), "green", "dark-blue"

class OrbiSenseApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("OrbiSense - Generalized Satellite Tracker")
        self.geometry("1400x900")
        
        # Window Icon
        try:
            self.iconbitmap(ICON_PATH)
        except Exception as e:
            print(f"Could not load icon: {e}")

        # Logic
        self.engine = OrbitEngine()
        self.satellites = []
        self.selected_satellite = None

        # Grid Config
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # UI Components
        self.create_sidebar()
        self.create_main_view()
        
        # Initial Data Load
        self.load_satellites_thread()

    def create_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(5, weight=1)

        # Header
        try:
            logo_img = ctk.CTkImage(light_image=Image.open(LOGO_PATH), dark_image=Image.open(LOGO_PATH), size=(40, 40))
            self.logo_label = ctk.CTkLabel(self.sidebar_frame, text=" OrbiSense\n Tracker 1.0", 
                                          image=logo_img, compound="left",
                                          font=ctk.CTkFont(size=20, weight="bold"))
        except:
            self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="OrbiSense\nTracker 1.0", 
                                          font=ctk.CTkFont(size=20, weight="bold"))
        
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Inputs
        self.input_label = ctk.CTkLabel(self.sidebar_frame, text="Observer Location", anchor="w")
        self.input_label.grid(row=1, column=0, padx=20, pady=(10, 0))
        
        # Lat/Lon Entry
        self.coords_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        self.coords_frame.grid(row=2, column=0, padx=20, pady=(5, 10))
        
        self.lat_entry = ctk.CTkEntry(self.coords_frame, placeholder_text="Lat (23.68)", width=90)
        self.lat_entry.grid(row=0, column=0, padx=(0, 5))
        self.lat_entry.insert(0, "23.6850") # Default BGD
        
        self.lon_entry = ctk.CTkEntry(self.coords_frame, placeholder_text="Lon (90.35)", width=90)
        self.lon_entry.grid(row=0, column=1, padx=(5, 0))
        self.lon_entry.insert(0, "90.3563") # Default BGD

        # Elevation Entry
        self.elev_label = ctk.CTkLabel(self.sidebar_frame, text="Min Elevation (°)", anchor="w")
        self.elev_label.grid(row=3, column=0, padx=20, pady=(10, 0))
        
        self.elev_entry = ctk.CTkEntry(self.sidebar_frame, placeholder_text="Deg (10)", width=200)
        self.elev_entry.grid(row=4, column=0, padx=20, pady=(5, 10))
        self.elev_entry.insert(0, "10.0")

        # Category Selector
        self.category_var = ctk.StringVar(value="Weather")
        self.category_opt = ctk.CTkOptionMenu(self.sidebar_frame, values=list(TLE_SOURCES.keys()),
                                             command=self.change_category, variable=self.category_var)
        self.category_opt.grid(row=6, column=0, padx=20, pady=10)

        # Satellite List
        self.list_label = ctk.CTkLabel(self.sidebar_frame, text="Satellites", font=ctk.CTkFont(size=14, weight="bold"))
        self.list_label.grid(row=7, column=0, padx=20, pady=(10, 0), sticky="w")

        self.list_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        self.list_frame.grid(row=8, column=0, padx=20, pady=5, sticky="nsew")
        
        # Scrollbar
        self.scrollbar = ctk.CTkScrollbar(self.list_frame)
        self.scrollbar.pack(side="right", fill="y")
        
        # Native Listbox
        self.sat_listbox = tk.Listbox(self.list_frame, height=20, width=30, 
                                     bg="#2b2b2b", fg="white", 
                                     selectbackground="#00d2ff", selectforeground="black",
                                     borderwidth=0, highlightthickness=0, font=("Consolas", 10))
        self.sat_listbox.pack(side="left", fill="both", expand=True)
        
        self.sat_listbox.config(yscrollcommand=self.scrollbar.set)
        self.scrollbar.configure(command=self.sat_listbox.yview)
        
        self.sat_listbox.bind('<<ListboxSelect>>', self.on_list_select)
        


        # Action Buttons
        self.calc_btn = ctk.CTkButton(self.sidebar_frame, text="Check Passes", command=self.calculate_passes)
        self.calc_btn.grid(row=10, column=0, padx=20, pady=(10, 5))

        self.scan_btn = ctk.CTkButton(self.sidebar_frame, text="Scan All & Sort", 
                                     fg_color="#e67e22", hover_color="#d35400",
                                     command=self.scan_all_satellites)
        self.scan_btn.grid(row=11, column=0, padx=20, pady=(5, 20))

    def create_main_view(self):
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        
        # Tab View
        self.tabview = ctk.CTkTabview(self.main_frame, width=1100, height=850)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=20)
        

        self.tab_passes = self.tabview.add("Pass Predictions")
        self.tab_map = self.tabview.add("Ground Track")
        self.tab_scan = self.tabview.add("Scanner Results")
        
        # 3D Plot Area

        
        # Pass Prediction Area (Table)
        self.pass_text = ctk.CTkTextbox(self.tab_passes, font=("Consolas", 14))
        self.pass_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Scanner Area
        self.scan_text = ctk.CTkTextbox(self.tab_scan, font=("Consolas", 14))
        self.scan_text.pack(fill="both", expand=True, padx=10, pady=10)

        # Map Area
        self.init_map_plot()





    def init_map_plot(self):
        self.fig_map = plt.Figure(figsize=(5, 5), dpi=100, facecolor='#2b2b2b')
        self.ax_map = self.fig_map.add_subplot(111)
        self.ax_map.set_facecolor('#2b2b2b')
        self.ax_map.tick_params(colors='white')
        
        # Load background image for 2D map
        try:
            img = np.array(Image.open(TEXTURE_PATH))
            self.ax_map.imshow(img, extent=[-180, 180, -90, 90])
        except:
             img = np.zeros((180, 360))
             self.ax_map.imshow(img, extent=[-180, 180, -90, 90], cmap='Greys_r')
             
        self.ax_map.grid(color='white', linestyle='--', linewidth=0.5, alpha=0.3)
        
        # Create Annotation for clicks (initially hidden)
        self.coord_annotation = self.ax_map.annotate(
            "", xy=(0, 0), xytext=(10, 10), textcoords="offset points",
            bbox=dict(boxstyle="round", fc="#2b2b2b", ec="white", alpha=0.9),
            color="white", fontsize=8, arrowprops=dict(arrowstyle="->", color="white")
        )
        self.coord_annotation.set_visible(False)
        
        self.canvas_map = FigureCanvasTkAgg(self.fig_map, master=self.tab_map)
        self.canvas_map.draw()
        self.canvas_map.get_tk_widget().pack(fill="both", expand=True)

        # Connect Click Event
        self.canvas_map.mpl_connect("button_press_event", self.on_map_click)

    def on_map_click(self, event):
        if event.inaxes == self.ax_map:
            # Update annotation
            self.coord_annotation.xy = (event.xdata, event.ydata)
            text = f"Lat: {event.ydata:.2f}\nLon: {event.xdata:.2f}"
            self.coord_annotation.set_text(text)
            self.coord_annotation.set_visible(True)
            self.canvas_map.draw()


    # ... (Rest of logic) ...

    def load_satellites_thread(self):
        t = threading.Thread(target=self.load_satellites)
        t.start()

    def load_satellites(self):
        try:
            self.after(0, lambda: self.list_label.configure(text="Loading..."))
            cat = self.category_var.get()
            self.satellites = fetch_tles(cat)
            
            # Clear list on main thread
            self.after(0, self.update_sat_list_ui)
        except Exception as e:
            err_msg = str(e)
            self.after(0, lambda: self.list_label.configure(text="Error!"))
            self.after(0, lambda: self.sat_listbox.insert(tk.END, f"Err: {err_msg[:40]}"))
            print(f"Error loading sats: {e}")

    def update_sat_list_ui(self):
        self.list_label.configure(text=f"Satellites ({len(self.satellites)})")
        
        # Clear Listbox
        self.sat_listbox.delete(0, tk.END)
        
        if not self.satellites:
            self.sat_listbox.insert(tk.END, "No Satellites Found")
            return
            
        # Bulk Insert (Much faster than loop with widgets)
        for sat in self.satellites:
            self.sat_listbox.insert(tk.END, sat.name)

    def on_list_select(self, event):
        selection = event.widget.curselection()
        if selection:
            index = selection[0]
            if index < len(self.satellites):
                sat = self.satellites[index]
                self.select_satellite(sat)

    def change_category(self, choice):
        self.load_satellites_thread()

    def select_satellite(self, sat):
        self.selected_satellite = sat
        print(f"Selected: {sat.name}")
        
        # Update Scan/Pass Info in Sidebar (New Feature)
        self.update_sidebar_info(sat)
        
        # Update 3D Orbit immediately (Async)
        self.update_plots_async()

    def update_sidebar_info(self, sat):
        # Remove old dynamic labels if any (using a tag or frame)
        # For simplicity, we'll maintain a label reference
        if hasattr(self, 'next_pass_label'):
             self.next_pass_label.destroy()
             
        # Quick check for next pass
        try:
            lat = float(self.lat_entry.get())
            lon = float(self.lon_entry.get())
            
            try:
                min_el = float(self.elev_entry.get())
            except ValueError:
                min_el = 10.0

            # Placeholder while loading
            self.next_pass_label = ctk.CTkLabel(self.sidebar_frame, text="Checking pass...", 
                                               font=ctk.CTkFont(size=14, weight="bold"),
                                               text_color="gray")
            self.next_pass_label.grid(row=12, column=0, pady=10)

            def run_check():
                # Find next pass (24h window to avoid N/A)
                passes = self.engine.calculate_passes(sat, lat, lon, days=1.0, min_elevation=min_el)
                self.after(0, lambda: self.show_sidebar_pass(passes))
                
            threading.Thread(target=run_check).start()
            
        except Exception as e:
            print(f"Sidebar update error: {e}")

    def show_sidebar_pass(self, passes):
        if hasattr(self, 'next_pass_label'):
             self.next_pass_label.destroy()

        text = f"Next Pass: N/A"
        color = "#e74c3c" # Red by default

        if isinstance(passes, list) and passes:
            text = f"Next Pass: {passes[0].get('rise', 'N/A').split()[1]} UTC" # Just time
            color = "#2ecc71" # Green
        elif passes == "VISIBLE":
             text = "Always Visible"
             color = "#2ecc71"
        elif passes == "BELOW_HORIZON":
             text = "Not Visible"
             color = "gray"
            
        self.next_pass_label = ctk.CTkLabel(self.sidebar_frame, text=text, 
                                           font=ctk.CTkFont(size=14, weight="bold"),
                                           text_color=color)
        self.next_pass_label.grid(row=12, column=0, pady=10)

    def scan_all_satellites(self):
        """Finds next pass for ALL loaded satellites and sorts them."""
        if not self.satellites:
            return

        try:
            lat = float(self.lat_entry.get())
            lon = float(self.lon_entry.get())
            min_el = float(self.elev_entry.get())
        except ValueError:
            return
            
        self.tabview.set("Scanner Results")
        self.scan_text.delete("0.0", "end")
        self.scan_text.insert("end", "Scanning all satellites for optimal passes (Next 7 days)...\nPlease wait...\n")
        
        def run_scan():
            # Search 7 days (168 hours) with specified min elevation
            results = self.engine.find_all_passes(self.satellites, lat, lon, hours=168, min_elevation=min_el)
            self.after(0, lambda: self.show_scan_results(results))
            
        threading.Thread(target=run_scan).start()

    def show_scan_results(self, results):
        self.scan_text.delete("0.0", "end")
        header = f"{'Satellite':<20} | {'Max Alt':<10} | {'Duration (s)':<12} | {'Rise Time (UTC)':<20}\n"
        self.scan_text.insert("end", header)
        self.scan_text.insert("end", "-"*70 + "\n")
        
        for res in results[:20]: # Show top 20
            line = f"{res['name']:<20} | {res['max_alt']:<10.1f} | {res['duration']:<12.0f} | {res['rise_time']:<20}\n"
            self.scan_text.insert("end", line)
            
        if not results:
            self.scan_text.insert("end", "No upcoming passes found in next 7 days for current list.\n")

    def calculate_passes(self):
        if not self.selected_satellite:
            return
            
        try:
            lat = float(self.lat_entry.get())
            lon = float(self.lon_entry.get())
            min_el = float(self.elev_entry.get())
        except ValueError:
            return

        self.pass_text.delete("0.0", "end")
        self.pass_text.insert("end", f"Calculating passes for {self.selected_satellite.name}...\n")
        self.tabview.set("Pass Predictions")

        def run_calc():
            passes = self.engine.calculate_passes(self.selected_satellite, lat, lon, days=7, min_elevation=min_el)
            self.after(0, lambda: self.show_passes(passes))

        threading.Thread(target=run_calc).start()

    def show_passes(self, passes):
        self.pass_text.delete("0.0", "end")
        self.pass_text.insert("end", f"Upcoming Passes for {self.selected_satellite.name}:\n")
        self.pass_text.insert("end", "-"*50 + "\n")
        
        if passes == "VISIBLE":
            self.pass_text.insert("end", "This satellite is Geostationary (or similar) and is currently continuously visible from your location.\n")
            return
        elif passes == "BELOW_HORIZON":
            self.pass_text.insert("end", "This satellite is currently below the horizon and no rise event was found in the next 7 days.\nIt may be on the other side of the Earth (Geostationary).\n")
            return
        elif not passes:
             self.pass_text.insert("end", "No passes found in the next 7 days.\n")
             return
        
        for p in passes:
            rise = p.get('rise', 'N/A')
            culm = p.get('culminate', 'N/A')
            sett = p.get('set', 'N/A')
            self.pass_text.insert("end", f"Rise: {rise}\nPeak: {culm}\nSet : {sett}\n")
            self.pass_text.insert("end", "-"*30 + "\n")

    def update_plots_async(self):
        if not self.selected_satellite:
            return
            
        def run_plot_calcs():
            # 3D update

            curr_lat, curr_lon, curr_alt = self.engine.get_current_position(self.selected_satellite)
            
            # 2D Map Update
            lats, lons, alts = self.engine.get_ground_track(self.selected_satellite)
            
            self.after(0, lambda: self.draw_plots(curr_lat, curr_lon, curr_alt, lats, lons))
            
        threading.Thread(target=run_plot_calcs).start()

    def draw_plots(self, curr_lat, curr_lon, curr_alt, lats, lons):

        
        self.ax_map.clear()
        self.ax_map.set_facecolor('#2b2b2b')
        self.ax_map.tick_params(colors='white')
        self.ax_map.set_xlim(-180, 180)
        self.ax_map.set_ylim(-90, 90)
        
        # Re-add background
        try:
             img = np.array(Image.open(TEXTURE_PATH))
             self.ax_map.imshow(img, extent=[-180, 180, -90, 90])
        except:
             img = np.zeros((180, 360))
             self.ax_map.imshow(img, extent=[-180, 180, -90, 90], cmap='Greys_r')

        self.ax_map.grid(color='white', linestyle='--', linewidth=0.5, alpha=0.3)
        
        # Plot Ground Track as Line + Dots for Clarity
        self.ax_map.plot(lons, lats, '-', color='#00d2ff', linewidth=2, alpha=0.8)
        self.ax_map.plot(lons[0], lats[0], 'o', color='#3498db', markersize=4, alpha=0.5)
        self.ax_map.plot(lons[-1], lats[-1], 'o', color='#3498db', markersize=4, alpha=0.5)
        
        # Current Position
        self.ax_map.plot(curr_lon, curr_lat, 'ro', markersize=10, markeredgecolor='white', label="Current")
        
        # Add observer
        try:
            obs_lat = float(self.lat_entry.get())
            obs_lon = float(self.lon_entry.get())
            self.ax_map.plot(obs_lon, obs_lat, 'g^', markersize=10, markeredgecolor='white', label="Observer")
            self.ax_map.legend(facecolor='#2b2b2b', labelcolor='white')
        except:
            pass

        # Re-create annotation (as clear() removed it)
        self.coord_annotation = self.ax_map.annotate(
            "", xy=(0, 0), xytext=(10, 10), textcoords="offset points",
            bbox=dict(boxstyle="round", fc="#2b2b2b", ec="white", alpha=0.9),
            color="white", fontsize=8, arrowprops=dict(arrowstyle="->", color="white")
        )
        self.coord_annotation.set_visible(False)


        self.canvas_map.draw()
        self.canvas_map.draw()


if __name__ == "__main__":
    app = OrbiSenseApp()
    app.mainloop()
