# local-weather reference

Run from the project root with Python 3. The tool reads JSON from
`TOOL_ARGS` and prints JSON to stdout.

- `{}` uses `OPENWEATHER_HOME_CITY`, for example `Лиссабон,PT`.
- `{"location":"Porto,PT"}` uses a named city. Add the two-letter country
  code when known.
- `{"lat":38.72,"lon":-9.14}` uses a selected candidate's coordinates.
  Supply both numbers and omit `location`.

Set `OPENWEATHER_API_KEY` in the environment of the process running
the tool. Use HTTPS for both the
[Geocoding API](https://openweathermap.org/api/geocoding-api) and the
[Current Weather API](https://openweathermap.org/api/current).

On success the tool exits with code 0 and returns `city`, `country`,
`conditions`, `temp_c`, `feels_like_c`, `humidity_pct` and `wind_mps`.
The weather description is requested in Russian. Omit optional fields
with null values when summarizing.

On failure the tool exits with code 1 and returns `error` and `message`.
`ambiguous_location` also returns `candidates` with city, region,
country and coordinates. `location_not_found` means the geocoder
returned no matches. `missing_location` and `missing_api_key` indicate
missing configuration. `invalid_api_key` and `rate_limited` are
OpenWeather HTTP errors. `network_error` indicates a connection failure.
