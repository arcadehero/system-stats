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

Живой запрос к OpenWeather остаётся проверить после настройки действующего
ключа и домашнего города. В приведённых проверках сетевых запросов не было.
