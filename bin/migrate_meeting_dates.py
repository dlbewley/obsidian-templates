#!/usr/bin/env python3
"""Rewrite meeting-note `date:` frontmatter to ISO 8601 datetime form.

Older meeting notes store the meeting time as ``date: 2026-12-15 13:00``.
Dataview only recognises ISO 8601 (``2026-12-15T13:00``) as a date, so
functions like ``dateformat(date, "HH:mm")`` fail on the space-separated
form. Obsidian's "Date & time" property type also stores the ``T`` form.

The script only touches a ``date:`` line inside the leading YAML
frontmatter block, and only when it matches ``YYYY-MM-DD H:MM`` or
``YYYY-MM-DD HH:MM[:SS]`` (optionally quoted). Anything else is reported
for manual review and left unchanged; values that are already ISO
(``YYYY-MM-DD`` or ``YYYY-MM-DDTHH:MM``) are left as they are.

It runs as a dry run by default; pass ``--apply`` to write changes.

Usage:
    bin/migrate_meeting_dates.py [--apply] [MEETINGS_DIR]
"""

import argparse
import re
import sys
from pathlib import Path

LEGACY = re.compile(
    r"^date:[ \t]*(?P<q>['\"]?)"
    r"(?P<day>\d{4}-\d{2}-\d{2})[ \t]+(?P<h>\d{1,2}):(?P<m>\d{2})(?::\d{2})?"
    r"(?P=q)[ \t]*$"
)
ISO = re.compile(
    r"^date:[ \t]*(?P<q>['\"]?)\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2})?)?"
    r"(?P=q)[ \t]*$"
)
DATE_LINE = re.compile(r"^date:")


def migrate_text(text):
    """Return (new_text, status, detail).

    status is one of: changed, ok, missing, unrecognised.
    """
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip("\r\n") != "---":
        return text, "missing", "no frontmatter"
    for i in range(1, len(lines)):
        body = lines[i].rstrip("\r\n")
        if body == "---":
            break
        if not DATE_LINE.match(body):
            continue
        if ISO.match(body):
            return text, "ok", body
        m = LEGACY.match(body)
        if not m:
            return text, "unrecognised", body
        eol = lines[i][len(body):]
        new = "date: {}T{:02d}:{}".format(m["day"], int(m["h"]), m["m"])
        lines[i] = new + eol
        return "".join(lines), "changed", "{} -> {}".format(body, new)
    return text, "missing", "no date: property"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("meetings_dir", nargs="?", default="Meetings")
    parser.add_argument(
        "--apply", action="store_true", help="write changes (default: dry run)"
    )
    args = parser.parse_args()

    root = Path(args.meetings_dir)
    if not root.is_dir():
        sys.exit("not a directory: {}".format(root))

    counts = {"changed": 0, "ok": 0, "missing": 0, "unrecognised": 0}
    for path in sorted(root.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        new_text, status, detail = migrate_text(text)
        counts[status] += 1
        if status == "changed":
            if args.apply:
                path.write_text(new_text, encoding="utf-8")
            print("changed  {}: {}".format(path, detail))
        elif status == "unrecognised":
            print("REVIEW   {}: {}".format(path, detail))

    mode = "applied" if args.apply else "dry run"
    print(
        "\n{}: {changed} changed, {ok} already ISO date/datetime, "
        "{unrecognised} need review, {missing} without date".format(
            mode, **counts
        )
    )
    if not args.apply and counts["changed"]:
        print("re-run with --apply to write changes")


if __name__ == "__main__":
    main()
