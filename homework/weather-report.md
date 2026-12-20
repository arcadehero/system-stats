# Проверка local-weather на Windows

## Прямой запуск

Параметр `location` задаёт город для запроса. В окружении проверки
`OPENWEATHER_API_KEY` отсутствовал.

```powershell
$env:TOOL_ARGS = '{"location":"Lisbon,PT"}'
python tools/local-weather/local-weather.py
$LASTEXITCODE
```

Код выхода — `1`. Инструмент сообщил, какую переменную нужно настроить.

<details>
<summary>Полный JSON</summary>

```json
{"error": "missing_api_key", "message": "Set OPENWEATHER_API_KEY in the environment."}
```

</details>

## Автоматический выбор skill

Первый запрос в новом локальном чате проекта:

> Какая сейчас погода у меня?

Codex прочитал `.agents/skills/local-weather/SKILL.md` и
`knowledge/local-weather/local-weather.md`, затем выполнил:

```powershell
$env:TOOL_ARGS = '{}'
python tools/local-weather/local-weather.py
```

Не был задан `OPENWEATHER_HOME_CITY`. Инструмент вернул код `1`, а
Codex попросил уточнить город и страну. **Автоматический выбор пройден.**

<details>
<summary>Полный JSON</summary>

```json
{"error": "missing_location", "message": "Set OPENWEATHER_HOME_CITY or provide location."}
```

</details>

## Проверка ответов OpenWeather

Локальная проверка через `python -B -` с `unittest.mock` подставляла ответы
для `urllib.request.urlopen` в модуле инструмента. Она прошла с кодом `0`.

- Город из окружения передан геокодеру по HTTPS. Инструмент использовал
  полученные координаты, запросил метрические единицы и вернул ожидаемые
  температуру, описание, влажность и ветер.
- Пустой список геокодера дал `location_not_found` и код `1`.
- Одноимённые города дали `ambiguous_location` и список кандидатов.
  Повтор с выбранными координатами вызвал сразу текущую погоду.
- Проверены HTTP 401 и 429, неверные координаты и отсутствие тестового
  ключа в выводе ошибки.

В приведённых выше проверках сетевых запросов не было.

## Живой запрос к OpenWeather

Запрос «Какая сейчас погода у меня?» проверен прямым запуском инструмента
по инструкции skill. Город и ключ загружены из пользовательского окружения
Windows в процесс PowerShell.

```powershell
$env:OPENWEATHER_HOME_CITY = [Environment]::GetEnvironmentVariable('OPENWEATHER_HOME_CITY', 'User')
$env:OPENWEATHER_API_KEY = [Environment]::GetEnvironmentVariable('OPENWEATHER_API_KEY', 'User')
$env:TOOL_ARGS = '{}'
python tools/local-weather/local-weather.py
exit $LASTEXITCODE
```

Первый запуск в песочнице вернул `network_error` и код `1`.
Повтор той же команды вне песочницы дошёл до OpenWeather. Сервис вернул
HTTP 401, а инструмент — `invalid_api_key` и код `1`.
При этой попытке погодные данные не получены.

После настройки города `Abu Dhabi,AE` пользователь повторил запуск
в PowerShell и сообщил тот же результат: HTTP 401, `invalid_api_key`
и код выхода `1`.

<details>
<summary>Полный JSON обеих попыток</summary>

```json
{"error": "network_error", "message": "Could not reach OpenWeather."}
```

```json
{"error": "invalid_api_key", "message": "OpenWeather returned HTTP 401."}
```

</details>

### Повтор после активации ключа

В PowerShell из корня проекта выполнен запрос для `Abu Dhabi,AE`:

```powershell
$env:OPENWEATHER_API_KEY = [Environment]::GetEnvironmentVariable('OPENWEATHER_API_KEY', 'User')
$env:TOOL_ARGS = '{"location":"Abu Dhabi,AE"}'
python -X utf8 tools/local-weather/local-weather.py
exit $LASTEXITCODE
```

OpenWeather вернул текущие условия для Абу-Даби (AE). Код выхода — `0`. **Живая проверка пройдена.**

- Ясно, температура 21,01 °C, ощущается как 20,37 °C.
- Влажность — 46%, ветер — 4,63 м/с.

<details>
<summary>Полный JSON</summary>

```json
{
  "city": "\u0410\u0431\u0443-\u0414\u0430\u0431\u0438",
  "country": "AE",
  "conditions": "\u044f\u0441\u043d\u043e",
  "temp_c": 21.01,
  "feels_like_c": 20.37,
  "humidity_pct": 46,
  "wind_mps": 4.63
}
```

</details>
