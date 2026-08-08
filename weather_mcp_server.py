"""
Weather-Prediction MCP Server.

Exposes weather-forecast tools over MCP (Model Context Protocol) so a
Databricks Agent Bricks agent can call them like any other tool:
    - get_current_weather(location)
    - get_forecast(location, days)
    - predict_umbrella_needed(location, date)
    - get_travel_recommendation(location, date)

These tools are backed by the Open-Meteo API (free, no API key required),
via the weather_broker.py adapter module. The agent can answer natural-
language weather questions like:
  - "Will it rain in Chicago tomorrow?"
  - "Should I bring a jacket to Austin this weekend?"
  - "What's the weather like in Paris next week?"

Deploy this as a Databricks App (same app.yaml + FastMCP entrypoint
pattern documented at
https://docs.databricks.com/aws/en/agents/mcp-tools/custom-mcp), then
register its URL as an external MCP server in Agent Bricks.

Run locally:
    python weather_mcp_server.py
"""

import logging
from typing import Union

from fastmcp import FastMCP

import weather_broker

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("weather-mcp-server")

mcp = FastMCP("weather-prediction")


@mcp.tool
def get_current_weather(location: str) -> dict:
    """
    Get current weather conditions for any location.
    
    Args:
        location: City name (e.g. "Chicago", "Austin, TX", "Paris, France"),
                 US zip code, or "lat,lon" coordinates.
    
    Returns:
        A dict with temperature (°F), feels_like, humidity (%), wind_speed (mph),
        precipitation (inches), conditions (text description), and timestamp.
    
    Example response:
        {
            "location": "Chicago",
            "latitude": 41.85,
            "longitude": -87.65,
            "temperature": 68.5,
            "feels_like": 65.2,
            "humidity": 72,
            "wind_speed": 12.3,
            "precipitation": 0.0,
            "conditions": "Partly cloudy",
            "timestamp": "2026-08-08T14:30:00"
        }
    """
    logger.info(f"Getting current weather for: {location}")
    return weather_broker.get_current_weather(location)


@mcp.tool
def get_forecast(location: str, days: int = 7) -> dict:
    """
    Get multi-day weather forecast for a location.
    
    Args:
        location: City name (e.g. "Austin", "New York, NY"), US zip code,
                 or "lat,lon" coordinates.
        days: Number of days to forecast (1-16, default 7).
    
    Returns:
        A dict with location info and a forecast array. Each forecast day
        contains: date (YYYY-MM-DD), temp_high (°F), temp_low (°F),
        precipitation_chance (%), precipitation_sum (inches), wind_speed_max (mph),
        and conditions (text description).
    
    Example response:
        {
            "location": "Austin",
            "latitude": 30.27,
            "longitude": -97.74,
            "forecast_days": 7,
            "forecast": [
                {
                    "date": "2026-08-09",
                    "temp_high": 95.0,
                    "temp_low": 75.5,
                    "precipitation_chance": 20,
                    "precipitation_sum": 0.0,
                    "wind_speed_max": 15.2,
                    "conditions": "Mainly clear"
                },
                ...
            ]
        }
    """
    logger.info(f"Getting {days}-day forecast for: {location}")
    return weather_broker.get_forecast(location, days)


@mcp.tool
def predict_umbrella_needed(location: str, date: str = None) -> dict:
    """
    Predict whether an umbrella is needed for a specific date based on
    precipitation probability and expected rainfall amount.
    
    Prediction logic:
      - "Yes, bring an umbrella" (high confidence):
          precip chance >= 60% OR rainfall >= 0.2 inches
      - "Consider bringing an umbrella" (moderate confidence):
          precip chance >= 40% OR rainfall >= 0.1 inches
      - "Umbrella not needed" (high confidence):
          precip chance < 40% AND rainfall < 0.1 inches
    
    Args:
        location: City name (e.g. "Chicago", "Seattle, WA"), US zip code,
                 or "lat,lon" coordinates.
        date: ISO date string (YYYY-MM-DD). Defaults to tomorrow if omitted.
              Must be within the next 7 days.
    
    Returns:
        A dict with recommendation ("Yes, bring an umbrella" / "Consider bringing
        an umbrella" / "Umbrella not needed"), confidence ("high" / "moderate"),
        reasoning (explanation of the decision), and forecast_details (the raw
        forecast data for that date).
    
    Example response:
        {
            "location": "Seattle",
            "date": "2026-08-09",
            "recommendation": "Yes, bring an umbrella",
            "confidence": "high",
            "reasoning": "High precipitation probability (75%) and/or significant rainfall expected (0.45 inches).",
            "forecast_details": {
                "date": "2026-08-09",
                "temp_high": 72.0,
                "temp_low": 58.3,
                "precipitation_chance": 75,
                "precipitation_sum": 0.45,
                "wind_speed_max": 18.7,
                "conditions": "Moderate rain"
            }
        }
    """
    logger.info(f"Predicting umbrella need for {location} on {date or 'tomorrow'}")
    return weather_broker.predict_umbrella_needed(location, date)


