# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-06-23

### Added
- `cron-describe describe` — plain-English description of a 5-field cron expression
  (`*`, lists, ranges, steps, month/day names).
- `cron-describe next` — next N run times from a reference instant (default: now;
  `--after` for a fixed reference), with the standard day-of-month / day-of-week OR rule.
- `cron-describe check` — validate an expression (exit 0/1).
- Library API: `CronExpression` (`parse`, `matches`, `next_runs`, `describe`) and
  `parse_field`.
- Pure-standard-library implementation (datetime + argparse), deterministic core, offline
  test suite, and CI on Python 3.10–3.12.

[0.1.0]: https://github.com/Amarel-Taylor-Scott/cron-describe/releases/tag/v0.1.0
