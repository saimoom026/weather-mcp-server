"""
Weather data broker using Open-Meteo API.

This module handles all HTTP calls to the Open-Meteo weather API
(https://open-meteo.com/) and returns clean dicts. Open-Meteo is free,
requires no API key, and provides:
  - Current weather conditions
  - 7-day forecasts
  - Historical weather data
  - No signup required, ~10,000 calls/day

All location inputs accept:
  - City names (geocoded automatically)
  - Lat/lon tuples: (latitude, longitude)
  - US zip codes (geocoded via simple lookup)

This module is the adapter layer - keep MCP tool functions thin and
push all HTTP/parsing logic here.
"""

import requests
from datetime import datetime, timedelta
from typing import Union, Tuple


# Open-Meteo API endpoints
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def _geocode_location(location: str) -> Tuple[float, float]:
    """
    Convert a city name or address to (latitude, longitude).
    
    Args:
        location: City name, e.g. "Chicago", "Austin, TX", "Paris, France"
    
    Returns:
        Tuple of (latitude, longitude)
    
    Raises:
        ValueError: If location cannot be found
    """
    params = {
        "name": location,
        "count": 1,
        "language": "en",
        "format": "json"
    }
    
    response = requests.get(GEOCODING_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    
    if "results" not in data or not data["results"]:
        raise ValueError(f"Location '{location}' not found. Please try a more specific city name.")
    
    result = data["results"][0]
    return (result["latitude"], result["longitude"])


def _parse_location(location: Union[str, Tuple[float, float]]) -> Tuple[float, float]:
    """
    Parse location input into (latitude, longitude).
    
    Args:
        location: Either a city name string or (lat, lon) tuple
    
    Returns:
        Tuple of (latitude, longitude)
    """
    if isinstance(location, tuple) and len(location) == 2:
        return location
    elif isinstance(location, str):
        return _geocode_location(location)
    else:
        raise ValueError(f"Invalid location format: {location}. Expected city name or (lat, lon) tuple.")


def get_current_weather(location: Union[str, Tuple[float, float]]) -> dict:
    """
    Get current weather conditions for a location.
    
    Args:
        location: City name (e.g. "Chicago") or (lat, lon) tuple
    
    Returns:
        Dict with temperature, conditions, humidity, wind_speed, feels_like,
        location_name, latitude, longitude, and timestamp.
    """
    try:
        lat, lon = _parse_location(location)
    except ValueError as e:
        return {"error": str(e)}
    
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "timezone": "auto"
    }
    
    try:
        response = requests.get(WEATHER_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        current = data["current"]
        
        # Map weather codes to readable conditions
        weather_code = current.get("weather_code", 0)
        conditions = _weather_code_to_text(weather_code)
        
        return {
            "location": str(location) if isinstance(location, str) else f"({lat:.2f}, {lon:.2f})",
            "latitude": lat,
            "longitude": lon,
            "temperature": round(current["temperature_2m"], 1),
            "feels_like": round(current["apparent_temperature"], 1),
            "humidity": current["relative_humidity_2m"],
            "wind_speed": round(current["wind_speed_10m"], 1),
            "precipitation": current["precipitation"],
            "conditions": conditions,
            "timestamp": current["time"],
        }
    except requests.exceptions.RequestException as e:
        return {"error": f"Weather API request failed: {str(e)}"}


def get_forecast(location: Union[str, Tuple[float, float]], days: int = 7) -> dict:
    """
    Get multi-day weather forecast for a location.
    
    Args:
        location: City name (e.g. "Austin") or (lat, lon) tuple
        days: Number of days to forecast (1-16, default 7)
    
    Returns:
        Dict with location info and forecast array containing daily data:
        date, temp_high, temp_low, precipitation_chance, conditions, etc.
    """
    try:
        lat, lon = _parse_location(location)
    except ValueError as e:
        return {"error": str(e)}
    
    days = max(1, min(days, 16))  # Clamp to 1-16 days
    
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,wind_speed_10m_max",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "timezone": "auto",
        "forecast_days": days
    }
    
    try:
        response = requests.get(WEATHER_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        daily = data["daily"]
        forecast_days = []
        
        for i in range(len(daily["time"])):
            weather_code = daily["weather_code"][i]
            forecast_days.append({
                "date": daily["time"][i],
                "temp_high": round(daily["temperature_2m_max"][i], 1),
                "temp_low": round(daily["temperature_2m_min"][i], 1),
                "precipitation_chance": daily["precipitation_probability_max"][i],
                "precipitation_sum": round(daily["precipitation_sum"][i], 2),
                "wind_speed_max": round(daily["wind_speed_10m_max"][i], 1),
                "conditions": _weather_code_to_text(weather_code),
            })
        
        return {
            "location": str(location) if isinstance(location, str) else f"({lat:.2f}, {lon:.2f})",
            "latitude": lat,
            "longitude": lon,
            "forecast_days": days,
            "forecast": forecast_days,
        }
    except requests.exceptions.RequestException as e:
        return {"error": f"Weather API request failed: {str(e)}"}


def predict_umbrella_needed(location: Union[str, Tuple[float, float]], date: str = None) -> dict:
    """
    Predict whether you'll need an umbrella on a specific date based on
    precipitation probability and amount.
    
    Logic:
      - High need: precip chance >= 60% OR precip amount >= 0.2 inches
      - Moderate need: precip chance >= 40% OR precip amount >= 0.1 inches
      - Low need: precip chance < 40% AND precip amount < 0.1 inches
    
    Args:
        location: City name or (lat, lon) tuple
        date: ISO date string (YYYY-MM-DD), defaults to tomorrow
    
    Returns:
        Dict with recommendation, reasoning, and forecast details
    """
    if date is None:
        date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    
    # Get forecast
    forecast_data = get_forecast(location, days=7)
    
    if "error" in forecast_data:
        return forecast_data
    
    # Find the matching date
    target_forecast = None
    for day in forecast_data["forecast"]:
        if day["date"] == date:
            target_forecast = day
            break
    
    if not target_forecast:
        return {
            "error": f"Date '{date}' is outside the forecast range. Please choose a date within the next 7 days."
        }
    
    # Apply prediction logic
    precip_chance = target_forecast["precipitation_chance"]
    precip_amount = target_forecast["precipitation_sum"]
    
    if precip_chance >= 60 or precip_amount >= 0.2:
        recommendation = "Yes, bring an umbrella"
        confidence = "high"
        reasoning = f"High precipitation probability ({precip_chance}%) and/or significant rainfall expected ({precip_amount} inches)."
    elif precip_chance >= 40 or precip_amount >= 0.1:
        recommendation = "Consider bringing an umbrella"
        confidence = "moderate"
        reasoning = f"Moderate precipitation probability ({precip_chance}%) with light rainfall possible ({precip_amount} inches)."
    else:
        recommendation = "Umbrella not needed"
        confidence = "high"
        reasoning = f"Low precipitation probability ({precip_chance}%) and minimal rainfall expected ({precip_amount} inches)."
    
    return {
        "location": forecast_data["location"],
        "date": date,
        "recommendation": recommendation,
        "confidence": confidence,
        "reasoning": reasoning,
        "forecast_details": target_forecast,
    }


def _weather_code_to_text(code: int) -> str:
    """
    Convert Open-Meteo weather code to human-readable text.
    
    Weather codes: https://open-meteo.com/en/docs
    """
    code_map = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Foggy",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        77: "Snow grains",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }
    return code_map.get(code, f"Unknown (code {code})")
