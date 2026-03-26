from mcp.server.fastmcp import FastMCP
from typing import Dict, Any
import requests
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP("WeatherTools")

@mcp.tool()
def get_weather_forecast(latitude: float, longitude: float, date: str) -> Dict[str, Any]:
    """Get weather forecast for a location on a specific date. Date format: YYYY-MM-DD"""
    r = requests.get("https://api.open-meteo.com/v1/forecast", params={
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode",
        "timezone": "auto",
        "start_date": date,
        "end_date": date,
    }, timeout=20)
    r.raise_for_status()
    data = r.json()

    daily = data.get("daily", {})
    return {
        "date": date,
        "latitude": latitude,
        "longitude": longitude,
        "temperature_max": daily.get("temperature_2m_max", [None])[0],
        "temperature_min": daily.get("temperature_2m_min", [None])[0],
        "precipitation_mm": daily.get("precipitation_sum", [None])[0],
        "weathercode": daily.get("weathercode", [None])[0],
    }

@mcp.tool()
def get_coordinates(city: str) -> Dict[str, Any]:
    """Get latitude and longitude for a city name."""
    r = requests.get("https://geocoding-api.open-meteo.com/v1/search", params={
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json",
    }, timeout=20)
    r.raise_for_status()
    results = r.json().get("results", [])
    if not results:
        return {"error": f"City '{city}' not found"}
    top = results[0]
    return {
        "city": top.get("name"),
        "country": top.get("country"),
        "latitude": top.get("latitude"),
        "longitude": top.get("longitude"),
    }

if __name__ == "__main__":
    mcp.run()
