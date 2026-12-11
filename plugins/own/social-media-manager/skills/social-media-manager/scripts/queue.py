"""Social media queue helper: keeps calendar.csv valid.

Usage:
  python queue.py init                      create the content folder
  python queue.py add --date 2026-12-15 --owner silov --platform linkedin \
      --slug 2026-12-15_pv-demo [--time 09:00] [--account silov-company-page] \
      [--pillar "product in use"] [--status idea] [--notes "..."]
  python queue.py set <slug> <platform> [--status approved] [--link URL] \
      [--date ...] [--time ...] [--notes ...]
  python queue.py status [--all]            table of upcoming / open posts

The content folder is --home, else $SOCIAL_MEDIA_HOME, else ./social-media.
"""
import argparse
import csv
import datetime as dt
import os
import sys
from pathlib import Path

COLUMNS = ["date", "time", "owner", "platform", "account", "slug", "pillar",
           "status", "approved_on", "link", "notes"]
OWNERS = {"silov", "personal"}
PLATFORMS = {"linkedin", "x", "instagram", "reddit", "youtube-shorts"}
STATUSES = ["idea", "draft", "approved", "posted", "dropped"]


def home(args) -> Path:
    return Path(args.home or os.environ.get("SOCIAL_MEDIA_HOME") or "social-media")


def read_rows(cal: Path):
    if not cal.exists():
        sys.exit(f"No calendar at {cal}. Run: python queue.py init")
    with cal.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_rows(cal: Path, rows):
    rows.sort(key=lambda r: (r["date"], r["time"], r["platform"]))
    tmp = cal.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    tmp.replace(cal)


def check_date(s):
    if s:
        dt.date.fromisoformat(s)
    return s


def cmd_init(args):
    h = home(args)
    (h / "posts").mkdir(parents=True, exist_ok=True)
    cal = h / "calendar.csv"
    if not cal.exists():
        write_rows(cal, [])
    ideas = h / "ideas.md"
    if not ideas.exists():
        ideas.write_text("# Ideas (newest first)\n\n", encoding="utf-8")
    print(f"Content folder ready: {h.resolve()}")


def cmd_add(args):
    cal = home(args) / "calendar.csv"
    rows = read_rows(cal)
    if args.owner not in OWNERS:
        sys.exit(f"owner must be one of {sorted(OWNERS)}")
    if args.platform not in PLATFORMS:
        sys.exit(f"platform must be one of {sorted(PLATFORMS)}")
    if args.status not in ("idea", "draft"):
        sys.exit("new rows start as idea or draft; approval happens with 'set' after the user's yes")
    check_date(args.date)
    if any(r["slug"] == args.slug and r["platform"] == args.platform for r in rows):
        sys.exit(f"{args.slug} / {args.platform} already exists; use 'set' to change it")
    rows.append({
        "date": args.date, "time": args.time or "", "owner": args.owner,
        "platform": args.platform, "account": args.account or "",
        "slug": args.slug, "pillar": args.pillar or "", "status": args.status,
        "approved_on": "", "link": "", "notes": args.notes or "",
    })
    (home(args) / "posts" / args.slug).mkdir(parents=True, exist_ok=True)
    write_rows(cal, rows)
    print(f"Added {args.slug} / {args.platform} ({args.status})")


def cmd_set(args):
    cal = home(args) / "calendar.csv"
    rows = read_rows(cal)
    match = [r for r in rows if r["slug"] == args.slug and r["platform"] == args.platform]
    if not match:
        sys.exit(f"No row {args.slug} / {args.platform}")
    r = match[0]
    if args.status:
        if args.status not in STATUSES:
            sys.exit(f"status must be one of {STATUSES}")
        if args.status == "posted" and r["status"] != "approved":
            sys.exit("Refused: only an approved post can be marked posted.")
        r["status"] = args.status
        if args.status == "approved":
            r["approved_on"] = dt.date.today().isoformat()
        elif args.status in ("idea", "draft"):
            r["approved_on"] = ""  # an edited post needs a fresh yes
    for key in ("date", "time", "account", "pillar", "link", "notes"):
        val = getattr(args, key)
        if val is not None:
            r[key] = check_date(val) if key == "date" else val
    write_rows(cal, rows)
    print(f"{args.slug} / {args.platform}: {r['status']}")


def cmd_status(args):
    rows = read_rows(home(args) / "calendar.csv")
    if not args.all:
        rows = [r for r in rows if r["status"] not in ("posted", "dropped")]
    if not rows:
        print("Nothing open in the queue.")
        return
    cols = ["date", "time", "owner", "platform", "account", "slug", "status"]
    widths = {c: max(len(c), *(len(r[c]) for r in rows)) for c in cols}
    print(" | ".join(c.ljust(widths[c]) for c in cols))
    print("-+-".join("-" * widths[c] for c in cols))
    for r in rows:
        print(" | ".join(r[c].ljust(widths[c]) for c in cols))
    open_ = sum(r["status"] not in ("posted", "dropped") for r in rows)
    waiting = sum(r["status"] == "draft" for r in rows)
    approved = sum(r["status"] == "approved" for r in rows)
    print(f"\n{open_} open: {waiting} drafts waiting for approval, {approved} approved and not yet posted")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--home")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    a = sub.add_parser("add")
    for k in ("date", "owner", "platform", "slug"):
        a.add_argument(f"--{k}", required=True)
    for k in ("time", "account", "pillar", "notes"):
        a.add_argument(f"--{k}")
    a.add_argument("--status", default="idea")
    s = sub.add_parser("set")
    s.add_argument("slug")
    s.add_argument("platform")
    for k in ("status", "date", "time", "account", "pillar", "link", "notes"):
        s.add_argument(f"--{k}")
    st = sub.add_parser("status")
    st.add_argument("--all", action="store_true")
    # allow --home after the subcommand too
    for sp in (sub.choices.values()):
        sp.add_argument("--home", default=argparse.SUPPRESS)
    args = p.parse_args()
    {"init": cmd_init, "add": cmd_add, "set": cmd_set, "status": cmd_status}[args.cmd](args)


if __name__ == "__main__":
    main()
