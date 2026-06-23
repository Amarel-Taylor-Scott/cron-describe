## What does this PR do?

<!-- New cron syntax? describe phrasing? next-run fix? -->

## Checklist

- [ ] Tests added/updated and `pytest -q` passes (offline)
- [ ] `python -m compileall cron_describe` is clean
- [ ] Core stays deterministic (no `datetime.now()` in core.py)
- [ ] Standard cron semantics preserved (incl. the DOM/DOW OR rule)
