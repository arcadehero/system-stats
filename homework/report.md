# Проверка system-stats на Windows

Ветка `codex/windows-support`. Проверки выполняются по [README](../README.md).
В отчёт внесены результаты повторных запусков с полями `*_gib`.

- `AGENTS.md` задаёт правила диагностики проекта.
- `SKILL.md` описывает, когда и как агент запускает инструмент.
- Справка описывает параметры, формат JSON и правила интерпретации.
- Python-инструмент собирает метрики и возвращает JSON.


## 1. Прямой запуск инструмента

Выполнено в PowerShell из корня проекта.

```powershell
$env:TOOL_ARGS = '{"section":"load,mem,disk"}'
python tools/system-stats/system-stats.py
$toolExitCode = $LASTEXITCODE
Remove-Item Env:TOOL_ARGS
exit $toolExitCode
```

Код выхода — `0`. Все три секции вернули измерения. В `mem` и `disk` все шесть полей `*_gib` совпали с пересчётом из исходных байтов с округлением до двух знаков. **Проверка пройдена.**

- CPU — 5,4% при 16 логических процессорах.
- Память — доступно 13,64 из 31,77 ГиБ (42,9%).
- Системный диск `C:\` — свободно 225,97 из 952,22 ГиБ, занято 76,3%.

<details>
<summary>Полный JSON</summary>

```json
{
  "load": {
    "cpu_pct": 5.4,
    "cpu_count": 16
  },
  "mem": {
    "total_bytes": 34112241664,
    "used_bytes": 19464019968,
    "available_bytes": 14648221696,
    "total_gib": 31.77,
    "used_gib": 18.13,
    "available_gib": 13.64
  },
  "disk": {
    "path": "C:\\",
    "total_bytes": 1022436044800,
    "used_bytes": 779799842816,
    "free_bytes": 242636201984,
    "total_gib": 952.22,
    "used_gib": 726.25,
    "free_gib": 225.97,
    "used_pct": 76.3
  }
}
```

</details>

## 2. Автоматический выбор skill в новом чате

Первый запрос в новом локальном чате проекта:

> Проверь состояние компьютера: нагрузку, память и диск. Ответь кратко.

Codex прочитал `.agents/skills/system-stats/SKILL.md` и `knowledge/system-stats/system-stats.md`, затем запустил из корня проекта:

```powershell
$env:TOOL_ARGS = '{"section":"load,mem,disk"}'
python tools/system-stats/system-stats.py
```

Код выхода — `0`. Ответ Codex:

> - **Процессор** — загрузка 9,1%.
> - **Память** — доступно 13,61 из 31,77 ГиБ (43%).
> - **Диск C:** — занято 76,3%, свободно 225,97 ГиБ.

**Проверка пройдена.** Codex сам выбрал `system-stats` и собрал только `load,mem,disk`. Значения в ответе совпали с JSON с учётом округления.

<details>
<summary>Полный JSON</summary>

```json
{
  "load": {
    "cpu_pct": 9.1,
    "cpu_count": 16
  },
  "mem": {
    "total_bytes": 34112241664,
    "used_bytes": 19502342144,
    "available_bytes": 14609899520,
    "total_gib": 31.77,
    "used_gib": 18.16,
    "available_gib": 13.61
  },
  "disk": {
    "path": "C:\\",
    "total_bytes": 1022436044800,
    "used_bytes": 779800530944,
    "free_bytes": 242635513856,
    "total_gib": 952.22,
    "used_gib": 726.25,
    "free_gib": 225.97,
    "used_pct": 76.3
  }
}
```

</details>

## 3. Отдельный запрос uptime и неверный аргумент

### Запрос времени работы

> Через system-stats покажи только время работы системы.

В отдельном локальном чате Codex прочитал `SKILL.md` и справку, затем запустил из корня проекта:

```powershell
$env:TOOL_ARGS = '{"section":"uptime"}'
python tools/system-stats/system-stats.py
```

Код выхода — `0`. Единственный запуск диагностики собрал `uptime`. JSON выведен без внешнего ключа `uptime`.

> 7 часов 47 минут.

**Проверка пройдена.** Ответ совпал с `uptime_human`.

<details>
<summary>Полный JSON</summary>

```json
{
  "uptime_seconds": 28047,
  "uptime_human": "0d 7h 47m"
}
```

</details>

### Неверная секция

Выполнено в PowerShell из корня проекта.

```powershell
$env:TOOL_ARGS = '{"section":"unknown"}'
python tools/system-stats/system-stats.py
$toolExitCode = $LASTEXITCODE
Remove-Item Env:TOOL_ARGS
exit $toolExitCode
```

Код выхода — `1`. Инструмент вернул `invalid arguments`. **Проверка пройдена.**

<details>
<summary>Полный JSON</summary>

```json
{"error": "invalid arguments: unknown section(s): unknown (valid: all, load, mem, disk, uptime, top, ports, bench)"}
```

</details>

Все три шага README для Windows выполнены. Диагностика запускалась через `system-stats`.
