"""Runbook step 16: the one-time claude-svc login (ADR 0022; invariant S2, supports S1).

Static checks on the step's command blocks. They show what the owner is told to run.
They do not show that the login works on a real host.
"""

from __future__ import annotations

import re
import unittest

import test_runbook_structure as runbook

CREDENTIALS = ".credentials.json"


def _login_step() -> runbook.Step:
    found = [s for s in runbook._steps() if "log claude-svc in" in s.title.lower()]
    assert len(found) == 1, "expected exactly one login step"
    return found[0]


def _bash(part: str) -> str:
    return "\n".join(runbook._fenced(_login_step().parts[part], "bash"))


class ClaudeLoginStepTest(unittest.TestCase):
    def setUp(self) -> None:
        self.commands = _bash("Commands (run as admin)")
        self.verify = _bash("Verify")
        self.all_bash = "\n".join(
            _bash(part) for part in ("Commands (run as admin)", "Verify", "Undo")
        )

    def test_login_starts_only_after_both_egress_walls_are_checked(self) -> None:
        login = self.commands.index("claude auth login")
        before = self.commands[:login]
        # One call per unit: `is-active a b` succeeds when only one of them is active.
        for check in (
            "systemctl is-active --quiet squid &&",
            "systemctl is-active --quiet polaris-egress.service &&",
            "sudo nft list table inet polaris_egress >/dev/null; then",
        ):
            self.assertIn(check, before)
        self.assertRegex(self.commands[login:], r"\belse\b[\s\S]*\bfalse\b")

    def test_login_runs_as_claude_svc_through_the_proxy(self) -> None:
        self.assertRegex(
            self.commands,
            r"sudo -u claude-svc -H sh -c "
            r"'cd && HTTPS_PROXY=http://127\.0\.0\.1:3128 claude auth login'",
        )

    def test_no_command_handles_a_token(self) -> None:
        for word in ("setup-token", "CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY"):
            self.assertNotIn(word, self.all_bash)

    def test_the_credentials_file_is_never_read_or_copied(self) -> None:
        lines = [x for x in self.all_bash.splitlines() if CREDENTIALS in x]
        self.assertTrue(lines, "Verify must check the file's mode")
        for line in lines:
            self.assertRegex(line, r"^sudo stat -c '%a %U:%G %n' ")

    def test_verify_never_prints_the_whole_login_status(self) -> None:
        lines = [x for x in self.verify.splitlines() if "claude auth status" in x]
        self.assertTrue(lines)
        for line in lines:
            # The status holds account details: discard it or keep one safe field.
            self.assertTrue(
                ">/dev/null" in line or re.search(r"\| grep -o '\"authMethod\"", line),
                line,
            )

    def test_the_step_warns_about_snapshots_and_sharing(self) -> None:
        body = _login_step().body
        self.assertRegex(body, r"(?i)snapshot[^.]*(holds|contains) (the|this) login")
        self.assertRegex(body, r"(?i)never paste[^.]*chat")


if __name__ == "__main__":
    unittest.main()
