#!/usr/bin/env python3
"""Look for the words of your private denylist in everything a git repo has ever held.

Run it on your own computer (docs/runbook.md, "Public repository checklist"; ADR 0032).
It reads a mirror clone and, if you give them, files of GitHub text you downloaded.

It looks in every object of the clone, not only the current files: old file versions,
file and folder names, commit and tag messages, author names, branch and tag names, and
closed pull requests. A match ignores upper and lower case.

Security (S12):
- The denylist never leaves the computer. This script opens no network connection.
- It prints counts and places only: never a denylist entry, a matching line, or a path
  that holds a match. It names an entry by its line number in your file.
- It fails closed. It first plants a random word in a throwaway repo and must find it in
  every kind of place. A missing denylist, a partial clone or a git error is exit code 2,
  never "clean".

Exit code: 0 nothing found, 1 something found, 2 the scan could not be done.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import secrets
import subprocess
import sys
import tempfile
from collections import defaultdict
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path

CONTENT = "file content"
FILE_NAME = "file name"
MESSAGE = "commit or tag message"
PERSON = "author or committer"
REF_NAME = "branch or tag name"
GITHUB = "GitHub text"
GIT_KINDS = (CONTENT, FILE_NAME, MESSAGE, PERSON, REF_NAME)

GITHUB_PAGE = 100  # items per page in the runbook's download command
MAX_PLACES = 20  # places printed per finding; the count is always complete


class ScanError(Exception):
    """The scan is not trustworthy. The message never holds data from the repo."""


@dataclass(frozen=True)
class Term:
    line: int
    text: str  # lower case


@dataclass
class Report:
    commits: int = 0
    blobs: int = 0
    github_items: int = 0
    found: dict[tuple[str, int], list[str]] = field(
        default_factory=lambda: defaultdict(list)
    )


class Matcher:
    def __init__(self, terms: Sequence[Term]) -> None:
        self.terms = terms

    def hits(self, data: bytes) -> list[Term]:
        # NUL bytes are dropped so that plain words in UTF-16 text match too.
        text = data.replace(b"\0", b"").decode("utf-8", "replace").lower()
        return [t for t in self.terms if t.text in text]

    def record(self, report: Report, kind: str, data: bytes, place: str) -> None:
        for term in self.hits(data):
            report.found[(kind, term.line)].append(place)

    def show_path(self, path: bytes) -> str:
        if self.hits(path):
            return "(path hidden: it holds a denylisted word)"
        return ascii(path.decode("utf-8", "replace"))[1:-1]


def _git_env() -> dict[str, str]:
    """No inherited GIT_* setting may point git elsewhere or change what it shows."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"  # Git for Windows maps this name too
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_NO_REPLACE_OBJECTS"] = "1"  # a replace ref could hide an object
    env["GIT_NO_LAZY_FETCH"] = "1"  # never fetch: no network
    return env


def _git(repo: Path, *args: str, stdin: bytes = b"") -> bytes:
    try:
        done = subprocess.run(
            ["git", f"--git-dir={repo}", *args],
            input=stdin,
            capture_output=True,
            check=False,
            env=_git_env(),
        )
    except OSError as exc:
        raise ScanError("could not run git: is it installed?") from exc
    if done.returncode != 0:
        # git's own message can hold a branch or file name, so it is not repeated.
        raise ScanError(f"'git {args[0]}' failed; is --repo a complete mirror clone?")
    return done.stdout


def _objects(repo: Path) -> Iterator[tuple[str, str, bytes]]:
    """Every object in the clone as (id, type, content)."""
    command = ["cat-file", "--batch-all-objects", "--unordered", "--batch"]
    with tempfile.TemporaryFile() as errors:
        proc = subprocess.Popen(
            ["git", f"--git-dir={repo}", *command],
            stdout=subprocess.PIPE,
            stderr=errors,
            env=_git_env(),
        )
        assert proc.stdout is not None
        with proc.stdout as out:
            while header := out.readline():
                parts = header.decode("ascii", "replace").split()
                if len(parts) != 3 or not parts[2].isdigit():
                    proc.kill()
                    raise ScanError("git could not read an object")
                size = int(parts[2])
                data = out.read(size)
                if len(data) != size or out.read(1) != b"\n":
                    raise ScanError("git stopped in the middle of an object")
                yield parts[0], parts[1], data
        if proc.wait() != 0:
            raise ScanError("'git cat-file' failed")


def _tree_names(data: bytes, id_bytes: int) -> Iterator[bytes]:
    """The names in a raw tree object: b'<mode> <name>\\0<binary id>', repeated."""
    pos = 0
    while pos < len(data):
        end = data.index(b"\0", pos)
        yield data[pos:end].split(b" ", 1)[1]
        pos = end + 1 + id_bytes


