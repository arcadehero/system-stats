# AGENTS.md

## System diagnostics

Machine state (CPU, memory, disk, uptime, processes, ports, benchmark) is
collected only via the `system-stats` skill. Never gather these metrics
with ad-hoc shell commands; read-only: never kill processes or change
system settings.

## Current weather

Use the `local-weather` skill for current weather at home or in a named
city. Use the configured home city for "weather at home" and ask for the
city and country if the location is missing or ambiguous. Keep the
OpenWeather API key in the environment and out of commands, logs and files.
