"""Structure tests for the "Host hardening (M0)" section of docs/runbook.md.

The runbook is written for a human who types the commands, so its shape is a control:
every step must explain itself, show a check with the exact expected output, say how to
undo, and warn before anything that can lock the owner out (S9, S11 support). Config is
copied from deploy/system/, never pasted inline, so reviewed files are the applied files.

Fictional fixtures only (S12). Standard-library unittest; pytest collects it too.
"""

from __future__ import annotations

import re
import unittest
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RUNBOOK = REPO / "docs" / "runbook.md"
SECTION = "## Host hardening (M0)"

PARTS = ["What and why", "Commands (run as admin)", "Verify", "Expected output", "Undo"]
LOCKOUT_TITLES = ("firewall", "nftables", "sshd")  # words in a step title that need STOP AND CHECK

# Provider names must never appear: the runbook is provider-neutral.
PROVIDERS = re.compile(
    r"\b(oci|ocid\d*|oracle|aws|ec2|amazon|azure|gcp|google\s+cloud|digitalocean|hetzner|"
    r"linode|vultr|ovh|alibaba|cloudflare)\b",
    re.I,
)


@dataclass
class Step:
    number: int
    title: str
    body: str
    parts: dict[str, str] = field(default_factory=dict)


def _section() -> str:
    text = RUNBOOK.read_text(encoding="utf-8")
    start = text.find(SECTION)
    assert start != -1, f"{SECTION!r} not found in docs/runbook.md"
    nxt = re.search(r"^## (?!#)", text[start + len(SECTION) :], flags=re.M)
    return text[start : start + len(SECTION) + nxt.start()] if nxt else text[start:]


def _steps() -> list[Step]:
    section = _section()
    chunks = re.split(r"^### (?=Step \d+ )", section, flags=re.M)[1:]
    steps: list[Step] = []
    for chunk in chunks:
        head, _, body = chunk.partition("\n")
        match = re.match(r"Step (\d+) [—-] (.+)", head.strip())
        assert match, f"bad step heading: {head!r}"
        step = Step(int(match.group(1)), match.group(2).strip(), body)
        labels = list(re.finditer(r"^\*\*([^*\n]+)\*\*\s*$", body, flags=re.M))
        for i, label in enumerate(labels):
            end = labels[i + 1].start() if i + 1 < len(labels) else len(body)
            step.parts[label.group(1).strip()] = body[label.end() : end]
        steps.append(step)
    return steps


def _fenced(block: str, lang: str) -> list[str]:
    return re.findall(rf"```{lang}\n(.*?)```", block, flags=re.S)


class RunbookStructureTest(unittest.TestCase):
    def setUp(self) -> None:
        self.steps = _steps()

    def test_steps_are_numbered_in_order_with_no_gaps(self) -> None:
        self.assertGreaterEqual(len(self.steps), 10)
        self.assertEqual([s.number for s in self.steps], list(range(1, len(self.steps) + 1)))

    def test_every_step_has_the_five_parts(self) -> None:
        for step in self.steps:
            for part in PARTS:
                with self.subTest(step=step.number, part=part):
                    self.assertIn(part, step.parts, f"step {step.number} lacks '{part}'")
                    self.assertTrue(step.parts[part].strip(), f"step {step.number} '{part}' empty")

    def test_commands_verify_and_expected_output_are_in_code_blocks(self) -> None:
        for step in self.steps:
            with self.subTest(step=step.number):
                self.assertTrue(_fenced(step.parts["Commands (run as admin)"], "bash"), "no bash block")
                verify = _fenced(step.parts["Verify"], "bash")
                self.assertTrue(verify and verify[0].strip(), "no verification command")
                self.assertTrue(_fenced(step.parts["Expected output"], "text"), "no expected output block")

    def test_lockout_steps_stop_and_check_and_keep_a_second_session(self) -> None:
        found = [s for s in self.steps if any(w in s.title.lower() for w in LOCKOUT_TITLES)]
        self.assertGreaterEqual(len(found), 3, "firewall, nftables and sshd steps must exist")
        for step in found:
            with self.subTest(step=step.number, title=step.title):
                self.assertIn("STOP AND CHECK", step.parts, "missing STOP AND CHECK marker")
                self.assertRegex(step.parts["STOP AND CHECK"], r"second (session|terminal)")

    def test_order_puts_lockout_risk_after_a_verified_admin_path(self) -> None:
        def number(word: str) -> int:
            hits = [s.number for s in self.steps if word in s.title.lower()]
            self.assertEqual(len(hits), 1, f"expected exactly one step with '{word}' in its title")
            return hits[0]

        self.assertEqual(number("snapshot"), 1, "snapshot comes first")
        admin = number("admin path")
        ops = number("ops-agent")
        self.assertLess(admin, number("firewall"))
        self.assertLess(number("firewall"), number("sshd"))
        self.assertLess(number("nftables"), number("sshd"))
        self.assertLess(ops, number("sshd"), "ops-agent login is proven before sshd is hardened")
        self.assertLess(number("cgroup"), number("users"))


