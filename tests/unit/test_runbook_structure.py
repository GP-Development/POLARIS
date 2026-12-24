"""Structure tests for the "Host hardening (M0)" section of docs/runbook.md.

The runbook is written for a human who types the commands, so its shape is a control:
every step must explain itself, show a check with the exact expected output, say how to
undo, and warn before anything that can lock the owner out (S9, S11 support). Config is
copied from deploy/system/, never pasted inline, so reviewed files are the applied files.

Fictional fixtures only (S12). Standard-library unittest; pytest collects it too.
"""

from __future__ import annotations

import os
import re
import subprocess
import unittest
from dataclasses import dataclass, field
from pathlib import Path
from typing import ClassVar

REPO = Path(__file__).resolve().parents[2]
RUNBOOK = REPO / "docs" / "runbook.md"
SECTION = "## Host hardening (M0)"

PARTS = ["What and why", "Commands (run as admin)", "Verify", "Expected output", "Undo"]
LOCKOUT_TITLES = (
    "firewall",
    "nftables",
    "sshd",
    "sudoers",
)  # words in a step title that need STOP AND CHECK

# Provider names must never appear: the runbook is provider-neutral.
PROVIDERS = re.compile(
    r"\b(oci|ocid\d*|oracle|aws|ec2|amazon|azure|gcp|google\s+cloud|digitalocean|hetzner|"
    r"linode|vultr|ovh|alibaba|cloudflare)\b",
    re.IGNORECASE,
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
    nxt = re.search(r"^## (?!#)", text[start + len(SECTION) :], flags=re.MULTILINE)
    return text[start : start + len(SECTION) + nxt.start()] if nxt else text[start:]


def _steps() -> list[Step]:
    section = _section()
    chunks = re.split(r"^### (?=Step \d+ )", section, flags=re.MULTILINE)[1:]
    steps: list[Step] = []
    for chunk in chunks:
        head, _, body = chunk.partition("\n")
        match = re.match(r"Step (\d+) [—-] (.+)", head.strip())
        assert match, f"bad step heading: {head!r}"
        step = Step(int(match.group(1)), match.group(2).strip(), body)
        labels = list(re.finditer(r"^\*\*([^*\n]+)\*\*\s*$", body, flags=re.MULTILINE))
        for i, label in enumerate(labels):
            end = labels[i + 1].start() if i + 1 < len(labels) else len(body)
            step.parts[label.group(1).strip()] = body[label.end() : end]
        steps.append(step)
    return steps


def _fenced(block: str, lang: str) -> list[str]:
    return re.findall(rf"```{lang}\n(.*?)```", block, flags=re.DOTALL)


class RunbookStructureTest(unittest.TestCase):
    def setUp(self) -> None:
        self.steps = _steps()

    def test_steps_are_numbered_in_order_with_no_gaps(self) -> None:
        self.assertGreaterEqual(len(self.steps), 10)
        self.assertEqual(
            [s.number for s in self.steps], list(range(1, len(self.steps) + 1))
        )

    def test_every_step_has_the_five_parts(self) -> None:
        for step in self.steps:
            for part in PARTS:
                with self.subTest(step=step.number, part=part):
                    self.assertIn(
                        part, step.parts, f"step {step.number} lacks '{part}'"
                    )
                    self.assertTrue(
                        step.parts[part].strip(), f"step {step.number} '{part}' empty"
                    )

    def test_commands_verify_and_expected_output_are_in_code_blocks(self) -> None:
        for step in self.steps:
            with self.subTest(step=step.number):
                self.assertTrue(
                    _fenced(step.parts["Commands (run as admin)"], "bash"),
                    "no bash block",
                )
                verify = _fenced(step.parts["Verify"], "bash")
                self.assertTrue(verify and verify[0].strip(), "no verification command")
                self.assertTrue(
                    _fenced(step.parts["Expected output"], "text"),
                    "no expected output block",
                )

    def test_lockout_steps_stop_and_check_and_keep_a_second_session(self) -> None:
        found = [
            s for s in self.steps if any(w in s.title.lower() for w in LOCKOUT_TITLES)
        ]
        self.assertGreaterEqual(
            len(found), 3, "firewall, nftables and sshd steps must exist"
        )
        for step in found:
            with self.subTest(step=step.number, title=step.title):
                self.assertIn(
                    "STOP AND CHECK", step.parts, "missing STOP AND CHECK marker"
                )
                self.assertRegex(
                    step.parts["STOP AND CHECK"], r"second (session|terminal)"
                )

    def test_order_puts_lockout_risk_after_a_verified_admin_path(self) -> None:
        def number(word: str) -> int:
            hits = [
                s.number
                for s in self.steps
                if re.search(rf"\b{re.escape(word)}\b", s.title.lower())
            ]
            self.assertEqual(
                len(hits), 1, f"expected exactly one step with '{word}' in its title"
            )
            return hits[0]

        self.assertEqual(number("snapshot"), 1, "snapshot comes first")
        admin = number("admin path")
        ops = number("ops-agent")
        self.assertLess(admin, number("firewall"))
        self.assertLess(number("firewall"), number("sshd"))
        self.assertLess(number("nftables"), number("sshd"))
        self.assertLess(
            ops, number("sshd"), "ops-agent login is proven before sshd is hardened"
        )
        self.assertLess(number("cgroup"), number("users"))


class RunbookContentTest(unittest.TestCase):
    def setUp(self) -> None:
        self.section = _section()
        self.steps = _steps()

    def test_selinux_stays_enforcing(self) -> None:
        for bad in (
            r"setenforce\s+0",
            r"SELINUX=(disabled|permissive)",
            r"selinux=0",
            r"semanage\s+permissive",
        ):
            self.assertNotRegex(self.section, bad)
        self.assertRegex(self.section, r"getenforce")
        self.assertRegex(self.section, r"Enforcing")

    def test_config_is_copied_from_the_repo_never_pasted_inline(self) -> None:
        commands = "\n".join(
            block
            for s in self.steps
            for block in _fenced(s.parts["Commands (run as admin)"], "bash")
        )
        self.assertNotRegex(
            commands,
            r"<<-?\s*['\"]?\w+",
            "no heredocs: config comes from deploy/system/",
        )
        self.assertNotRegex(commands, r"\bcat\s*>", "no cat > file")
        for path in re.findall(r"\$D/([\w./@-]+)", commands):
            self.assertTrue(
                (REPO / "deploy" / "system" / path).is_file(),
                f"runbook installs deploy/system/{path}, which does not exist",
            )

    def test_every_deploy_file_is_installed_by_some_step(self) -> None:
        commands = "\n".join(
            block
            for s in self.steps
            for block in _fenced(s.parts["Commands (run as admin)"], "bash")
        )
        for path in sorted((REPO / "deploy" / "system").rglob("*")):
            if path.is_file():
                rel = path.relative_to(REPO / "deploy" / "system").as_posix()
                if rel.startswith("bootstrap/"):
                    # The setup script runs the steps; it is not installed by one.
                    # tests/unit/test_setup_script_sync.py proves it matches the runbook.
                    continue
                self.assertIn(
                    rel,
                    commands,
                    f"deploy/system/{rel} is never installed by the runbook",
                )

    def test_no_secret_files_are_created_and_none_are_in_env_vars(self) -> None:
        commands = "\n".join(
            block
            for s in self.steps
            for block in _fenced(s.parts["Commands (run as admin)"], "bash")
        )
        self.assertNotRegex(
            commands,
            r"/etc/polaris/secrets/[\w.-]+",
            "no file is created inside secrets/",
        )
        self.assertNotRegex(
            self.section,
            r"(?i)\b(export|setenv)\s+\w*(TOKEN|SECRET|PASSWORD|API_KEY)\w*=",
        )
        self.assertRegex(self.section, r"never\s+(in\s+)?environment variables")

    def test_the_runbook_is_provider_neutral(self) -> None:
        hit = PROVIDERS.search(self.section)
        self.assertIsNone(
            hit, f"provider-specific word in runbook: {hit.group(0) if hit else ''}"
        )
        self.assertRegex(self.section, r"(?i)with your provider")

    def test_placeholders_are_the_documented_fictional_ones(self) -> None:
        for placeholder in (
            "<owner-public-key>",
            "<admin-public-key>",
            "example-host",
            "owner@example.com",
        ):
            self.assertIn(placeholder, self.section)

    def test_provider_requirements_are_stated_as_requirements(self) -> None:
        self.assertRegex(
            self.section, r"(?is)cloud firewall.{0,120}inbound\s+(port\s+)?22"
        )
        self.assertRegex(
            self.section,
            r"(?is)backup credentials.{0,160}create objects.{0,80}not\s+(read|list).{0,40}delete",
        )

    def test_distinct_admin_and_ops_keys_are_required(self) -> None:
        self.assertRegex(
            self.section,
            r"(?is)separate.{0,40}key.{0,200}(admin).{0,200}ops-agent|ops-agent.{0,200}separate",
        )
        self.assertRegex(self.section, r"(?i)present in no other")

    def _step_text(self, title_word: str) -> str:
        match = [
            s
            for s in self.steps
            if re.search(rf"\b{re.escape(title_word)}\b", s.title.lower())
        ]
        self.assertEqual(len(match), 1)
        return match[0].body

    def test_service_accounts_have_no_login_and_claude_svc_is_only_in_polaris_job(
        self,
    ) -> None:
        """S1: the agent account shares no group with the account that owns the secrets."""
        text = self._step_text("users")
        useradd = {
            m.group(1): m.group(0)
            for m in re.finditer(r"useradd [^\n]*?(\S+)$", text, flags=re.MULTILINE)
        }
        for name in ("polaris", "claude-svc", "polaris-proxy"):
            with self.subTest(account=name):
                self.assertIn("--shell /sbin/nologin", useradd[name])
        self.assertIn("--shell /bin/bash", useradd["ops-agent"])
        self.assertIn("--groups polaris-job", useradd["claude-svc"])
        self.assertNotRegex(
            useradd["claude-svc"], r"polaris-read|--groups[^\n]*\bpolaris\b(?!-)"
        )
        self.assertIn("passwd -l ops-agent", text)

    def _squid_step(self) -> Step:
        match = [s for s in self.steps if re.search(r"\bsquid\b", s.title.lower())]
        self.assertEqual(len(match), 1)
        return match[0]

    def test_squid_step_installs_the_selinux_module_before_starting_squid(self) -> None:
        """S2: without the module first, Squid starts unconfined by its own domain."""
        commands = _fenced(self._squid_step().parts["Commands (run as admin)"], "bash")[
            0
        ].splitlines()
        install = 'sudo semodule -i "$D/selinux/polaris_squid_nnp.cil"'
        self.assertIn(install, commands)
        self.assertLess(
            commands.index(install),
            commands.index("sudo systemctl enable --now squid"),
        )

    def test_squid_step_proves_the_domain_and_can_be_undone(self) -> None:
        """S2: the check reads the live process label, not only the config."""
        parts = self._squid_step().parts
        verify = _fenced(parts["Verify"], "bash")[0]
        self.assertIn("ps -eZ", verify)
        self.assertIn("semodule -l", verify)
        self.assertIn("system_u:system_r:squid_t:s0\n", parts["Expected output"])
        self.assertIn("sudo semodule -r polaris_squid_nnp", parts["Undo"])

    def test_squid_step_never_overwrites_the_backup_of_the_stock_config(self) -> None:
        """A rerun must not replace the original with the POLARIS file."""
        commands = _fenced(self._squid_step().parts["Commands (run as admin)"], "bash")[
            0
        ]
        backups = [ln for ln in commands.splitlines() if ln.endswith(".orig")]
        self.assertEqual(
            backups,
            [
                "sudo cp -pn /etc/squid/squid.conf /etc/squid/squid.conf.orig",
                "sudo cp -pn /etc/logrotate.d/squid /etc/squid/logrotate.squid.orig",
            ],
        )

    def test_squid_step_sets_ownership_from_the_override_before_start(self) -> None:
        """S2: install, boot and upgrade use one source for who owns the logs."""
        commands = _fenced(self._squid_step().parts["Commands (run as admin)"], "bash")[
            0
        ]
        lines = commands.splitlines()
        create = "sudo systemd-tmpfiles --create squid.conf"
        self.assertIn(create, lines)
        self.assertLess(
            lines.index(create), lines.index("sudo systemctl enable --now squid")
        )
        self.assertNotRegex(commands, r"chown|install -d [^\n]*/var/(log|spool)/squid")

    def test_squid_step_is_verified_after_a_restart_with_ownership(self) -> None:
        """S2: the failure only showed after a reboot, so the check must follow one."""
        parts = self._squid_step().parts
        self.assertRegex(parts["Verify"], r"(?i)restart the host")
        verify = _fenced(parts["Verify"], "bash")[0]
        for needed in (
            "uptime -s",
            "/var/log/squid/access.log",
            "USR1",
            "logrotate -d",
        ):
            self.assertIn(needed, verify)
        for line in (
            "rebooted-since-install",
            "770 polaris-proxy:root /var/log/squid",
            "polaris-proxy:polaris-proxy /var/log/squid/access.log",
        ):
            self.assertIn(line + "\n", parts["Expected output"])

    def _run_rotation_check(self, fake_output: str) -> str:
        """Run step 8's real logrotate line under the script's flags, with a fake sudo.

        The fake stands for logrotate: it prints `fake_output` and exits 1.
        """
        verify = _fenced(self._squid_step().parts["Verify"], "bash")[0]
        (line,) = [ln for ln in verify.splitlines() if "logrotate -d" in ln]
        program = f"sudo() {{ printf '%s' \"$FAKE\"; return 1; }}\n{line}\n"
        done = subprocess.run(
            ["bash", "-euo", "pipefail", "-c", program],
            env={"PATH": os.environ["PATH"], "FAKE": fake_output},
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    # What logrotate printed on a host where it had never run yet.
    NEVER_RUN = (
        "reading config file /etc/logrotate.d/squid\n"
        "error: error opening state file /var/lib/logrotate/logrotate.status: "
        "No such file or directory\n"
        "considering log /var/log/squid/access.log\n"
        "  log does not need rotating (log has already been rotated)\n"
        "considering log /var/log/squid/cache.log\n"
    )
    CONSIDERED = (
        "considering log /var/log/squid/access.log\n"
        "considering log /var/log/squid/cache.log\n"
    )

    def test_rotation_check_accepts_a_host_where_logrotate_never_ran(self) -> None:
        self.assertEqual(self._run_rotation_check(self.NEVER_RUN), self.CONSIDERED)
        expected = self._squid_step().parts["Expected output"]
        self.assertIn("active\n" + self.CONSIDERED, expected)

    def test_rotation_check_shows_every_other_error(self) -> None:
        for error in (
            (
                'error: skipping "/var/log/squid/access.log" because parent directory '
                "has insecure permissions"
            ),
            (
                "error: error opening state file /var/lib/logrotate/logrotate.status: "
                "Permission denied"
            ),
        ):
            with self.subTest(error=error):
                out = self._run_rotation_check(self.NEVER_RUN + error + "\n")
                self.assertIn(error, out)

    def test_folder_modes_match_the_decisions(self) -> None:
        """S1: the secrets folder is 0700 polaris and the agent cannot enter /etc/polaris."""
        text = self._step_text("folders")
        expected = [
            "711 polaris:polaris /srv/polaris",
            "2750 polaris:polaris-read /srv/polaris/mirrors",
            "750 polaris:polaris-job /srv/polaris/jobs",
            "750 polaris:polaris /var/log/polaris",
            "750 root:polaris /etc/polaris",
            "700 polaris:polaris /etc/polaris/secrets",
        ]
        for line in expected:
            self.assertIn(line, text)
        secrets_lines = re.findall(
            r"^.*install -d .*/etc/polaris/secrets$", text, flags=re.MULTILINE
        )
        self.assertEqual(
            len(secrets_lines), 1, "exactly one command creates the secrets folder"
        )
        self.assertIn(
            "-o polaris -g polaris -m 0700 /etc/polaris/secrets", secrets_lines[0]
        )

    def test_firewall_changes_runtime_first_then_makes_permanent(self) -> None:
        step = next(
            s for s in self.steps if re.search(r"\bfirewall\b", s.title.lower())
        )
        commands = step.parts[
            "Commands (run as admin)"
        ]  # not Undo, which may re-add services
        self.assertIn("--zone=public --add-service=ssh", commands)
        self.assertIn("--remove-service", commands)
        self.assertLess(
            commands.index("--remove-service"), commands.index("--runtime-to-permanent")
        )
        self.assertNotRegex(commands, r"--add-(port|service)=(?!ssh\b)")

    def test_sshd_is_reloaded_not_restarted_and_checked_first(self) -> None:
        text = self._step_text("sshd")
        self.assertIn("sshd -t && sudo systemctl reload sshd", text)
        self.assertNotRegex(text, r"systemctl\s+restart\s+sshd")
        self.assertIn("sshd -T", text)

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
            "CODEOWNERS",
            "policy.yml",
            "m0.sh",
        ):
            self.assertIn(item, self.section)
        self.assertRegex(self.section, r"docs/plan/roadmap\.md")


OPS_DOC = REPO / "docs" / "ops-agent.md"
OPS_VERBS = (
    "status",
    "restart-polaris",
    "restart-proxy",
    "restart-postgres",
    "rotate-logs",
    "clean-jobs",
    "security-updates",
    "disk-report",
    "deploy-status",
)


class OpsAgentMessageTest(unittest.TestCase):
    """S11 support: every ops-agent message says what, why, the commands and the undo."""

    HEADINGS: ClassVar[list[str]] = ["What", "Why", "Commands", "Undo"]

    def _examples(self) -> dict[str, str]:
        text = OPS_DOC.read_text(encoding="utf-8")
        chunks = re.split(r"^### Example: ", text, flags=re.MULTILINE)[1:]
        return {c.partition("\n")[0].strip(" `"): c for c in chunks}

    def test_there_is_one_example_per_verb(self) -> None:
        self.assertEqual(sorted(self._examples()), sorted(OPS_VERBS))

    def test_each_example_has_the_four_headings_in_order(self) -> None:
        for verb, body in self._examples().items():
            with self.subTest(verb=verb):
                labels = list(re.finditer(r"^\*\*([A-Za-z]+)\*\*$", body, re.MULTILINE))
                self.assertEqual([m[1] for m in labels], self.HEADINGS)
                ends = [m.start() for m in labels[1:]] + [len(body)]
                for label, end in zip(labels, ends, strict=True):
                    self.assertTrue(body[label.end() : end].strip(), label[1])

    def test_each_example_runs_exactly_its_own_verb(self) -> None:
        command = "sudo /usr/local/lib/agent-ops/agent-ops "
        for verb, body in self._examples().items():
            with self.subTest(verb=verb):
                found = re.findall(rf"^{re.escape(command)}(.*)$", body, re.MULTILINE)
                self.assertEqual(found, [verb])


if __name__ == "__main__":
    unittest.main()
