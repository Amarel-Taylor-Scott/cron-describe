"""cron-describe CLI — explain a cron expression and list its next runs."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime

from .__version__ import __version__
from .core import CronExpression


def _parse(expr: str) -> CronExpression:
    return CronExpression.parse(expr)


def cmd_describe(args: argparse.Namespace) -> int:
    try:
        cron = _parse(args.expression)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(cron.describe())
    return 0


def cmd_next(args: argparse.Namespace) -> int:
    try:
        cron = _parse(args.expression)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.after:
        try:
            after = datetime.fromisoformat(args.after)
        except ValueError as exc:
            print(f"error: invalid --after datetime: {exc}", file=sys.stderr)
            return 1
    else:
        after = datetime.now().replace(second=0, microsecond=0)
    runs = cron.next_runs(after, count=args.count)
    if not runs:
        print("no upcoming runs found within the search window", file=sys.stderr)
        return 1
    for dt in runs:
        print(dt.strftime(args.format))
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    try:
        _parse(args.expression)
    except ValueError as exc:
        print(f"invalid: {exc}", file=sys.stderr)
        return 1
    print("valid")
    return 0


def cmd_version(_: argparse.Namespace) -> int:
    print(f"cron-describe {__version__}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="cron-describe",
        description="Describe a 5-field cron expression in plain English and list its next runs.",
    )
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command")

    pd = sub.add_parser("describe", help="Explain a cron expression in English")
    pd.add_argument("expression", help="A 5-field cron expression, e.g. '30 9 * * 1-5'")
    pd.set_defaults(func=cmd_describe)

    pn = sub.add_parser("next", help="List the next N run times")
    pn.add_argument("expression")
    pn.add_argument("-n", "--count", type=int, default=5, help="How many runs (default 5)")
    pn.add_argument("--after", default="", help="Reference time (ISO 8601); default = now")
    pn.add_argument("--format", default="%Y-%m-%d %H:%M %a", help="strftime output format")
    pn.set_defaults(func=cmd_next)

    pc = sub.add_parser("check", help="Validate a cron expression (exit 0/1)")
    pc.add_argument("expression")
    pc.set_defaults(func=cmd_check)

    sub.add_parser("version", help="Print version").set_defaults(func=cmd_version)
    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not getattr(args, "command", None):
        parser.print_help()
        sys.exit(0)
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
