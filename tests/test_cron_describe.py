"""Offline tests for cron parsing, description, and next-run computation."""

from __future__ import annotations

from datetime import datetime

from cron_describe import CronExpression, parse_field


def test_parse_field_basic():
    assert parse_field("*", 0, 5) == {0, 1, 2, 3, 4, 5}
    assert parse_field("1,3,5", 0, 9) == {1, 3, 5}
    assert parse_field("2-4", 0, 9) == {2, 3, 4}
    assert parse_field("*/15", 0, 59) == {0, 15, 30, 45}
    assert parse_field("0-30/10", 0, 59) == {0, 10, 20, 30}


def test_parse_field_names():
    from cron_describe.core import _MONTHS, _DOWS
    assert parse_field("jan-mar", 1, 12, _MONTHS) == {1, 2, 3}
    assert parse_field("MON-FRI", 0, 6, _DOWS) == {1, 2, 3, 4, 5}


def test_parse_field_out_of_range():
    for bad in ["60", "5-2", "99"]:
        try:
            parse_field(bad, 0, 59)
            assert False, f"expected error for {bad}"
        except ValueError:
            pass


def test_field_count_validation():
    try:
        CronExpression.parse("* * * *")
        assert False
    except ValueError:
        pass


def test_matches_weekday_rule():
    # 30 9 * * 1-5  => 09:30 Mon-Fri
    c = CronExpression.parse("30 9 * * 1-5")
    assert c.matches(datetime(2026, 6, 22, 9, 30))      # Monday
    assert not c.matches(datetime(2026, 6, 20, 9, 30))  # Saturday
    assert not c.matches(datetime(2026, 6, 22, 9, 31))


def test_dom_or_dow_semantics():
    # both DOM and DOW restricted => OR
    c = CronExpression.parse("0 0 1 * 1")   # midnight on the 1st OR any Monday
    assert c.matches(datetime(2026, 7, 1, 0, 0))    # the 1st (a Wednesday)
    assert c.matches(datetime(2026, 6, 22, 0, 0))   # a Monday
    assert not c.matches(datetime(2026, 6, 23, 0, 0))  # Tue, not the 1st


def test_next_runs_every_15():
    c = CronExpression.parse("*/15 * * * *")
    after = datetime(2026, 1, 1, 10, 7)
    runs = c.next_runs(after, count=3)
    assert runs == [
        datetime(2026, 1, 1, 10, 15),
        datetime(2026, 1, 1, 10, 30),
        datetime(2026, 1, 1, 10, 45),
    ]


def test_next_runs_daily():
    c = CronExpression.parse("0 0 * * *")
    runs = c.next_runs(datetime(2026, 3, 10, 12, 0), count=2)
    assert runs == [datetime(2026, 3, 11, 0, 0), datetime(2026, 3, 12, 0, 0)]


def test_next_runs_strictly_after():
    c = CronExpression.parse("0 12 * * *")
    # exactly at a run time -> next is the following day, not the same instant
    runs = c.next_runs(datetime(2026, 5, 1, 12, 0), count=1)
    assert runs == [datetime(2026, 5, 2, 12, 0)]


def test_describe_common_expressions():
    assert CronExpression.parse("* * * * *").describe() == "Every minute."
    assert CronExpression.parse("*/15 * * * *").describe() == "Every 15 minutes."
    d = CronExpression.parse("30 9 * * 1-5").describe()
    assert "09:30" in d and "Monday through Friday" in d
    d2 = CronExpression.parse("0 0 1 1 *").describe()
    assert "00:00" in d2 and "January" in d2 and "day-of-month 1" in d2


def test_describe_weekend_and_hourly():
    assert "weekends" in CronExpression.parse("0 10 * * 0,6").describe()
    assert CronExpression.parse("5 * * * *").describe() == "At 5 minutes past every hour."
