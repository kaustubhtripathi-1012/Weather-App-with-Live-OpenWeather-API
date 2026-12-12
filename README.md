# Weather-App-with-Live-OpenWeather-API

Python app that fetches real-time city temperature, humidity, wind speed, weather description, and a 5-day forecast from OpenWeatherMap, with a CLI and Tkinter GUI.

## Setup

1. Get a free API key at [openweathermap.org](https://openweathermap.org/).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and set your key:
   ```env
   OPENWEATHER_KEY=your_openweather_api_key
   ```
   *(`.env` is listed in `.gitignore` so your key is never pushed to GitHub.)*

## Usage

- **Interactive CLI:** `python app.py`
- **Single City:** `python app.py --city London`
- **Tkinter GUI:** `python app.py --gui`
