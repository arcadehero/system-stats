---
name: local-weather
description: Get current OpenWeather conditions for the user's configured home city or a named city. Use for requests such as "Какая сейчас погода у меня?" or "What's the weather in Lisbon?"
---

# local-weather

1. Read `knowledge/local-weather/local-weather.md` for the tool interface.
2. Run `python tools/local-weather/local-weather.py` from the project root.
   For a named city, pass it as `location` in `TOOL_ARGS`. For weather at
   home, pass an empty object so the tool uses `OPENWEATHER_HOME_CITY`.
3. If the location is missing, ask for the city and country. If the tool
   returns candidates, ask the user which one they mean and rerun with
   that candidate's `lat` and `lon`. Report credential
   and network errors without asking the user to paste a key into the chat.
4. Give a brief summary with the resolved city, temperature in °C, conditions,
   and any other requested measurements present in the result.
