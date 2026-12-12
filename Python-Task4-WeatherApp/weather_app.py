import tkinter as tk
from tkinter import messagebox
from io import BytesIO
import requests
from PIL import Image, ImageTk
from datetime import datetime

# ================= CONFIGURATION =================
# Sign up at https://openweathermap.org/ to get your free API key
API_KEY = "42d47a1ca0008e6e9af44eff51e27a8a"  # <-- Replace with your actual key
# =================================================

class CyberWeatherTerminal:
    def __init__(self, root):
        self.root = root
        self.root.title("NEXUS WEATHER TERMINAL")
        self.root.geometry("500x650")
        self.root.resizable(False, False)
        
        # Cyberpunk Theme Colors
        self.bg_main = "#0a0a0c"
        self.bg_alt = "#111116"
        self.fg_neon = "#00ffcc"
        self.fg_alert = "#ff003c"
        self.fg_warn = "#ff9500"
        self.text_color = "#ffffff"
        
        self.root.configure(bg=self.bg_main)
        
        self.unit = "metric" # metric (Celsius) or imperial (Fahrenheit)
        self.unit_sym = "°C"
        
        self._build_ui()

    def _build_ui(self):
        # Header
        tk.Label(self.root, text="[ METEOROLOGICAL TELEMETRY ]", font=("Courier", 16, "bold"), bg=self.bg_main, fg=self.fg_neon).pack(pady=(20, 10))

        # Controls Panel
        ctrl_frame = tk.Frame(self.root, bg=self.bg_alt, bd=1, relief="ridge")
        ctrl_frame.pack(fill="x", padx=20, pady=5, ipadx=5, ipady=10)

        self.city_var = tk.StringVar()
        city_entry = tk.Entry(ctrl_frame, textvariable=self.city_var, font=("Courier", 12, "bold"), bg="#1c1c24", fg=self.text_color, insertbackground=self.fg_neon, justify="center", bd=1)
        city_entry.pack(side="left", padx=10, fill="x", expand=True, ipady=5)
        city_entry.bind("<Return>", lambda e: self.fetch_weather())

        tk.Button(ctrl_frame, text="SCAN", font=("Courier", 10, "bold"), bg=self.bg_main, fg=self.fg_neon, bd=1, command=self.fetch_weather).pack(side="left", padx=5)
        tk.Button(ctrl_frame, text="AUTO-LOCATE", font=("Courier", 10, "bold"), bg=self.bg_main, fg=self.fg_warn, bd=1, command=self.auto_locate).pack(side="left", padx=5)
        
        self.unit_btn = tk.Button(ctrl_frame, text="°C / °F", font=("Courier", 10, "bold"), bg=self.bg_main, fg=self.text_color, bd=1, command=self.toggle_units)
        self.unit_btn.pack(side="left", padx=5)

        # Current Weather Display
        self.curr_frame = tk.Frame(self.root, bg=self.bg_main)
        self.curr_frame.pack(fill="x", padx=20, pady=20)

        self.icon_lbl = tk.Label(self.curr_frame, bg=self.bg_main)
        self.icon_lbl.pack()

        self.temp_lbl = tk.Label(self.curr_frame, text="-- °C", font=("Courier", 36, "bold"), bg=self.bg_main, fg=self.fg_neon)
        self.temp_lbl.pack()

        self.desc_lbl = tk.Label(self.curr_frame, text="AWAITING INPUT...", font=("Courier", 14), bg=self.bg_main, fg=self.text_color)
        self.desc_lbl.pack()
        
        self.details_lbl = tk.Label(self.curr_frame, text="", font=("Courier", 10), bg=self.bg_main, fg="#888888")
        self.details_lbl.pack(pady=5)

        # Forecast Container
        tk.Label(self.root, text="[ 5-DAY / 3-HOUR FORECAST ]", font=("Courier", 12, "bold"), bg=self.bg_main, fg=self.fg_warn).pack(pady=(10, 5))
        
        self.forecast_frame = tk.Frame(self.root, bg=self.bg_alt, bd=1, relief="ridge")
        self.forecast_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def toggle_units(self):
        if self.unit == "metric":
            self.unit, self.unit_sym = "imperial", "°F"
        else:
            self.unit, self.unit_sym = "metric", "°C"

        if self.city_var.get().strip():
            self.fetch_weather()

    def auto_locate(self):
        try:
            res = requests.get("https://ipinfo.io/json", timeout=5).json()
            city = res.get("city")
            if city:
                self.city_var.set(city)
                self.fetch_weather()
            else:
                messagebox.showerror("GEO_ERROR", "Could not resolve city from IP.")
        except Exception:
            messagebox.showerror("NET_ERROR", "Failed to connect to geolocation service.")

    def fetch_weather(self):
        city = self.city_var.get().strip()
        if not city:
            messagebox.showwarning("INPUT_ERROR", "Target city cannot be empty.")
            return

        if not API_KEY or API_KEY == "YOUR_API_KEY_HERE":
            messagebox.showerror("API_ERROR", "OpenWeather API Key missing in script configuration.")
            return

        # Fetch Current Weather
        try:
            curr_url = "https://api.openweathermap.org/data/2.5/weather"
            curr_res = requests.get(
                curr_url,
                params={"q": city, "appid": API_KEY, "units": self.unit},
                timeout=5,
            ).json()

            if str(curr_res.get("cod")) != "200":
                messagebox.showerror("QUERY_ERROR", f"Error: {curr_res.get('message', 'Unknown Error').upper()}")
                return

            temp = curr_res["main"]["temp"]
            desc = curr_res["weather"][0]["description"].upper()
            hum = curr_res["main"]["humidity"]
            wind = curr_res["wind"]["speed"]
            icon_code = curr_res["weather"][0]["icon"]

            self.temp_lbl.config(text=f"{temp} {self.unit_sym}")
            self.desc_lbl.config(text=desc)
            self.details_lbl.config(text=f"HUMIDITY: {hum}% | WIND: {wind} {'m/s' if self.unit=='metric' else 'mph'}")

            # Fetch and render Icon
            try:
                icon_url = f"https://openweathermap.org/img/wn/{icon_code}@2x.png"
                icon_resp = requests.get(icon_url, timeout=5)
                icon_resp.raise_for_status()
                img = Image.open(BytesIO(icon_resp.content)).resize((80, 80))
                photo = ImageTk.PhotoImage(img)
                self.icon_lbl.config(image=photo)
                self.icon_lbl.image = photo
            except Exception as icon_exc:
                print("Icon load error:", icon_exc)
                self.icon_lbl.config(image="")
                self.icon_lbl.image = None

            # Fetch Forecast
            self.fetch_forecast(city)

        except requests.exceptions.RequestException:
            messagebox.showerror("NET_ERROR", "Connection to weather server failed.")

    def fetch_forecast(self, city):
        # Clear old forecast
        for widget in self.forecast_frame.winfo_children():
            widget.destroy()

        try:
            fc_url = "https://api.openweathermap.org/data/2.5/forecast"
            fc_res = requests.get(
                fc_url,
                params={"q": city, "appid": API_KEY, "units": self.unit},
                timeout=5,
            ).json()

            if str(fc_res.get("cod")) == "200":
                forecast_list = fc_res["list"]
                
                # Get one reading per day (e.g., every 8th item since it's 3-hour blocks)
                daily_data = forecast_list[::8][:5]

                for i, data in enumerate(daily_data):
                    dt = datetime.fromtimestamp(data["dt"])
                    day_name = dt.strftime("%a %d")
                    temp = data["main"]["temp"]
                    desc = data["weather"][0]["main"]

                    f_box = tk.Frame(self.forecast_frame, bg=self.bg_main, bd=1, relief="flat")
                    f_box.pack(side="left", expand=True, fill="both", padx=2, pady=10)

                    tk.Label(f_box, text=day_name, font=("Courier", 10, "bold"), bg=self.bg_main, fg=self.fg_neon).pack(pady=5)
                    tk.Label(f_box, text=f"{temp}{self.unit_sym}", font=("Courier", 12, "bold"), bg=self.bg_main, fg=self.text_color).pack()
                    tk.Label(f_box, text=desc, font=("Courier", 8), bg=self.bg_main, fg="#888888").pack(pady=5)

        except Exception as e:
            print("Forecast error:", e)

if __name__ == "__main__":
    root = tk.Tk()
    app = CyberWeatherTerminal(root)
    root.mainloop()