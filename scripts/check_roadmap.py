#!/usr/bin/env python3
"""Check docs/plan/roadmap.md: staleness line and evidence for every ticked box.

Rules (see docs/adr/0001-roadmap-checkbox-evidence.md):

1. The roadmap carries ``Last reconciled with private plan: YYYY-MM-DD``. Missing,
   malformed or future-dated fails. Older than 30 days only warns.
2. Every ticked box (``- [x]``) ends with at least one marker:
   ``(test: tests/<path>[::name])`` machine-checked, or ``(human: <what was checked>)``
   for things only the owner can verify.
3. A ``test:`` path must be relative, free of ``..``, under ``tests/``, resolve inside
   the repo (symlinks included) and be an existing file. ``::name`` must be a ``def`` or
   ``class`` in that file, found by text search.

Security: this script only reads text. It never imports, runs or evaluates anything the
roadmap points at, and its messages carry line numbers and the marker text from the
roadmap, never the contents of any other file. Standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from collections.abc import Sequence
from pathlib import Path, PurePosixPath

STALE_AFTER_DAYS = 30

_DATE_LINE = re.compile(
    r"^Last reconciled with private plan:\s*(\S+)\s*$", re.MULTILINE
)
_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_TICKED = re.compile(r"^\s*[-*]\s+\[[xX]\]\s")
_MARKER = re.compile(r"\((test|human):\s*(.*?)\)")
_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _check_date(text: str, today: dt.date) -> tuple[list[str], list[str]]:
    match = _DATE_LINE.search(text)
    if match is None:
        return (["missing line 'Last reconciled with private plan: YYYY-MM-DD'"], [])
    raw = match.group(1)
    line = text.count("\n", 0, match.start()) + 1
    if not _ISO_DATE.match(raw):
        return ([f"line {line}: reconciled date '{raw}' is not YYYY-MM-DD"], [])
    try:
        when = dt.date.fromisoformat(raw)
    except ValueError:
        return ([f"line {line}: reconciled date '{raw}' is not a real date"], [])
    if when > today:
        return ([f"line {line}: reconciled date {raw} is in the future"], [])
    age = (today - when).days
    if age > STALE_AFTER_DAYS:
        return (
            [],
            [
                f"line {line}: roadmap last reconciled {age} days ago; sync it with the private plan"
            ],
        )
    return ([], [])


def _check_test_marker(value: str, root: Path, line: int) -> str | None:
    """Return an error message, or None when the marker is valid."""
    path_part, sep, name = value.partition("::")
    path_part = path_part.strip()
    name = name.strip()
    where = f"line {line}: (test: {value})"

    if (
        not path_part
        or "\\" in path_part
        or path_part.startswith("/")
        or re.match(r"^[A-Za-z]:", path_part)
    ):
        return f"{where} path must be a relative POSIX path"
    parts = PurePosixPath(path_part).parts
    if ".." in parts or "." in parts:
        return f"{where} path must not contain '.' or '..'"
    if len(parts) < 2 or parts[0] != "tests":
        return f"{where} path must be a file under tests/"

    root_resolved = root.resolve()
    target = (root / path_part).resolve()
    if not target.is_relative_to(root_resolved):
        return f"{where} resolves outside the repository"
    if not target.is_file():
        return f"{where} file does not exist"

    if sep:
        if not _IDENT.match(name):
            return f"{where} '{name}' is not a valid Python name"
        source = target.read_text(encoding="utf-8", errors="replace")
        if (
            re.search(
                rf"^\s*(?:async\s+def|def|class)\s+{re.escape(name)}\b",
                source,
                re.MULTILINE,
            )
            is None
        ):
            return f"{where} no def or class named '{name}' in that file"
    return None


def check(text: str, root: Path, today: dt.date) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for the roadmap text."""
    errors, warnings = _check_date(text, today)
    for number, line in enumerate(text.splitlines(), start=1):
        if _TICKED.match(line) is None:
            continue
        markers = _MARKER.findall(line)
        if not markers:
            errors.append(
                f"line {number}: ticked box has no (test: ...) or (human: ...) marker"
            )
            continue
        for kind, value in markers:
            value = value.strip()
            if kind == "human":
                if not value:
                    errors.append(f"line {number}: (human: ) marker is empty")
                continue
            problem = _check_test_marker(value, root, number)
            if problem is not None:
                errors.append(problem)
    return errors, warnings


def main(argv: Sequence[str] | None = None) -> int:
    default_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0] if __doc__ else None
    )
    parser.add_argument("--repo-root", type=Path, default=default_root)
    parser.add_argument("--roadmap", type=Path, default=None)
    args = parser.parse_args(argv)

    root: Path = args.repo_root
    roadmap: Path = args.roadmap or root / "docs" / "plan" / "roadmap.md"
    try:
        text = roadmap.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"check_roadmap: cannot read roadmap: {exc.strerror}", file=sys.stderr)
        return 1

    errors, warnings = check(text, root, dt.datetime.now(tz=dt.UTC).date())
    for message in warnings:
        print(f"check_roadmap: warning: {message}", file=sys.stderr)
    for message in errors:
        print(f"check_roadmap: error: {message}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
