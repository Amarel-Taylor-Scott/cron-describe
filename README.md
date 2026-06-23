# cron-describe

Turn a cron expression into plain English — and see exactly when it will next run. Pure
standard library, no dependencies.

```bash
$ cron-describe describe "30 9 * * 1-5"
At 09:30, Monday through Friday.

$ cron-describe describe "0 0 1 1 *"
At 00:00, on day-of-month 1, in January.

$ cron-describe next "*/15 * * * *" --after 2026-01-01T10:07 -n 3
2026-01-01 10:15 Thu
2026-01-01 10:30 Thu
2026-01-01 10:45 Thu
```

"Wait, does `0 0 1 * 1` mean the 1st **and** every Monday, or the 1st **or** every Monday?"
cron-describe answers that (it's *or* — the standard cron quirk) and shows you the actual
upcoming timestamps so you never have to guess.

## Why

- **Sanity-check a crontab line** before you commit it.
- **Document schedules** in human terms in a README or runbook.
- **Validate cron in CI** — `cron-describe check "..."` exits non-zero on a bad expression.
- **Preview the schedule** — list the next N fire times from any reference instant.

## Install

```bash
pip install -e .
```

(Or copy the `cron_describe/` package — no dependencies.)

## CLI

```bash
cron-describe describe "0 */2 * * *"          # plain-English description
cron-describe next "30 9 * * 1-5"             # next 5 runs from now
cron-describe next "0 0 29 2 *" -n 3          # next 3 leap-day runs
cron-describe next "*/15 * * * *" --after 2026-01-01T10:07 --format "%Y-%m-%d %H:%M"
cron-describe check "61 * * * *"; echo $?     # -> invalid (exit 1)
```

`next` uses the current time by default; pass `--after <ISO 8601>` for a fixed reference
(handy for tests and docs).

## What it supports

Standard 5-field cron (`minute hour day-of-month month day-of-week`):

| Syntax | Example | Meaning |
|--------|---------|---------|
| `*` | `* * * * *` | every value |
| list | `1,15,30` | those values |
| range | `1-5` | inclusive range |
| step | `*/15`, `0-30/10` | every Nth value |
| names | `JAN-MAR`, `MON-FRI` | month / day-of-week names |

Day-of-month and day-of-week follow the standard rule: when **both** are restricted, a day
matches if **either** matches; otherwise they AND with the rest.

## Library

```python
from cron_describe import CronExpression
from datetime import datetime

c = CronExpression.parse("30 9 * * 1-5")
c.describe()                                   # "At 09:30, Monday through Friday."
c.matches(datetime(2026, 6, 22, 9, 30))        # True (a Monday)
c.next_runs(datetime(2026, 6, 22, 0, 0), 3)    # [datetime(...), datetime(...), datetime(...)]
```

`next_runs` takes an explicit reference time, so it's fully deterministic — no hidden
dependence on the wall clock.

## Notes & limits

- 5-field cron only. Non-standard extensions (`@daily`, seconds field, `L`/`W`/`#`
  qualifiers, `?`) are not parsed.
- All times are naive/local `datetime`s; timezone and DST handling are the caller's
  responsibility.
- `next_runs` searches minute-by-minute up to ~4 years ahead (enough for `Feb 29`
  schedules); beyond that it returns what it found.

## License

[MIT](LICENSE) © 2026 Amarel Taylor Scott