@mcp.tool
def get_travel_recommendation(location: str, date: str = None) -> dict:
    """
    Get a travel recommendation for a specific date based on weather conditions.
    
    Evaluates temperature, precipitation, wind, and overall conditions to provide
    a simple travel suitability score and advice.
    
    Scoring logic:
      - Ideal: temp 60-80°F, precip < 20%, wind < 15 mph, clear/partly cloudy
      - Good: temp 50-90°F, precip < 40%, wind < 25 mph, no severe weather
      - Fair: temp outside comfort range, or moderate precip/wind
      - Poor: extreme temp, high precip (>60%), or severe conditions
    
    Args:
        location: City name (e.g. "Paris", "Miami, FL"), US zip code,
                 or "lat,lon" coordinates.
        date: ISO date string (YYYY-MM-DD). Defaults to tomorrow if omitted.
              Must be within the next 7 days.
    
    Returns:
        A dict with rating ("Ideal" / "Good" / "Fair" / "Poor"), advice
        (what to bring/prepare), and forecast_details (the raw forecast
        data for that date).
    
    Example response:
        {
            "location": "Paris",
            "date": "2026-08-15",
            "rating": "Good",
            "advice": "Pleasant weather for travel. Bring a light jacket for evening. Sunglasses recommended.",
            "forecast_details": {
                "date": "2026-08-15",
                "temp_high": 78.0,
                "temp_low": 62.5,
                "precipitation_chance": 15,
                "precipitation_sum": 0.0,
                "wind_speed_max": 12.4,
                "conditions": "Partly cloudy"
            }
        }
    """
    logger.info(f"Getting travel recommendation for {location} on {date or 'tomorrow'}")
    
    # Get forecast for the date
    if date is None:
        from datetime import datetime, timedelta
        date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    
    forecast_data = weather_broker.get_forecast(location, days=7)
    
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
    
    # Extract forecast values
    temp_high = target_forecast["temp_high"]
    temp_low = target_forecast["temp_low"]
    precip_chance = target_forecast["precipitation_chance"]
    precip_sum = target_forecast["precipitation_sum"]
    wind_max = target_forecast["wind_speed_max"]
    conditions = target_forecast["conditions"].lower()
    
    # Scoring logic
    advice_items = []
    
    # Temperature assessment
    if 60 <= temp_high <= 80:
        temp_score = "ideal"
        advice_items.append("Comfortable temperatures expected.")
    elif 50 <= temp_high <= 90:
        temp_score = "good"
        if temp_high > 85:
            advice_items.append("Warm weather - stay hydrated and use sunscreen.")
        elif temp_low < 55:
            advice_items.append("Cool mornings/evenings - bring a light jacket.")
    elif temp_high > 90 or temp_low < 40:
        temp_score = "fair"
        if temp_high > 90:
            advice_items.append("Hot weather - seek shade and drink plenty of water.")
        else:
            advice_items.append("Cold weather - dress warmly.")
    else:
        temp_score = "poor"
        advice_items.append("Extreme temperatures - plan indoor activities if possible.")
    
    # Precipitation assessment
    if precip_chance < 20:
        precip_score = "ideal"
        advice_items.append("Dry conditions expected.")
    elif precip_chance < 40:
        precip_score = "good"
        advice_items.append("Low chance of rain - might want an umbrella just in case.")
    elif precip_chance < 60:
        precip_score = "fair"
        advice_items.append("Moderate rain likely - bring rain gear.")
    else:
        precip_score = "poor"
        advice_items.append("High chance of rain - expect wet conditions and plan accordingly.")
    
    # Wind assessment
    if wind_max < 15:
        wind_score = "ideal"
    elif wind_max < 25:
        wind_score = "good"
        advice_items.append("Breezy conditions expected.")
    elif wind_max < 35:
        wind_score = "fair"
        advice_items.append("Windy - secure loose items.")
    else:
        wind_score = "poor"
        advice_items.append("Very windy - travel may be difficult.")
    
    # Severe weather check
    severe_keywords = ["thunderstorm", "heavy", "violent", "hail", "snow"]
    if any(keyword in conditions for keyword in severe_keywords):
        overall_rating = "Poor"
        advice_items.insert(0, "Severe weather expected - consider rescheduling travel if possible.")
    else:
        # Overall rating based on scores
        score_values = {"ideal": 3, "good": 2, "fair": 1, "poor": 0}
        total_score = score_values[temp_score] + score_values[precip_score] + score_values[wind_score]
        
        if total_score >= 8:
            overall_rating = "Ideal"
        elif total_score >= 5:
            overall_rating = "Good"
        elif total_score >= 3:
            overall_rating = "Fair"
        else:
            overall_rating = "Poor"
    
    return {
        "location": forecast_data["location"],
        "date": date,
        "rating": overall_rating,
        "advice": " ".join(advice_items) if advice_items else "Standard travel preparations recommended.",
        "forecast_details": target_forecast,
    }


if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
