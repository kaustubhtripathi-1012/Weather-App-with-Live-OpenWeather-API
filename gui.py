"""Optional Tkinter desktop GUI for the OpenWeather Live Weather App."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from weather_client import WeatherAPIError, WeatherClient


class WeatherAppGUI:
    """Simple Tkinter interface displaying current weather and a 5-day forecast."""

    def __init__(self, root: tk.Tk, client: WeatherClient | None = None) -> None:
        self.root = root
        self.client = client or WeatherClient()
        self.root.title("Weather App - Live OpenWeather API")
        self.root.geometry("560x440")
        self.root.resizable(False, False)

        self._build_widgets()

    def _build_widgets(self) -> None:
        container = ttk.Frame(self.root, padding=16)
        container.pack(fill=tk.BOTH, expand=True)

        search_frame = ttk.Frame(container)
        search_frame.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(search_frame, text="City:").pack(side=tk.LEFT, padx=(0, 8))
        self.city_var = tk.StringVar()
        self.city_entry = ttk.Entry(search_frame, textvariable=self.city_var, width=32)
        self.city_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        self.city_entry.bind("<Return>", lambda _event: self.fetch_weather())
        self.city_entry.focus_set()

        ttk.Button(search_frame, text="Get Weather", command=self.fetch_weather).pack(side=tk.LEFT)

        self.status_var = tk.StringVar(value="Enter a city name to view live weather and forecast.")
        ttk.Label(container, textvariable=self.status_var, foreground="#444444").pack(
            anchor=tk.W, pady=(0, 10)
        )

        current_box = ttk.LabelFrame(container, text="Current Weather", padding=12)
        current_box.pack(fill=tk.X, pady=(0, 12))

        self.location_var = tk.StringVar(value="Location: --")
        self.temp_var = tk.StringVar(value="Temperature: --")
        self.humidity_var = tk.StringVar(value="Humidity: --")
        self.desc_var = tk.StringVar(value="Condition: --")
        self.wind_var = tk.StringVar(value="Wind Speed: --")

        for var in (self.location_var, self.temp_var, self.humidity_var, self.desc_var, self.wind_var):
            ttk.Label(current_box, textvariable=var).pack(anchor=tk.W, pady=2)

        forecast_box = ttk.LabelFrame(container, text="5-Day Forecast", padding=8)
        forecast_box.pack(fill=tk.BOTH, expand=True)

        columns = ("date", "temp", "humidity", "description")
        self.tree = ttk.Treeview(forecast_box, columns=columns, show="headings", height=6)
        self.tree.heading("date", text="Date")
        self.tree.heading("temp", text="Temp (°C)")
        self.tree.heading("humidity", text="Humidity (%)")
        self.tree.heading("description", text="Description")

        self.tree.column("date", width=105, anchor=tk.CENTER)
        self.tree.column("temp", width=90, anchor=tk.CENTER)
        self.tree.column("humidity", width=95, anchor=tk.CENTER)
        self.tree.column("description", width=210, anchor=tk.W)
        self.tree.pack(fill=tk.BOTH, expand=True)

    def fetch_weather(self) -> None:
        city = self.city_var.get().strip()
        if not city:
            self.status_var.set("Please enter a city name.")
            return

        try:
            current = self.client.get_current_weather(city)
            forecast = self.client.get_forecast(city)
        except WeatherAPIError as exc:
            self.status_var.set(f"Error: {exc}")
            return

        location = f"{current.city}, {current.country}" if current.country else current.city
        self.location_var.set(f"Location: {location}")
        temp_text = f"{current.temperature:.1f} °C" if current.temperature is not None else "N/A"
        feels_text = f"{current.feels_like:.1f} °C" if current.feels_like is not None else "N/A"
        self.temp_var.set(f"Temperature: {temp_text} (Feels like {feels_text})")
        self.humidity_var.set(
            f"Humidity: {current.humidity}%" if current.humidity is not None else "Humidity: N/A"
        )
        self.desc_var.set(f"Condition: {current.description}")
        self.wind_var.set(
            f"Wind Speed: {current.wind_speed:.1f} m/s"
            if current.wind_speed is not None
            else "Wind Speed: N/A"
        )

        for row in self.tree.get_children():
            self.tree.delete(row)

        for day in forecast:
            day_temp = f"{day.temperature:.1f}" if day.temperature is not None else "N/A"
            day_hum = f"{day.humidity}" if day.humidity is not None else "N/A"
            self.tree.insert("", tk.END, values=(day.date, day_temp, day_hum, day.description))

        self.status_var.set(f"Updated weather for {location}.")


def launch_gui() -> None:
    """Start the Tkinter event loop."""
    root = tk.Tk()
    WeatherAppGUI(root)
    root.mainloop()


if __name__ == "__main__":
    launch_gui()
