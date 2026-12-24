"""Sync tests: deploy/system/bootstrap/setup-host.sh must match docs/runbook.md.

The runbook is the authority and is written for a human who types the commands. The
script lets the owner run those same commands one block at a time. These tests make the
two impossible to drift apart: every command block and every Verify block of every
runbook step must appear in the script **byte for byte**, in order, and the script must
carry no command block the runbook lacks. Edit either side alone and a test fails.

Also tested here: the script's own guards (S1, S2, S9, S11 support: it must never
weaken what the runbook steps build). Privileged steps cannot run in CI, so those are
proven only by the owner on a snapshot host. What CI can prove is proven here.

Fictional fixtures only (S12). Standard-library unittest; pytest collects it too.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path

import test_runbook_structure as runbook  # sibling module: tests/unit is the test root

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "deploy" / "system" / "bootstrap" / "setup-host.sh"
RUNBOOK_TEXT = (REPO / "docs" / "runbook.md").read_text(encoding="utf-8")

# Each block is a quoted here-document so the text is never expanded or edited by the
# script: `run_host 5 1 <<'RB_HOST_5_1'`. The terminator name repeats the kind and ids.
BLOCK_RE = re.compile(
    r"^[ \t]*(run_host|show_manual|run_verify|show_verify) (\d+) (\d+) "
    r"<<'(RB_[A-Z]+_\d+_\d+)'\n(.*?)\n\4$",
    re.MULTILINE | re.DOTALL,
)
KIND_WORD = {
    "run_host": "HOST",
    "show_manual": "MANUAL",
    "run_verify": "VERIFY",
    "show_verify": "SHOWVERIFY",
}
COMMAND_KINDS = ("run_host", "show_manual")
VERIFY_KINDS = ("run_verify", "show_verify")
PRINT_ONLY_KINDS = ("show_manual", "show_verify")
STEP_MARK_RE = re.compile(r"^# runbook-step: (\d+)$", re.MULTILINE)

# A block that runs on the owner's computer (making keys, copying a key, logging in to
# the host from outside), or needs a value only the owner has, must be print-only
# (`show_manual` for commands, `show_verify` for checks): the script shows it and never
# executes it on the host, where it would fail or, worse, mean something else.
RUNS_ELSEWHERE = re.compile(
    r"\bssh-keygen\b|\bscp\b|<[a-z-]+-public-key>|<retention-days>|@example-host\b"
    r"|example-host-(?:admin|ops-agent)\b"
)

# The runbook's own check that the copied files arrived intact (the "Before you start"
# section). The script repeats it before it runs anything.
CHECKSUM_CMD = '( cd "$D" && sha256sum -c ../polaris-system.sha256 )'


@dataclass
class Block:
    kind: str
    step: int
    index: int
    text: str


def _script_text() -> str:
    return SCRIPT.read_text(encoding="utf-8")


def _blocks() -> list[Block]:
    out: list[Block] = []
    for m in BLOCK_RE.finditer(_script_text()):
        out.append(Block(m.group(1), int(m.group(2)), int(m.group(3)), m.group(5)))
        expected = f"RB_{KIND_WORD[m.group(1)]}_{m.group(2)}_{m.group(3)}"
        assert m.group(4) == expected, f"terminator {m.group(4)!r}, wanted {expected!r}"
    return out


def _step_bodies() -> dict[int, str]:
    text = _script_text()
    marks = list(STEP_MARK_RE.finditer(text))
    bodies: dict[int, str] = {}
    for i, mark in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        bodies[int(mark.group(1))] = text[mark.end() : end]
    return bodies


def _fences(step: runbook.Step, part: str) -> list[str]:
    return [b.rstrip("\n") for b in runbook._fenced(step.parts[part], "bash")]


def _code_without_blocks() -> str:
    """The script with the runbook text removed, for rules about the script's own code."""
    text = BLOCK_RE.sub("", _script_text())
    return "\n".join(
        line for line in text.splitlines() if not line.lstrip().startswith("#")
    )


