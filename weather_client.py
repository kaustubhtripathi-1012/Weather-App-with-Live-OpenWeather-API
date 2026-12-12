"""OpenWeatherMap API client with error handling, parsing, and TTL caching."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any, Optional

import requests
from dotenv import load_dotenv

CURRENT_WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
DEFAULT_TIMEOUT = 10
DEFAULT_CACHE_TTL_SECONDS = 300  # 5 minutes to avoid hitting free-tier limits


class WeatherAPIError(Exception):
    """Raised when a weather API request fails with a user-facing message."""


@dataclass(frozen=True)
class CurrentWeather:
    """Structured current weather summary for a city."""

    city: str
    country: str
    temperature: Optional[float]
    feels_like: Optional[float]
    humidity: Optional[int]
    description: str
    wind_speed: Optional[float]


@dataclass(frozen=True)
class ForecastDay:
    """Structured daily forecast summary."""

    date: str
    temperature: Optional[float]
    humidity: Optional[int]
    description: str


def load_api_key() -> Optional[str]:
    """Load the OpenWeather API key from .env / environment variables."""
    load_dotenv()
    key = os.getenv("OPENWEATHER_KEY", "").strip()
    if not key or key == "your_openweather_api_key_here":
        return None
    return key


class WeatherClient:
    """Client for fetching and caching OpenWeatherMap current and forecast data."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        units: str = "metric",
        timeout: int = DEFAULT_TIMEOUT,
        cache_ttl: int = DEFAULT_CACHE_TTL_SECONDS,
    ) -> None:
        self.api_key = api_key if api_key is not None else load_api_key()
        self.units = units
        self.timeout = timeout
        self.cache_ttl = cache_ttl
        self._cache: dict[tuple[str, str, str], tuple[float, dict[str, Any]]] = {}

    def _fetch_json(self, url: str, city: str) -> dict[str, Any]:
        """Fetch JSON from an OpenWeather endpoint with caching and error handling."""
        if not self.api_key:
            raise WeatherAPIError(
                "Missing OPENWEATHER_KEY. Add your API key to a .env file and try again."
            )

        cleaned_city = city.strip()
        if not cleaned_city:
            raise WeatherAPIError("City name cannot be empty.")

        cache_key = (url, cleaned_city.lower(), self.units)
        now = time.monotonic()
        cached = self._cache.get(cache_key)
        if cached is not None:
            cached_at, payload = cached
            if now - cached_at < self.cache_ttl:
                return payload

        try:
            response = requests.get(
                url,
                params={"q": cleaned_city, "appid": self.api_key, "units": self.units},
                timeout=self.timeout,
            )
        except requests.exceptions.RequestException as exc:
            raise WeatherAPIError(
                "Network problem. Check your internet connection and try again."
            ) from exc

        if response.status_code == 404:
            raise WeatherAPIError(f"City '{cleaned_city}' not found.")
        if response.status_code == 401:
            raise WeatherAPIError(
                "Invalid or inactive API key (401). New OpenWeather keys can take up to a couple of hours to activate."
            )
        if response.status_code != 200:
            raise WeatherAPIError(f"API error: HTTP {response.status_code}")

        try:
            data = response.json()
        except ValueError as exc:
            raise WeatherAPIError("Received an invalid JSON response from the weather API.") from exc

        self._cache[cache_key] = (now, data)
        return data

    def get_current_weather(self, city: str) -> CurrentWeather:
        """Fetch and parse current weather for a city."""
        data = self._fetch_json(CURRENT_WEATHER_URL, city)
        return parse_current_weather(data, fallback_city=city.strip())

    def get_forecast(self, city: str, days: int = 5) -> list[ForecastDay]:
        """Fetch and parse a multi-day forecast (one representative entry per day)."""
        data = self._fetch_json(FORECAST_URL, city)
        return parse_forecast(data, max_days=days)


def _extract_description(weather_list: Any) -> str:
    """Safely extract and capitalize the weather description."""
    if isinstance(weather_list, list) and weather_list and isinstance(weather_list[0], dict):
        desc = weather_list[0].get("description")
        if desc:
            return str(desc).capitalize()
    return "N/A"


def parse_current_weather(data: dict[str, Any], fallback_city: str = "") -> CurrentWeather:
    """Safely extract current weather fields using .get() defaults."""
    main = data.get("main") or {}
    sys_info = data.get("sys") or {}
    wind = data.get("wind") or {}

    return CurrentWeather(
        city=data.get("name") or fallback_city or "Unknown",
        country=sys_info.get("country") or "",
        temperature=main.get("temp"),
        feels_like=main.get("feels_like"),
        humidity=main.get("humidity"),
        description=_extract_description(data.get("weather")),
        wind_speed=wind.get("speed"),
    )


def parse_forecast(data: dict[str, Any], max_days: int = 5) -> list[ForecastDay]:
    """Select one representative forecast entry per day (preferring 12:00:00)."""
    entries = data.get("list") or []
    by_date: dict[str, dict[str, Any]] = {}

    for entry in entries:
        if not isinstance(entry, dict):
            continue
        dt_txt = entry.get("dt_txt") or ""
        if not dt_txt:
            continue
        date_part = dt_txt.split(" ")[0]
        # Prefer midday reading when available; otherwise keep the first entry for that date.
        if date_part not in by_date or dt_txt.endswith("12:00:00"):
            by_date[date_part] = entry

    forecast_days: list[ForecastDay] = []
    for date_str in sorted(by_date)[:max_days]:
        entry = by_date[date_str]
        main = entry.get("main") or {}
        forecast_days.append(
            ForecastDay(
                date=date_str,
                temperature=main.get("temp"),
                humidity=main.get("humidity"),
                description=_extract_description(entry.get("weather")),
            )
        )

    return forecast_days
