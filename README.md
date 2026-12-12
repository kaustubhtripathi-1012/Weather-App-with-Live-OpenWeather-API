# Weather-App-with-Live-OpenWeather-API
A Python weather application that fetches real-time city temperature, humidity, wind speed, weather description, and a 5-day forecast from the [OpenWeatherMap API](https://openweathermap.org/api), with both a clean CLI and an optional Tkinter desktop GUI.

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

## Screenshots

| Delhi | Dubai | Kolkata |
| :---: | :---: | :---: |
| <img src="screenshot/Delhi.png" alt="Delhi Weather" width="260" /> | <img src="screenshot/Dubai.png" alt="Dubai Weather" width="260" /> | <img src="screenshot/Kolkata.png" alt="Kolkata Weather" width="260" /> |

| Mumbai | Thane |
| :---: | :---: |
| <img src="screenshot/mumbai.png" alt="Mumbai Weather" width="260" /> | <img src="screenshot/Thane.png" alt="Thane Weather" width="260" /> |
