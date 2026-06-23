# Contributing

Thanks for helping improve **cron-describe**!

## Dev setup

```bash
pip install -e ".[dev]"
pytest -q                    # fully offline; deterministic (no wall clock in core)
```

## Where things live

- **Parser, matcher, next-run, describer** -> `cron_describe/core.py`
- **CLI (`describe` / `next` / `check` / `version`)** -> `cron_describe/cli.py`

Keep it **dependency-free** (datetime + argparse).

## Design rules

- **Core stays deterministic.** `next_runs` takes an explicit reference time — never call
  `datetime.now()` inside `core.py` (only the CLI may, as a convenience default).
- Match the **standard cron** semantics, especially the day-of-month / day-of-week OR rule.
- New syntax support (e.g. `@daily` aliases) comes with parse + match + describe tests.

## Reporting issues

Use the issue templates. For anything security-sensitive, see [SECURITY.md](SECURITY.md).
