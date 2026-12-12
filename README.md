# Weather-App-with-Live-OpenWeather-API

A Python weather application that fetches real-time city temperature, humidity, wind speed, weather description, and a 5-day forecast from the [OpenWeatherMap API](https://openweathermap.org/api), with both a clean CLI and an optional Tkinter desktop GUI.

## Features

- **Real-time Current Weather**: Temperature (°C), feels-like temperature, humidity (%), weather condition, and wind speed (m/s).
- **5-Day Forecast**: Aggregates one representative forecast per day (preferring the midday `12:00:00` reading) in a formatted table.
- **Defensive JSON Parsing**: Uses `.get()` lookups so missing fields in API responses never crash the app.
- **Error Handling**: Gracefully handles unknown cities (`404`), invalid/inactive API keys (`401`), unexpected HTTP errors, and network failures (`requests.exceptions.RequestException`).
- **Response Caching**: In-memory 5-minute TTL cache to avoid exceeding free-tier API request limits.
- **Two Interfaces**: Interactive CLI loop (`app.py`) and optional Tkinter desktop GUI (`gui.py` or `python app.py --gui`).

## Project Structure

- `weather_client.py` — OpenWeatherMap REST client, JSON parsers, error handling, and TTL cache.
- `app.py` — Interactive CLI loop, single-city `--city` mode, and `--gui` launcher.
- `gui.py` — Tkinter desktop GUI.
- `test_weather_app.py` — Unit tests using `unittest` and mocked API responses.
- `.env.example` — Environment variable template for `OPENWEATHER_KEY`.
- `.gitignore` — Excludes `.env` and Python build/cache artifacts from Git.
- `requirements.txt` — Python dependencies (`requests`, `python-dotenv`).

## Setup

### 1. Get a Free OpenWeather API Key
1. Sign up for a free account at [openweathermap.org](https://openweathermap.org/).
2. Navigate to **API keys** in your account dashboard and copy your key.
3. Note: Newly created keys can take up to a couple of hours to activate.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Your `.env` File
Copy `.env.example` to `.env` (or edit `.env` directly) and add your key:
```env
OPENWEATHER_KEY=your_actual_openweather_api_key
```

## How the API Key Is Protected

- Your `OPENWEATHER_KEY` is stored only in the local `.env` file and loaded at runtime using `python-dotenv` (`load_dotenv()` + `os.getenv("OPENWEATHER_KEY")`).
- `.env` is listed in `.gitignore`, so Git never tracks or pushes your secret key to GitHub.
- Only `.env.example` (containing a placeholder) is committed to the repository.

## Usage

### Interactive CLI
```bash
python app.py
```
Enter any city name when prompted, or press `Enter` on a blank line to quit.

### Single City Lookup
```bash
python app.py --city London
```

### Tkinter Desktop GUI
```bash
python app.py --gui
```

## Running Tests

```bash
python -m unittest test_weather_app.py -v
```
