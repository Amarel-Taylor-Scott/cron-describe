"""Parse standard 5-field cron expressions: describe them and compute next runs.

Field order (Vixie/POSIX 5-field cron):

    ┌─ minute (0-59)
    │ ┌─ hour (0-23)
    │ │ ┌─ day of month (1-31)
    │ │ │ ┌─ month (1-12 or JAN-DEC)
    │ │ │ │ ┌─ day of week (0-6, 0=Sunday, or SUN-SAT; 7 also = Sunday)
    * * * * *

Supported per field: ``*``, lists (``1,2,3``), ranges (``1-5``), steps (``*/15``,
``0-30/10``), and names for month/day-of-week. Day-of-month and day-of-week follow
the standard cron rule: if **both** are restricted, a day matches when **either**
matches; otherwise they combine with the rest as an AND.

Everything is pure-stdlib and deterministic — ``next_runs`` takes an explicit
reference time, so results never depend on the wall clock.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

_MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun",
     "jul", "aug", "sep", "oct", "nov", "dec"], start=1)}
_DOWS = {d: i for i, d in enumerate(
    ["sun", "mon", "tue", "wed", "thu", "fri", "sat"], start=0)}

_DOW_NAMES = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
_MONTH_NAMES = ["", "January", "February", "March", "April", "May", "June",
                "July", "August", "September", "October", "November", "December"]

_MAX_SEARCH_MINUTES = 4 * 366 * 24 * 60   # ~4 years; covers Feb-29 schedules


def _lookup(token: str, names: dict[str, int]) -> str:
    t = token.strip().lower()
    return str(names[t]) if t in names else token.strip()


def parse_field(expr: str, lo: int, hi: int,
                names: dict[str, int] | None = None) -> set[int]:
    """Expand one cron field into the explicit set of integers it matches."""
    result: set[int] = set()
    for part in expr.split(","):
        part = part.strip()
        if not part:
            raise ValueError(f"empty term in field {expr!r}")
        step = 1
        if "/" in part:
            base, step_s = part.split("/", 1)
            step = int(step_s)
            if step <= 0:
                raise ValueError(f"step must be positive in {part!r}")
        else:
            base = part

        if base == "*":
            start, end = lo, hi
        elif "-" in base:
            a, b = base.split("-", 1)
            if names:
                a, b = _lookup(a, names), _lookup(b, names)
            start, end = int(a), int(b)
        else:
            v = _lookup(base, names) if names else base
            start = int(v)
            end = start if step == 1 else hi   # `n/step` means n, n+step, ... hi

        if start < lo or end > hi or start > end:
            raise ValueError(f"value out of range [{lo},{hi}] in {part!r}")
        result.update(range(start, end + 1, step))
    return result


@dataclass
class CronExpression:
    minutes: set[int]
    hours: set[int]
    doms: set[int]
    months: set[int]
    dows: set[int]
    raw: str

    @classmethod
    def parse(cls, expr: str) -> "CronExpression":
        fields = expr.split()
        if len(fields) != 5:
            raise ValueError(f"expected 5 cron fields, got {len(fields)}: {expr!r}")
        m, h, dom, mon, dow = fields
        dows = parse_field(dow, 0, 7, _DOWS)
        dows = {0 if d == 7 else d for d in dows}    # 7 -> 0 (Sunday)
        return cls(
            minutes=parse_field(m, 0, 59),
            hours=parse_field(h, 0, 23),
            doms=parse_field(dom, 1, 31),
            months=parse_field(mon, 1, 12, _MONTHS),
            dows=dows,
            raw=expr.strip(),
        )

    # -- matching ---------------------------------------------------------
    @property
    def _dom_restricted(self) -> bool:
        return self.doms != set(range(1, 32))

    @property
    def _dow_restricted(self) -> bool:
        return self.dows != set(range(0, 7))

    def _day_matches(self, dt: datetime) -> bool:
        cron_dow = (dt.weekday() + 1) % 7        # Python Mon=0 -> cron Sun=0
        dom_ok = dt.day in self.doms
        dow_ok = cron_dow in self.dows
        if self._dom_restricted and self._dow_restricted:
            return dom_ok or dow_ok
        if self._dom_restricted:
            return dom_ok
        if self._dow_restricted:
            return dow_ok
        return True

    def matches(self, dt: datetime) -> bool:
        return (dt.minute in self.minutes and dt.hour in self.hours
                and dt.month in self.months and self._day_matches(dt))

    def next_runs(self, after: datetime, count: int = 5) -> list[datetime]:
        """Return the next ``count`` run times strictly after ``after``."""
        cur = after.replace(second=0, microsecond=0) + timedelta(minutes=1)
        out: list[datetime] = []
        steps = 0
        while len(out) < count and steps < _MAX_SEARCH_MINUTES:
            if self.matches(cur):
                out.append(cur)
            cur += timedelta(minutes=1)
            steps += 1
        return out

    # -- description ------------------------------------------------------
    def describe(self) -> str:
        return describe(self)


def _full(s: set[int], lo: int, hi: int) -> bool:
    return s == set(range(lo, hi + 1))


def _is_step(s: set[int], lo: int, hi: int) -> int | None:
    vals = sorted(s)
    if len(vals) < 2 or vals[0] != lo:
        return None
    step = vals[1] - vals[0]
    expected = list(range(lo, hi + 1, step))
    return step if vals == expected else None


def _describe_time(minutes: set[int], hours: set[int]) -> str:
    every_min = _full(minutes, 0, 59)
    every_hr = _full(hours, 0, 23)
    if every_min and every_hr:
        return "Every minute"
    step = _is_step(minutes, 0, 59)
    if step and every_hr:
        return f"Every {step} minutes"
    if len(minutes) == 1 and len(hours) == 1:
        return f"At {next(iter(hours)):02d}:{next(iter(minutes)):02d}"
    if len(minutes) == 1 and every_hr:
        return f"At {next(iter(minutes))} minutes past every hour"
    if len(minutes) == 1 and len(hours) > 1:
        hrs = ", ".join(f"{h:02d}:{next(iter(minutes)):02d}" for h in sorted(hours))
        return f"At {hrs}"
    mins = ", ".join(str(m) for m in sorted(minutes))
    hrs = ", ".join(str(h) for h in sorted(hours))
    return f"At minute(s) {mins} of hour(s) {hrs}"


def _describe_dow(dows: set[int]) -> str:
    s = sorted(dows)
    if s == [1, 2, 3, 4, 5]:
        return "Monday through Friday"
    if s == [0, 6]:
        return "weekends"
    names = [_DOW_NAMES[d] for d in s]
    if len(names) == 1:
        return f"on {names[0]}"
    return "on " + ", ".join(names)


def describe(expr: CronExpression) -> str:
    parts = [_describe_time(expr.minutes, expr.hours)]

    if expr._dow_restricted:
        parts.append(_describe_dow(expr.dows))

    if expr._dom_restricted:
        days = ", ".join(str(d) for d in sorted(expr.doms))
        joiner = "or on day-of-month" if expr._dow_restricted else "on day-of-month"
        parts.append(f"{joiner} {days}")

    if not _full(expr.months, 1, 12):
        months = ", ".join(_MONTH_NAMES[m] for m in sorted(expr.months))
        parts.append(f"in {months}")

    return ", ".join(parts) + "."
