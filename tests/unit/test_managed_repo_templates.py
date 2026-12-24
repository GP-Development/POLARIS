"""S6 and S12: the files POLARIS hands to managed repos (templates/managed-repo/).

CODEOWNERS asks for the owner's review when a change touches a path that judges or steers
the agent (ADR 0024). It only asks: nothing is blocked until a ruleset in the managed repo
requires code owner review.

The templates live in a public repo, so they name only a placeholder owner and are scanned
with the same generic identity patterns as the host files (S12). A real handle goes into
each managed repo's copy (T-067), never here.

Standard-library unittest; pytest collects it too.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from test_no_identifying_data import (
    ALLOWED_EMAIL,
    ALLOWED_IP,
    ANTHROPIC_TOKEN,
    EMAIL,
    IPV4,
    OCID,
    PHONE,
    PRIVATE_KEY_BLOCK,
    SSH_FINGERPRINT,
    SSH_PUBLIC_KEY,
)

REPO = Path(__file__).resolve().parents[2]
TEMPLATES = REPO / "templates"
CODEOWNERS = TEMPLATES / "managed-repo" / "CODEOWNERS"
PLACEHOLDER_OWNER = "@example-owner"

# Exact patterns, because a leading slash changes the meaning: `/.github/` is only the
# top-level folder, while `.claude/` and `CLAUDE.md` match at any depth.
REQUIRED_PATTERNS = (
    "/.github/",
    "/tests/acceptance/",
    "/benchmarks/",
    "CLAUDE.md",
    "/docs/polaris/",
    ".claude/",
    "/.mcp.json",
    "/.gitleaks.toml",
    "/.gitleaksignore",
)

# GitHub does not support these in CODEOWNERS, so a line using them protects nothing.
UNSUPPORTED = re.compile(r"^(!|\\#)|[\[\]]")


def _rules(text: str) -> list[list[str]]:
    """Each rule line split into [pattern, owner, ...]; comments and blanks dropped."""
    rules = [line.split("#", 1)[0].split() for line in text.splitlines()]
    return [rule for rule in rules if rule]


def _bad_owner_rules(text: str) -> list[str]:
    """Patterns not owned by exactly the placeholder.

    The last matching line wins, so a later line with another owner, or with none, would
    silently take the review away.
    """
    return [rule[0] for rule in _rules(text) if rule[1:] != [PLACEHOLDER_OWNER]]


def _identity_hits(line: str) -> list[str]:
    """Labels of the identifying patterns found in a line (never the matched text)."""
    hits = [
        label
        for label, pattern in (
            ("cloud resource ID", OCID),
            ("phone number", PHONE),
            ("Anthropic token", ANTHROPIC_TOKEN),
            ("SSH public key", SSH_PUBLIC_KEY),
            ("private key block", PRIVATE_KEY_BLOCK),
            ("SSH key fingerprint", SSH_FINGERPRINT),
        )
        if pattern.search(line)
    ]
    if any(not ALLOWED_IP.match(ip) for ip in IPV4.findall(line)):
        hits.append("IPv4 address")
    if any(not ALLOWED_EMAIL.search(mail) for mail in EMAIL.findall(line)):
        hits.append("email address")
    return hits


class CodeownersTemplateTest(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(CODEOWNERS.is_file(), "the CODEOWNERS template is missing")
        self.text = CODEOWNERS.read_text(encoding="utf-8")

    def test_every_protected_path_is_listed(self) -> None:
        listed = {rule[0] for rule in _rules(self.text)}
        for pattern in REQUIRED_PATTERNS:
            with self.subTest(pattern=pattern):
                self.assertIn(pattern, listed)

    def test_every_rule_is_owned_by_the_placeholder_only(self) -> None:
        self.assertEqual(_bad_owner_rules(self.text), [])

    def test_no_unsupported_syntax(self) -> None:
        bad = [rule[0] for rule in _rules(self.text) if UNSUPPORTED.search(rule[0])]
        self.assertEqual(bad, [])


class TemplatesHoldNoIdentifyingDataTest(unittest.TestCase):
    def test_no_identifying_values(self) -> None:
        files = sorted(p for p in TEMPLATES.rglob("*") if p.is_file())
        self.assertIn(CODEOWNERS, files, "nothing to scan looks like a clean scan")
        hits = [
            f"{path.relative_to(REPO).as_posix()}:{number}: {label}"
            for path in files
            for number, line in enumerate(
                path.read_text(encoding="utf-8").splitlines(), 1
            )
            for label in _identity_hits(line)
        ]
        self.assertEqual(hits, [])


class DetectorTest(unittest.TestCase):
    """A check that never fires proves nothing: feed it known-bad fixtures."""

    def test_owner_check_fires(self) -> None:
        self.assertEqual(_bad_owner_rules("/a/ @someone-else"), ["/a/"])
        self.assertEqual(_bad_owner_rules("/a/ @example-owner\n/a/b"), ["/a/b"])
        self.assertEqual(_bad_owner_rules("/a/ @example-owner  # why"), [])

    def test_syntax_check_fires(self) -> None:
        for pattern in ("!/a/", "\\#a", "/[ab]/"):
            self.assertTrue(UNSUPPORTED.search(pattern), pattern)

    def test_identity_scan_fires(self) -> None:
        # Built from fragments so this file holds no real-looking literal (S12 hook).
        real_mail = "someone" + "@" + "real-company" + ".io"
        self.assertEqual(_identity_hits(real_mail), ["email address"])
        self.assertEqual(_identity_hits("sk-ant-" + "x" * 12), ["Anthropic token"])
        self.assertEqual(_identity_hits("owner@example.com 192.0.2.1"), [])


if __name__ == "__main__":
    unittest.main()
