"""Henter værdata fra Yr Location Forecast API."""

from __future__ import annotations

import datetime
import requests
from typing import Any

BASE_URL = "https://api.met.no/weatherapi/locationforecast/2.0/complete"
HEADERS = {
    "User-Agent": "YrTemperatureHistoryScript/1.0 https://github.com/yourusername",
}


def fetch_location_forecast(latitude: float, longitude: float, altitude: int | None = None) -> dict[str, Any]:
    """Hent raw JSON-data for en lokasjon fra Yr."""
    params = {
        "lat": str(latitude),
        "lon": str(longitude),
    }
    if altitude is not None:
        params["altitude"] = str(altitude)

    response = requests.get(BASE_URL, headers=HEADERS, params=params, timeout=20)
    response.raise_for_status()
    return response.json()


def parse_temperature_timeseries(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Parse temperature values fra Yr JSON-respons."""
    timeseries = data.get("properties", {}).get("timeseries", [])
    results: list[dict[str, Any]] = []

    for item in timeseries:
        time_str = item.get("time")
        if time_str is None:
            continue

        details = item.get("data", {}).get("instant", {}).get("details", {})
        temperature = details.get("air_temperature")
        if temperature is None:
            continue

        results.append({
            "time": time_str,
            "temperature": temperature,
        })

    return results


def filter_timeseries(
    timeseries: list[dict[str, Any]],
    start_time: datetime.datetime,
    end_time: datetime.datetime,
    hour_step: int = 3,
) -> list[dict[str, Any]]:
    """Filtrer resultatet til ønsket tidsperiode og intervall."""
    filtered: list[dict[str, Any]] = []
    for row in timeseries:
        time = datetime.datetime.fromisoformat(row["time"].replace("Z", "+00:00"))
        if time < start_time or time > end_time:
            continue
        if time.hour % hour_step != 0:
            continue
        filtered.append({
            "time": time,
            "temperature": row["temperature"],
        })
    return filtered
