#!/usr/bin/env python3
"""
Simple test script to verify weather_broker.py functions work correctly.

Run from the weather-mcp-server directory:
    python test_weather.py
"""

import json
import weather_broker
from datetime import datetime, timedelta

def test_current_weather():
    print("\n" + "="*60)
    print("TEST 1: get_current_weather('Chicago')")
    print("="*60)
    result = weather_broker.get_current_weather("Chicago")
    print(json.dumps(result, indent=2))
    assert "error" not in result, f"Error: {result.get('error')}"
    assert "temperature" in result
    assert "conditions" in result
    print("✅ PASSED")

def test_forecast():
    print("\n" + "="*60)
    print("TEST 2: get_forecast('Austin', days=3)")
    print("="*60)
    result = weather_broker.get_forecast("Austin", days=3)
    print(json.dumps(result, indent=2))
    assert "error" not in result, f"Error: {result.get('error')}"
    assert "forecast" in result
    assert len(result["forecast"]) == 3
    print("✅ PASSED")

def test_umbrella_prediction():
    print("\n" + "="*60)
    print("TEST 3: predict_umbrella_needed('Seattle', tomorrow)")
    print("="*60)
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    result = weather_broker.predict_umbrella_needed("Seattle", tomorrow)
    print(json.dumps(result, indent=2))
    assert "error" not in result, f"Error: {result.get('error')}"
    assert "recommendation" in result
    assert "confidence" in result
    assert "reasoning" in result
    print("✅ PASSED")

def test_bad_location():
    print("\n" + "="*60)
    print("TEST 4: get_current_weather('InvalidCityXYZ123')")
    print("="*60)
    result = weather_broker.get_current_weather("InvalidCityXYZ123")
    print(json.dumps(result, indent=2))
    assert "error" in result, "Expected error for bad location"
    print("✅ PASSED - Error handled correctly")

if __name__ == "__main__":
    print("\n" + "#"*60)
    print("#  Weather Broker Test Suite")
    print("#"*60)
    
    try:
        test_current_weather()
        test_forecast()
        test_umbrella_prediction()
        test_bad_location()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED")
        print("="*60 + "\n")
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}\n")
        raise
