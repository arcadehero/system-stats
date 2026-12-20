# system-stats reference

Run from the project root; args go as JSON in `TOOL_ARGS`, result prints
to stdout as JSON:

```powershell
$env:TOOL_ARGS = '{"section":"load,mem,disk"}'
python tools/system-stats/system-stats.py
Remove-Item Env:TOOL_ARGS
```

On macOS or Linux:

```bash
TOOL_ARGS='{"section":"load,mem,disk"}' python3 tools/system-stats/system-stats.py
```

## Arguments

- `section` — a name or comma-separated list; default `load,mem,disk`.
- `top_n` — processes in `top`, 1..100, default 5.
- `mb` — megabytes hashed in `bench`, 1..1024, default 64.

## Sections

- `load` — logical CPU count (`cpu_count`) and Windows CPU utilization
  (`cpu_pct`, sampled over 250 ms), or load average (1/5/15 min) on macOS and Linux
- `mem` — total / used / available RAM as `*_bytes` and `*_gib`
- `disk` — usage of the Windows system drive or `/` on macOS and Linux,
  with total / used / free space as `*_bytes` and `*_gib`, plus `used_pct`
- `uptime` — system uptime
- `top` — top processes by CPU (`top_n`). On Windows, `cpu_pct` is
  the share of total logical CPU capacity and `mem_pct` is the working
  set as a percentage of visible physical RAM.
- `ports` — listening TCP ports
- `bench` — SHA-256 throughput benchmark (`mb`)
- `all` — all sections; explicit only, cannot be combined with others

## Output and error format

- One requested section — its result prints unwrapped; several — an
  object keyed by section name.
- Invalid arguments — `{"error": "invalid arguments: ..."}`, exit 1.
- A failed collector — `"error"` inside its section's result, exit 0.
  Inspect the error. If the execution sandbox blocks system access,
  request permission through the environment's approval mechanism and
  rerun this same tool outside the sandbox. Never bypass a denied approval
  or collect metrics with alternative commands. If the approved run still
  fails, report the error; do not claim successful diagnostics.

## Interpretation

- Use `*_gib` values to report RAM and disk capacity. They are rounded
  to two decimal places. Use the byte counts to calculate percentages.
- On Windows, report `cpu_pct` directly as CPU utilization.
  On macOS and Linux, compare `loadavg_5m` with `cpu_count`.
- Flag RAM when available is below ~10% of total; flag disk when
  `used_pct` is above 90%.
