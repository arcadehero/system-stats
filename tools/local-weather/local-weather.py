#!/usr/bin/env python3
"""Return current OpenWeather conditions as JSON using the standard library."""

import json
import math
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

BASE_URL = "https://api.openweathermap.org"
TIMEOUT = 10


class WeatherError(Exception):
    def __init__(self, code, message, **details):
        super().__init__(message)
        self.result = {"error": code, "message": message, **details}


def _get_json(path, api_key, **params):
    url = f"{BASE_URL}{path}?{urlencode({**params, 'appid': api_key})}"
    try:
        with urlopen(url, timeout=TIMEOUT) as response:
            return json.load(response)
    except HTTPError as exc:
        code = {401: "invalid_api_key", 429: "rate_limited"}.get(
            exc.code, "http_error"
        )
        raise WeatherError(code, f"OpenWeather returned HTTP {exc.code}.") from None
    except (URLError, OSError):
        raise WeatherError("network_error", "Could not reach OpenWeather.") from None
    except (ValueError, UnicodeError):
        raise WeatherError("invalid_response", "OpenWeather returned invalid JSON.") from None


def _resolve_location(location, api_key):
    places = _get_json("/geo/1.0/direct", api_key, q=location, limit=5)
    if not isinstance(places, list):
        raise WeatherError("invalid_response", "Expected a list of locations.")
    if not places:
        raise WeatherError("location_not_found", "OpenWeather did not find the location.")
    candidates = [
        {
            "city": place.get("local_names", {}).get("ru", place["name"]),
            "country": place["country"],
            "region": place.get("state"),
            "lat": place["lat"],
            "lon": place["lon"],
        }
        for place in places
    ]
    if len(candidates) > 1:
        raise WeatherError(
            "ambiguous_location", "Multiple locations matched.", candidates=candidates
        )
    return candidates[0]


def _coordinates(args):
    lat, lon = args.get("lat"), args.get("lon")
    for name, value, bound in (("lat", lat, 90), ("lon", lon, 180)):
        if type(value) not in (int, float) or not -bound <= value <= bound:
            raise WeatherError("invalid_arguments", f"{name} must be between {-bound} and {bound}.")
    return lat, lon


def current_weather(args):
    place = None
    if "lat" in args or "lon" in args:
        if "location" in args:
            raise WeatherError("invalid_arguments", "Use location or lat and lon.")
        lat, lon = _coordinates(args)
    else:
        location = args.get("location", os.environ.get("OPENWEATHER_HOME_CITY", ""))
        if not isinstance(location, str):
            raise WeatherError("invalid_arguments", "location must be a string.")
        if not location.strip():
            raise WeatherError("missing_location", "Set OPENWEATHER_HOME_CITY or provide location.")

    api_key = os.environ.get("OPENWEATHER_API_KEY", "").strip()
    if not api_key:
        raise WeatherError("missing_api_key", "Set OPENWEATHER_API_KEY in the environment.")
    if "lat" not in args:
        place = _resolve_location(location.strip(), api_key)
        lat, lon = place["lat"], place["lon"]

    data = _get_json("/data/2.5/weather", api_key, lat=lat, lon=lon, units="metric", lang="ru")
    conditions = data["weather"][0]["description"]
    main = data["main"]
    result = {
        "city": place["city"] if place else data["name"],
        "country": place["country"] if place else data.get("sys", {}).get("country"),
        "conditions": conditions,
        "temp_c": main["temp"],
        "feels_like_c": main.get("feels_like"),
        "humidity_pct": main.get("humidity"),
        "wind_mps": data.get("wind", {}).get("speed"),
    }
    if not isinstance(conditions, str) or type(result["temp_c"]) not in (int, float):
        raise WeatherError("invalid_response", "OpenWeather returned incomplete conditions.")
    if not math.isfinite(result["temp_c"]):
        raise WeatherError("invalid_response", "OpenWeather returned an invalid temperature.")
    return result


def main():
    try:
        try:
            args = json.loads(os.environ.get("TOOL_ARGS", "{}"))
        except ValueError:
            raise WeatherError("invalid_arguments", "TOOL_ARGS must be valid JSON.") from None
        if not isinstance(args, dict):
            raise WeatherError("invalid_arguments", "TOOL_ARGS must be a JSON object.")
        result = current_weather(args)
    except WeatherError as exc:
        print(json.dumps(exc.result))
        return 1
    except (KeyError, IndexError, TypeError, AttributeError):
        print(json.dumps({
            "error": "invalid_response",
            "message": "OpenWeather returned an unexpected response.",
        }))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