def _run(
    args: list[str], cwd: Path, stdin: int = subprocess.DEVNULL
) -> tuple[subprocess.CompletedProcess[str], Path]:
    """Run the script with a fake `sudo` first on PATH that records any call.

    The fake never runs anything, so a test can never change the machine, and a
    recorded call proves the script tried to run a privileged command.
    """
    bin_dir = cwd / "bin"
    bin_dir.mkdir()
    marker = cwd / "sudo-was-called"
    fake = bin_dir / "sudo"
    fake.write_text(f'#!/bin/sh\necho "$@" >> "{marker}"\nexit 1\n', encoding="utf-8")
    fake.chmod(0o755)
    env = {
        "PATH": f"{bin_dir}:{os.environ['PATH']}",
        "HOME": str(cwd / "home"),
        "LC_ALL": "C",
    }
    (cwd / "home").mkdir()
    done = subprocess.run(
        ["bash", str(SCRIPT), *args],
        cwd=cwd,
        env=env,
        stdin=stdin,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    return done, marker


class SyncWithRunbookTest(unittest.TestCase):
    def setUp(self) -> None:
        self.steps = runbook._steps()
        self.blocks = _blocks()

    def test_script_exists_and_is_executable(self) -> None:
        self.assertTrue(SCRIPT.is_file(), f"{SCRIPT} is missing")
        self.assertTrue(os.access(SCRIPT, os.X_OK), "script must be executable")

    def test_every_runbook_step_has_one_marker_and_no_extra_steps_exist(self) -> None:
        marks = [int(n) for n in STEP_MARK_RE.findall(_script_text())]
        self.assertEqual(marks, [s.number for s in self.steps])

    def test_every_command_block_matches_the_runbook_exactly(self) -> None:
        for step in self.steps:
            mine = sorted(
                (
                    b
                    for b in self.blocks
                    if b.step == step.number and b.kind in COMMAND_KINDS
                ),
                key=lambda b: b.index,
            )
            want = _fences(step, "Commands (run as admin)")
            with self.subTest(step=step.number):
                self.assertEqual([b.index for b in mine], list(range(1, len(want) + 1)))
                for block, fence in zip(mine, want, strict=True):
                    self.assertEqual(
                        block.text,
                        fence,
                        f"step {step.number} block {block.index} differs from the runbook",
                    )

    def test_every_verify_block_matches_the_runbook_exactly(self) -> None:
        for step in self.steps:
            mine = sorted(
                (
                    b
                    for b in self.blocks
                    if b.step == step.number and b.kind in VERIFY_KINDS
                ),
                key=lambda b: b.index,
            )
            want = _fences(step, "Verify")
            with self.subTest(step=step.number):
                self.assertEqual([b.index for b in mine], list(range(1, len(want) + 1)))
                for block, fence in zip(mine, want, strict=True):
                    self.assertEqual(block.text, fence)

    def test_blocks_for_steps_the_runbook_lacks_do_not_exist(self) -> None:
        known = {s.number for s in self.steps}
        for block in self.blocks:
            self.assertIn(block.step, known, f"block for unknown step {block.step}")

    def test_blocks_that_run_elsewhere_are_print_only(self) -> None:
        for block in self.blocks:
            with self.subTest(step=block.step, kind=block.kind, index=block.index):
                if RUNS_ELSEWHERE.search(block.text):
                    self.assertIn(
                        block.kind,
                        PRINT_ONLY_KINDS,
                        "a block for the owner's computer, or with a value only the "
                        "owner has, must never be executed by the script",
                    )

    def test_there_are_print_only_blocks_so_the_rule_above_is_not_empty(self) -> None:
        kinds = {b.kind for b in self.blocks if RUNS_ELSEWHERE.search(b.text)}
        self.assertEqual(kinds, set(PRINT_ONLY_KINDS))

    def test_the_checksum_check_is_in_both_places(self) -> None:
        self.assertIn(CHECKSUM_CMD, RUNBOOK_TEXT)
        self.assertIn(CHECKSUM_CMD, _script_text())

    def test_stop_and_check_steps_make_the_owner_confirm_before_each_command(
        self,
    ) -> None:
        bodies = _step_bodies()
        for step in self.steps:
            if "STOP AND CHECK" not in step.parts:
                continue
            body = bodies[step.number]
            with self.subTest(step=step.number):
                self.assertIn("ack_stop_and_check", body)
                lines = body.splitlines()
                for i, line in enumerate(lines):
                    if line.lstrip().startswith("run_host "):
                        self.assertEqual(
                            lines[i - 1].strip(),
                            "ack_stop_and_check",
                            "ack must come right before every command block",
                        )

    def test_the_snapshot_step_needs_a_typed_acknowledgement(self) -> None:
        self.assertIn("ack_snapshot", _step_bodies()[1])


class ScriptGuardsTest(unittest.TestCase):
    def test_it_is_bash_and_fails_closed(self) -> None:
        text = _script_text()
        self.assertTrue(text.startswith("#!/usr/bin/env bash\n"))
        first_command = next(
            line for line in text.splitlines() if line and not line.startswith("#")
        )
        self.assertEqual(first_command, "set -euo pipefail")

    def test_bash_accepts_the_syntax(self) -> None:
        done = subprocess.run(
            ["bash", "-n", str(SCRIPT)], capture_output=True, text=True, check=False
        )
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_its_own_code_never_fetches_evals_or_loosens_selinux(self) -> None:
        code = _code_without_blocks()
        for bad in (
            r"\bcurl\b",
            r"\bwget\b",
            r"\beval\b",
            r"\bsource\s+/dev",
            r"\|\s*(ba)?sh\b",
            r"setenforce",
            r"SELINUX=(disabled|permissive)",
            r"chmod\s+(-R\s+)?(0?777|a\+w|o\+w)",
            r"/etc/polaris/secrets",
        ):
            with self.subTest(pattern=bad):
                self.assertNotRegex(code, bad)

    def test_it_holds_no_provider_name_ip_address_or_real_email(self) -> None:
        text = _script_text()
        self.assertNotRegex(text, runbook.PROVIDERS)
        # Only loopback and the reserved documentation range (RFC 5737) may appear.
        for address in re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", text):
            self.assertTrue(
                address == "127.0.0.1" or address.startswith("192.0.2."),
                f"address {address!r} is not loopback or a documentation address",
            )
        for email in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", text):
            self.assertEqual(email, "owner@example.com")

    def test_it_checks_the_host_before_it_runs_anything(self) -> None:
        code = _code_without_blocks()
        for needle in (
            "id -u",
            "getenforce",
            "Enforcing",
            "VERSION_ID",
            "sha256sum -c",
        ):
            self.assertIn(needle, code)


def _function(name: str) -> str:
    """One shell function of the script, as written there (one line or many)."""
    text = _script_text()
    match = re.search(rf"^{name}\(\) \{{.*\}}$", text, re.MULTILINE) or re.search(
        rf"^{name}\(\) \{{\n.*?^\}}$", text, re.MULTILINE | re.DOTALL
    )
    assert match, f"{name}() not found"
    return match.group(0)


def _run_runner(
    runner: str, block: str, mode: str = "interactive", answer: int = 0
) -> subprocess.CompletedProcess[str]:
    """Run one of the script's block runners on `block`, then its summary.

    PATH holds only `bash` and `cat`, so every other external command in a block is
    "not found": it fails, and nothing on this machine can be run or changed. The
    prompts are stubbed, and /dev/tty becomes /dev/null because a test has no terminal.
    """
    functions = "\n".join(
        _function(name)
        for name in ("print_block", "run_child", "run_check", runner, "summary")
        # run_check is only needed by the check runner; a missing one fails there.
        if name != "run_check" or "\nrun_check()" in _script_text()
    ).replace("</dev/tty", "</dev/null")
    program = (
        "set -euo pipefail\n"
        "say() { printf '%s\\n' \"$*\"; }\n"
        'die() { say "died: $1"; exit "${2:-1}"; }\n'
        "choose_run() { return 0; }\n"
        f"ask_yes_no() {{ return {answer}; }}\n"
        f"MODE={mode}\nFAILED=0\nFROM=\nCUR_STEP=1\n"
        f"{functions}\n"
        f"{runner} 1 1 <<'TEST_BLOCK'\n{block}\nTEST_BLOCK\n"
        'say "failed=$FAILED"\nsummary\n'
    )
    with tempfile.TemporaryDirectory() as tmp:
        for tool in ("bash", "cat"):
            real = shutil.which(tool)
            assert real, f"{tool} not found"
            (Path(tmp) / tool).symlink_to(real)
        return subprocess.run(
            [str(Path(tmp) / "bash"), "-c", program],
            cwd=tmp,
            env={"PATH": tmp, "HOME": tmp, "D": tmp, "LC_ALL": "C"},
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )


def _ran(done: subprocess.CompletedProcess[str], marker: str) -> bool:
    """True if `marker` was printed as output, not just shown as part of the block."""
    return marker in done.stdout.splitlines()


class CheckRunnerTest(unittest.TestCase):
    """Verify blocks run to their end; command blocks stop at the first failure (T-387)."""

    EXPECTED_FAILURE = "false 2>&1 | cat\necho after-the-failure"

    def test_a_check_carries_on_past_an_expected_failure(self) -> None:
        for mode in ("interactive", "verify"):
            with self.subTest(mode=mode):
                done = _run_runner("run_verify", self.EXPECTED_FAILURE, mode)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertTrue(_ran(done, "after-the-failure"), done.stdout)

    def test_every_real_verify_block_reaches_its_end(self) -> None:
        blocks = [b for b in _blocks() if b.kind == "run_verify"]
        self.assertTrue(blocks)
        for block in blocks:
            with self.subTest(step=block.step, index=block.index):
                done = _run_runner("run_verify", f"{block.text}\necho reached-the-end")
                self.assertTrue(_ran(done, "reached-the-end"), done.stdout)

    def test_a_command_block_still_stops_at_its_first_failure(self) -> None:
        for block in (self.EXPECTED_FAILURE, "false\necho after-the-failure"):
            with self.subTest(block=block):
                done = _run_runner("run_host", block)
                self.assertFalse(_ran(done, "after-the-failure"), done.stdout)
                self.assertTrue(_ran(done, "failed=1"), done.stdout)
                self.assertEqual(done.returncode, 1)

    def test_the_exit_status_of_a_check_is_not_a_verdict(self) -> None:
        for mode in ("interactive", "verify"):
            with self.subTest(mode=mode):
                done = _run_runner("run_verify", "false", mode)
                self.assertTrue(_ran(done, "failed=0"), done.stdout)
                self.assertNotIn("exited with status", done.stdout)

    def test_a_verify_run_claims_no_pass(self) -> None:
        done = _run_runner("run_verify", "false", "verify")
        self.assertIn("Nothing was judged", done.stdout)
        self.assertNotIn("Finished. Do the Final check", done.stdout)

    def test_answering_no_to_a_check_still_stops_the_run(self) -> None:
        done = _run_runner("run_verify", "true", answer=1)
        self.assertEqual(done.returncode, 1)
        self.assertIn("died: output differs", done.stdout)
        self.assertNotIn("failed=", done.stdout)


class ScriptBehaviourTest(unittest.TestCase):
    def test_dry_run_prints_every_step_and_runs_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp)
            done, marker = _run(["--dry-run"], cwd)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertFalse(marker.exists(), "dry run must never call sudo")
            for step in runbook._steps():
                self.assertIn(f"Step {step.number}", done.stdout)
            for block in _blocks():
                self.assertIn(block.text, done.stdout)
            self.assertEqual(
                sorted(p.name for p in (cwd / "home").iterdir()), [], "HOME was touched"
            )

    def test_dry_run_only_prints_the_chosen_step(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            done, _ = _run(["--dry-run", "--only", "5"], Path(tmp))
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("Step 5", done.stdout)
            self.assertNotIn("Step 6", done.stdout)
            self.assertNotIn("Step 4", done.stdout)

    def test_from_runs_that_step_and_every_later_one(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            done, marker = _run(["--dry-run", "--from", "13"], Path(tmp))
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("=== Step 13", done.stdout)
            self.assertIn("=== Step 14", done.stdout)
            self.assertIn("=== Step 15", done.stdout)
            self.assertIn("=== Step 16", done.stdout)
            self.assertNotIn("=== Step 12", done.stdout)
            self.assertNotIn("=== Step 2 ", done.stdout)
            self.assertFalse(marker.exists())

    def test_from_says_the_earlier_steps_were_not_checked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            done, _ = _run(["--dry-run", "--from", "9"], Path(tmp))
            self.assertIn("Steps before 9 were not run or checked", done.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            done, _ = _run(["--dry-run"], Path(tmp))
            self.assertNotIn("were not run or checked", done.stdout)

    def test_from_does_not_skip_the_guards(self) -> None:
        for args in (["--from", "9"], ["--verify", "--from", "9"]):
            with self.subTest(args=args), tempfile.TemporaryDirectory() as tmp:
                done, marker = _run(args, Path(tmp))
                self.assertNotEqual(done.returncode, 0)
                self.assertFalse(marker.exists(), "no privileged command may run")

    def test_the_runbook_describes_from_and_the_stop(self) -> None:
        for needed in ("--from N", "--verify --only 8", "--from 9"):
            self.assertIn(needed, RUNBOOK_TEXT)

    def test_the_squid_step_stops_for_a_restart_before_its_check(self) -> None:
        body = _step_bodies()[8]
        self.assertLess(body.index("run_host 8 1"), body.index("stop_for_restart 8"))
        self.assertLess(body.index("stop_for_restart 8"), body.index("run_verify 8 1"))

    def test_stopping_for_a_restart_only_happens_in_an_interactive_run(self) -> None:
        match = re.search(
            r"^stop_for_restart\(\) \{\n.*?^\}$",
            _script_text(),
            re.MULTILINE | re.DOTALL,
        )
        assert match, "stop_for_restart() not found"
        for mode, failed, code, carried_on in (
            ("interactive", 0, 0, False),
            ("interactive", 1, 1, False),
            ("dry", 0, 0, True),
            ("verify", 0, 0, True),
        ):
            with self.subTest(mode=mode, failed=failed):
                program = (
                    "set -euo pipefail\nsay() { printf '%s\\n' \"$*\"; }\n"
                    f"MODE={mode}\nFAILED={failed}\n{match.group(0)}\n"
                    "stop_for_restart 8\necho carried-on\n"
                )
                done = subprocess.run(
                    ["bash", "-c", program], capture_output=True, text=True, check=False
                )
                self.assertEqual(done.returncode, code, done.stderr)
                self.assertEqual("carried-on" in done.stdout, carried_on)
                if mode == "interactive":
                    reboot = done.stdout.index("sudo systemctl reboot")
                    verify = done.stdout.index("--verify --only 8")
                    carry_on = done.stdout.index("--from 9")
                    self.assertLess(reboot, verify)
                    self.assertLess(verify, carry_on)
                    self.assertIn("does not check step 8", done.stdout)

    def test_unknown_arguments_and_unknown_steps_are_refused(self) -> None:
        for args in (
            ["--bogus"],
            ["--dry-run", "--only", "99"],
            ["--only", "x"],
            ["--only"],
            ["--from"],
            ["--from", "x"],
            ["--dry-run", "--from", "99"],
            ["--dry-run", "--from", "9", "--only", "8"],
            # An unset shell variable must not quietly mean "every step".
            ["--dry-run", "--from", ""],
            ["--dry-run", "--only", ""],
        ):
            with self.subTest(args=args), tempfile.TemporaryDirectory() as tmp:
                done, marker = _run(args, Path(tmp))
                self.assertEqual(done.returncode, 2, done.stderr)
                self.assertFalse(marker.exists())

    def test_a_real_run_without_a_terminal_is_refused_before_any_command(self) -> None:
        # As root the root check refuses first; as anyone else the terminal or host
        # check does (this test machine is not the target host). Either way: no sudo.
        with tempfile.TemporaryDirectory() as tmp:
            done, marker = _run([], Path(tmp))
            self.assertNotEqual(done.returncode, 0)
            self.assertFalse(marker.exists(), "no privileged command may run")
            self.assertTrue(done.stderr.strip(), "the refusal must say why")

    def test_root_is_refused_by_name(self) -> None:
        if os.geteuid() != 0:
            self.skipTest("only meaningful when the test itself runs as root")
        with tempfile.TemporaryDirectory() as tmp:
            done, _ = _run([], Path(tmp))
            self.assertIn("root", done.stderr)


if __name__ == "__main__":
    unittest.main()