class RunbookContentTest(unittest.TestCase):
    def setUp(self) -> None:
        self.section = _section()
        self.steps = _steps()

    def test_selinux_stays_enforcing(self) -> None:
        for bad in (r"setenforce\s+0", r"SELINUX=(disabled|permissive)", r"selinux=0", r"semanage\s+permissive"):
            self.assertNotRegex(self.section, bad)
        self.assertRegex(self.section, r"getenforce")
        self.assertRegex(self.section, r"Enforcing")

    def test_config_is_copied_from_the_repo_never_pasted_inline(self) -> None:
        commands = "\n".join(
            block for s in self.steps for block in _fenced(s.parts["Commands (run as admin)"], "bash")
        )
        self.assertNotRegex(commands, r"<<-?\s*['\"]?\w+", "no heredocs: config comes from deploy/system/")
        self.assertNotRegex(commands, r"\bcat\s*>", "no cat > file")
        for path in re.findall(r"\$D/([\w./@-]+)", commands):
            self.assertTrue(
                (REPO / "deploy" / "system" / path).is_file(),
                f"runbook installs deploy/system/{path}, which does not exist",
            )

    def test_every_deploy_file_is_installed_by_some_step(self) -> None:
        commands = "\n".join(
            block for s in self.steps for block in _fenced(s.parts["Commands (run as admin)"], "bash")
        )
        for path in sorted((REPO / "deploy" / "system").rglob("*")):
            if path.is_file():
                rel = path.relative_to(REPO / "deploy" / "system").as_posix()
                self.assertIn(rel, commands, f"deploy/system/{rel} is never installed by the runbook")

    def test_no_secret_files_are_created_and_none_are_in_env_vars(self) -> None:
        commands = "\n".join(
            block for s in self.steps for block in _fenced(s.parts["Commands (run as admin)"], "bash")
        )
        self.assertNotRegex(commands, r"/etc/polaris/secrets/[\w.-]+", "no file is created inside secrets/")
        self.assertNotRegex(self.section, r"(?i)\b(export|setenv)\s+\w*(TOKEN|SECRET|PASSWORD|API_KEY)\w*=")
        self.assertRegex(self.section, r"never\s+(in\s+)?environment variables")

    def test_the_runbook_is_provider_neutral(self) -> None:
        hit = PROVIDERS.search(self.section)
        self.assertIsNone(hit, f"provider-specific word in runbook: {hit.group(0) if hit else ''}")
        self.assertRegex(self.section, r"(?i)with your provider")

    def test_placeholders_are_the_documented_fictional_ones(self) -> None:
        for placeholder in ("<owner-public-key>", "<admin-public-key>", "example-host", "owner@example.com"):
            self.assertIn(placeholder, self.section)

    def test_provider_requirements_are_stated_as_requirements(self) -> None:
        self.assertRegex(self.section, r"(?is)cloud firewall.{0,120}inbound\s+(port\s+)?22")
        self.assertRegex(self.section, r"(?is)backup credentials.{0,160}create objects.{0,80}not\s+(read|list).{0,40}delete")

    def test_distinct_admin_and_ops_keys_are_required(self) -> None:
        self.assertRegex(self.section, r"(?is)separate.{0,40}key.{0,200}(admin).{0,200}ops-agent|ops-agent.{0,200}separate")
        self.assertRegex(self.section, r"(?i)present in no other")

    def test_updates_are_manual_and_the_timer_is_masked(self) -> None:
        self.assertRegex(self.section, r"systemctl mask dnf-automatic")
        self.assertRegex(self.section, r"masked")
        self.assertRegex(self.section, r"(?i)between tasks")

    def test_out_of_scope_items_are_listed_with_roadmap_pointers(self) -> None:
        self.assertIn("Not in this step", self.section)
        for item in (
            "agent-ops",
            "sudoers",
            "polkit",
            "polaris-job@",
            "claude setup-token",
            "CODEOWNERS",
            "policy.yml",
            "m0.sh",
        ):
            self.assertIn(item, self.section)
        self.assertRegex(self.section, r"docs/plan/roadmap\.md")


if __name__ == "__main__":
    unittest.main()