def scan_git(repo: Path, matcher: Matcher) -> Report:
    report = Report()
    if _git(repo, "rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ScanError("the clone is shallow, so old commits are missing")

    refs = _git(repo, "for-each-ref", "--format=%(objectname:short) %(refname)")
    ref_lines = refs.splitlines()
    if not any(line.split(b" ", 1)[1].startswith(b"refs/pull/") for line in ref_lines):
        raise ScanError(
            "the clone has no pull requests; make it with 'git clone --mirror'"
        )
    for line in ref_lines:
        short, name = line.split(b" ", 1)
        matcher.record(report, REF_NAME, name, f"points at {short.decode('ascii')}")

    # Also proves that no object is missing: rev-list fails if one is.
    paths: dict[str, bytes] = {}
    for line in _git(repo, "rev-list", "--all", "--objects").splitlines():
        oid, _, path = line.partition(b" ")
        paths[oid.decode("ascii")] = path
    # A word with a slash in it can span several folder names.
    for path in set(paths.values()):
        matcher.record(report, FILE_NAME, path, matcher.show_path(path))

    for object_id, kind, data in _objects(repo):
        short_id = object_id[:12]
        if kind == "blob":
            report.blobs += 1
            place = f"{matcher.show_path(paths.get(object_id, b''))} (blob {short_id})"
            matcher.record(report, CONTENT, data, place)
        elif kind == "tree":
            for name in _tree_names(data, len(object_id) // 2):
                matcher.record(report, FILE_NAME, name, f"in folder object {short_id}")
        else:
            report.commits += kind == "commit"
            head, _, message = data.partition(b"\n\n")
            people = [
                row
                for row in head.splitlines()
                if row.startswith((b"author ", b"committer ", b"tagger "))
            ]
            rest = [row for row in head.splitlines() if row not in people]
            place = f"{kind} {short_id}"
            matcher.record(report, PERSON, b"\n".join(people), place)
            matcher.record(report, MESSAGE, b"\n".join([*rest, message]), place)
    if report.commits == 0:
        raise ScanError("the clone has no commits")
    return report


def scan_github(files: Sequence[Path], matcher: Matcher, report: Report) -> None:
    """Titles and bodies from saved GitHub API pages. Other fields are GitHub's own."""
    for number, file in enumerate(files, start=1):
        try:
            items = json.loads(file.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as exc:
            raise ScanError(f"GitHub file {number} is missing or is not JSON") from exc
        if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
            raise ScanError(f"GitHub file {number} is not a list: an API error page?")
        if len(items) >= GITHUB_PAGE and number == len(files):
            raise ScanError(
                "the last GitHub file is a full page: download the next page"
            )
        for item in items:
            report.github_items += 1
            text = "\n".join(str(item.get(key) or "") for key in ("title", "body"))
            label = f"#{item['number']}" if "number" in item else f"id {item.get('id')}"
            matcher.record(report, GITHUB, text.encode(), f"file {number}, {label}")


def load_denylist(path: Path) -> list[Term]:
    try:
        raw = path.read_bytes()
        utf16 = raw.startswith((b"\xff\xfe", b"\xfe\xff"))
        text = raw.decode("utf-16" if utf16 else "utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        raise ScanError("the denylist is missing or is not a text file") from exc
    terms = [
        Term(number, line.strip().lower())
        for number, line in enumerate(text.splitlines(), start=1)
        if line.strip() and not line.strip().startswith("#")
    ]
    if not terms:
        raise ScanError("the denylist has no words in it")
    return terms


def self_test() -> None:
    """Plant a random word in every kind of place and require that each is found."""
    word = f"canary-{secrets.token_hex(8)}"
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "canary.git"
        _git(repo, "init", "-q", "--bare")
        blob = _git(repo, "hash-object", "-w", "--stdin", stdin=word.encode())
        entry = b"100644 blob " + blob.strip() + b"\t" + word.encode() + b"\n"
        tree = _git(repo, "mktree", stdin=entry).strip().decode("ascii")
        who = f"{word} <owner@example.com> 0 +0000"
        commit = f"tree {tree}\nauthor {who}\ncommitter {who}\n\n{word}\n"
        oid = _git(
            repo, "hash-object", "-t", "commit", "-w", "--stdin", stdin=commit.encode()
        )
        commit_id = oid.strip().decode("ascii")
        _git(repo, "update-ref", "refs/pull/1/head", commit_id)
        _git(repo, "update-ref", f"refs/heads/{word}", commit_id)
        found = {kind for kind, _ in scan_git(repo, Matcher([Term(1, word)])).found}
    if found != set(GIT_KINDS):
        raise ScanError("self-test failed: a planted word was not found")


def print_report(report: Report, terms: int, github_files: int) -> None:
    print(
        f"scan_history: read {report.commits} commit(s), {report.blobs} file version(s) "
        f"and {report.github_items} GitHub item(s) for {terms} denylist word(s)"
    )
    if not github_files:
        print("scan_history: pull request text was NOT read (no --github file)")
    for (kind, line), places in sorted(report.found.items()):
        unique = sorted(set(places))
        print(f"\nFOUND denylist line {line} in {kind}: {len(unique)} place(s)")
        for place in unique[:MAX_PLACES]:
            print(f"    {place}")
        if len(unique) > MAX_PLACES:
            print(f"    ... and {len(unique) - MAX_PLACES} more")
    if not report.found:
        print("scan_history: no denylisted word found")


def main(argv: Sequence[str] | None = None) -> int:
    default = os.environ.get("POLARIS_DENYLIST") or "~/.config/polaris/denylist.txt"
    parser = argparse.ArgumentParser(
        description="Search a repo's history for private words."
    )
    parser.add_argument(
        "--repo", type=Path, required=True, help="a 'git clone --mirror' folder"
    )
    parser.add_argument("--denylist", type=Path, default=Path(default).expanduser())
    parser.add_argument(
        "--github", type=Path, nargs="*", default=[], help="saved API pages"
    )
    args = parser.parse_args(argv)
    try:
        terms = load_denylist(args.denylist)
        self_test()
        print("scan_history: self-test passed (a planted word was found everywhere)")
        matcher = Matcher(terms)
        report = scan_git(args.repo.resolve(), matcher)
        scan_github(args.github, matcher, report)
    except ScanError as exc:
        print(f"scan_history: NOT scanned: {exc}", file=sys.stderr)
        return 2
    print_report(report, len(terms), len(args.github))
    return 1 if report.found else 0


if __name__ == "__main__":
    sys.exit(main())
