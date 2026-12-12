"""CLI entry point for the OpenWeather Live Weather App."""

from __future__ import annotations

import argparse
from typing import Optional

from weather_client import CurrentWeather, ForecastDay, WeatherAPIError, WeatherClient


def _fmt_value(value: Optional[float | int], suffix: str = "") -> str:
    if value is None:
        return "N/A"
    if isinstance(value, float):
        return f"{value:.1f}{suffix}"
    return f"{value}{suffix}"


def format_weather_report(current: CurrentWeather, forecast: list[ForecastDay]) -> str:
    """Render current weather and a 5-day forecast table as clean CLI text."""
    location = f"{current.city}, {current.country}" if current.country else current.city
    lines = [
        "",
        f"=== Weather for {location} ===",
        f"Temperature : {_fmt_value(current.temperature, ' °C')} "
        f"(Feels like {_fmt_value(current.feels_like, ' °C')})",
        f"Humidity    : {_fmt_value(current.humidity, '%')}",
        f"Condition   : {current.description}",
        f"Wind Speed  : {_fmt_value(current.wind_speed, ' m/s')}",
    ]

    if forecast:
        lines.extend(
            [
                "",
                "--- 5-Day Forecast ---",
                f"{'Date':<12} {'Temp':>8} {'Humidity':>10}  {'Description'}",
                f"{'-' * 12} {'-' * 8} {'-' * 10}  {'-' * 20}",
            ]
        )
        for day in forecast:
            temp_str = _fmt_value(day.temperature, " °C")
            hum_str = _fmt_value(day.humidity, "%")
            lines.append(f"{day.date:<12} {temp_str:>8} {hum_str:>10}  {day.description}")

    lines.append("")
    return "\n".join(lines)


def lookup_and_print(client: WeatherClient, city: str) -> None:
    """Fetch and print weather and forecast for a single city."""
    try:
        current = client.get_current_weather(city)
        forecast = client.get_forecast(city)
        print(format_weather_report(current, forecast))
    except WeatherAPIError as exc:
        print(f"\nError: {exc}\n")


def run_cli_loop(client: WeatherClient) -> None:
    """Interactive CLI loop asking for a city until blank input."""
    print("OpenWeather Live Weather App (press Enter on a blank line to quit)")
    if not client.api_key:
        print(
            "Warning: OPENWEATHER_KEY is not configured. "
            "Copy .env.example to .env and add your OpenWeatherMap API key."
        )

    while True:
        try:
            city = input("City (blank to quit): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not city:
            print("Goodbye!")
            break

        lookup_and_print(client, city)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch real-time temperature, humidity, and 5-day forecast from OpenWeatherMap."
    )
    parser.add_argument("--city", help="Fetch weather for a single city and exit.")
    parser.add_argument("--gui", action="store_true", help="Launch the Tkinter desktop GUI.")
    args = parser.parse_args()

    if args.gui:
        from gui import launch_gui

        launch_gui()
        return

    client = WeatherClient()
    if args.city:
        lookup_and_print(client, args.city)
    else:
        run_cli_loop(client)


if __name__ == "__main__":
    main()
