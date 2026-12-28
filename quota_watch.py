#!/usr/bin/env python3
"""quota-watch: track free AI credits and their expiry dates.

Many AI platforms hand out free credits that quietly expire.
quota-watch keeps a small JSON ledger of grants and tells you
which ones are about to lapse, so you use them before they vanish.

Usage:
    python3 quota_watch.py add "Runta" 50 --unit USD --expires 2027-03-28
    python3 quota_watch.py list
    python3 quota_watch.py expiring --days 14
"""
import argparse
import json
import os
import sys
from datetime import date, datetime

DEFAULT_PATH = os.environ.get(
    "QUOTA_WATCH_FILE",
    os.path.join(os.path.expanduser("~"), ".quota-watch.json"),
)


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save(path, grants):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(grants, fh, ensure_ascii=False, indent=2)


def parse_date(text):
    return datetime.strptime(text, "%Y-%m-%d").date()


def days_left(grant, today=None):
    today = today or date.today()
    return (parse_date(grant["expires"]) - today).days


def cmd_add(args):
    grants = load(args.file)
    grants.append(
        {
            "name": args.name,
            "amount": args.amount,
            "unit": args.unit,
            "expires": args.expires,
            "note": args.note or "",
        }
    )
    save(args.file, grants)
    print(f"added {args.name}: {args.amount} {args.unit}, expires {args.expires}")


def cmd_list(args):
    grants = sorted(load(args.file), key=lambda g: g["expires"])
    if not grants:
        print("no grants yet")
        return
    for grant in grants:
        left = days_left(grant)
        flag = "EXPIRED" if left < 0 else f"{left}d left"
        print(
            f"{grant['name']:<20} {grant['amount']:>10} {grant['unit']:<8}"
            f" expires {grant['expires']} ({flag})"
        )


def cmd_expiring(args):
    today = date.today()
    soon = [
        g for g in load(args.file) if 0 <= days_left(g, today) <= args.days
    ]
    if not soon:
        print(f"nothing expires within {args.days} days")
        return
    for grant in sorted(soon, key=lambda g: g["expires"]):
        print(
            f"{grant['name']}: {grant['amount']} {grant['unit']}"
            f" expires {grant['expires']} ({days_left(grant, today)}d left)"
        )
    sys.exit(1)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", default=DEFAULT_PATH, help="ledger JSON path")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="record a credit grant")
    add.add_argument("name")
    add.add_argument("amount", type=float)
    add.add_argument("--unit", default="credits")
    add.add_argument("--expires", required=True, help="YYYY-MM-DD")
    add.add_argument("--note")
    add.set_defaults(func=cmd_add)

    lst = sub.add_parser("list", help="list all grants by expiry")
    lst.set_defaults(func=cmd_list)

    exp = sub.add_parser("expiring", help="grants expiring soon (exit 1 if any)")
    exp.add_argument("--days", type=int, default=14)
    exp.set_defaults(func=cmd_expiring)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
