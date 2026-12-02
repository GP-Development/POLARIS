"""Every TODO says who does the work: AI only, Human required, or Both.

Process-integrity control (docs/security/controls.md). Work that needs a secret, a host,
an account or the owner's judgement must never look like work an AI session can pick up
alone. This test reads every `docs/todo/T-*.md` and fails when a TODO:

- has no `## Who does it` section;
- does not start that section with exactly one of the three allowed values;
- says **Both** without naming what the owner does (and what Claude Code does);
- lists an absolute path in `produces`.

An empty `docs/todo/` is a failure, not a pass: a check over nothing proves nothing.

Standard-library unittest; fictional fixtures only.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TODO_DIR = REPO / "docs" / "todo"

ALLOWED = ("**AI only**", "**Human required**", "**Both**")
SECTION = "## Who does it"
OWNER_LINE = re.compile(r"^- Owner: \S", re.MULTILINE)
CLAUDE_LINE = re.compile(r"^- Claude Code: \S", re.MULTILINE)
DRIVE_PATH = re.compile(r"^[A-Za-z]:")


def _section(body: str, heading: str) -> str | None:
    """Text under `heading` up to the next `## ` heading, or None if it is missing."""
    lines = body.split("\n")
    try:
        start = next(i for i, line in enumerate(lines) if line.rstrip() == heading)
    except StopIteration:
        return None
    out: list[str] = []
    for line in lines[start + 1 :]:
        if line.startswith("## "):
            break
        out.append(line)
    return "\n".join(out)


def _produces(text: str) -> list[str]:
    """The `produces` list from the front matter (flow list, as docsync writes it)."""
    if not text.startswith("---\n"):
        return []
    front = text.split("\n---\n", 1)[0]
    match = re.search(r"^produces:\s*\[(.*)\]\s*$", front, re.MULTILINE)
    if not match or not match.group(1).strip():
        return []
    return [item.strip().strip("\"'") for item in match.group(1).split(",")]


def is_absolute(path: str) -> bool:
    return path.startswith(("/", "~", "\\")) or bool(DRIVE_PATH.match(path))


def check_todo(text: str) -> list[str]:
    """Return every problem found in one TODO file's text; empty means it passes."""
    problems: list[str] = []
    section = _section(text, SECTION)
    if section is None:
        problems.append(f"missing '{SECTION}' section")
    else:
        first = next((line.strip() for line in section.split("\n") if line.strip()), "")
        if first not in ALLOWED:
            problems.append(
                f"first line of '{SECTION}' is {first!r}, not one of {ALLOWED}"
            )
        elif first == "**Both**":
            if not OWNER_LINE.search(section):
                problems.append(
                    "**Both** but no '- Owner: ...' line saying what the owner does"
                )
            if not CLAUDE_LINE.search(section):
                problems.append("**Both** but no '- Claude Code: ...' line")
    for path in _produces(text):
        if is_absolute(path):
            problems.append(f"absolute path in produces: {path!r}")
    return problems


def _fixture(who: str, produces: str = "[docs/runbook.md]") -> str:
    return (
        "---\n"
        "id: T-001\n"
        'title: "Example"\n'
        "status: not_started\n"
        "priority: P2\n"
        f"produces: {produces}\n"
        "blocked_by: []\n"
        "updated: 2026-01-01\n"
        "roadmap: none\n"
        "---\n\n"
        "# T-001 — Example\n\n"
        "## Goal\n\nExample goal for example-repo.\n\n"
        f"{who}"
        "## Definition of done\n\n- [ ] Done.\n"
    )


class CheckerTest(unittest.TestCase):
    """The checker catches each failure it exists for (fictional fixtures)."""

    def test_valid_values_pass(self) -> None:
        for value in ("**AI only**", "**Human required**"):
            text = _fixture(f"## Who does it\n\n{value}\n\nA reason.\n\n")
            self.assertEqual(check_todo(text), [], value)

    def test_both_with_split_passes(self) -> None:
        who = (
            "## Who does it\n\n**Both**\n\nA reason.\n\n"
            "- Claude Code: writes the file.\n- Owner: applies it on example-host.\n\n"
        )
        self.assertEqual(check_todo(_fixture(who)), [])

    def test_missing_section_fails(self) -> None:
        self.assertIn(f"missing '{SECTION}' section", check_todo(_fixture("")))

    def test_wrong_value_fails(self) -> None:
        for value in ("AI only", "**Human**", "**both**", "**AI only** maybe", ""):
            text = _fixture(f"## Who does it\n\n{value}\n\nreason\n\n")
            self.assertTrue(check_todo(text), repr(value))

    def test_both_without_owner_fails(self) -> None:
        who = "## Who does it\n\n**Both**\n\nA reason.\n\n- Claude Code: writes it.\n\n"
        self.assertTrue(any("Owner" in p for p in check_todo(_fixture(who))))

    def test_owner_line_outside_the_section_does_not_count(self) -> None:
        who = "## Who does it\n\n**Both**\n\n- Claude Code: writes it.\n\n"
        text = _fixture(who) + "\n## Notes\n\n- Owner: applies it.\n"
        self.assertTrue(any("Owner" in p for p in check_todo(text)))

    def test_absolute_produces_fails(self) -> None:
        who = "## Who does it\n\n**AI only**\n\nreason\n\n"
        for bad in ("/etc/polaris/config.toml", "~/x.md", "C:\\x.md", "\\\\share\\x"):
            text = _fixture(who, f"[docs/runbook.md, {bad}]")
            self.assertTrue(any("absolute" in p for p in check_todo(text)), bad)

    def test_relative_produces_pass(self) -> None:
        who = "## Who does it\n\n**AI only**\n\nreason\n\n"
        text = _fixture(
            who, "[deploy/system/systemd/polaris-job@.service, docs/runbook.md]"
        )
        self.assertEqual(check_todo(text), [])


class RepoTodosTest(unittest.TestCase):
    """The real TODOs in docs/todo/ all pass the checker."""

    def test_there_is_at_least_one_todo(self) -> None:
        self.assertTrue(
            sorted(TODO_DIR.glob("T-*.md")),
            "no TODOs found: an empty check proves nothing",
        )

    def test_every_todo_says_who_does_it(self) -> None:
        failures: list[str] = []
        for path in sorted(TODO_DIR.glob("T-*.md")):
            for problem in check_todo(path.read_text(encoding="utf-8")):
                failures.append(f"{path.relative_to(REPO)}: {problem}")
        self.assertEqual(failures, [], "\n" + "\n".join(failures))


if __name__ == "__main__":
    unittest.main()
