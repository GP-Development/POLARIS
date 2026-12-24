"""Tests for how Claude Code gets onto the host (runbook step 15, ADR 0020).

The controls: the package comes only from a signed repository that is **disabled**, so a
routine `dnf upgrade` can never change the agent (the pin), and nothing is installed as
root unless the downloaded signing key is exactly the documented one.

The key check is run for real here, with a throwaway GPG key and fake `sudo` and `curl`,
so it never touches the network or the machine. Fictional fixtures only (S12).
"""

from __future__ import annotations

import configparser
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import test_runbook_structure as runbook  # sibling module: tests/unit is the test root

REPO = Path(__file__).resolve().parents[2]
REPO_FILE = REPO / "deploy" / "system" / "claude-code" / "claude-code.repo"
# The signing key fingerprint from Anthropic's setup documentation (ADR 0020).
FINGERPRINT = "31DDDE24DDFAB679F42D7BD2BAA929FF1A7ECACE"


def _commands() -> str:
    match = [s for s in runbook._steps() if "Claude Code" in s.title]
    assert len(match) == 1, "expected exactly one Claude Code step"
    return runbook._fenced(match[0].parts["Commands (run as admin)"], "bash")[0]


def _new_key(home: Path, name: str) -> tuple[str, str]:
    """Make a throwaway key; return its armoured public key and fingerprint."""
    home.mkdir(mode=0o700)
    gpg = ["gpg", "--homedir", str(home), "--batch", "--quiet"]
    subprocess.run(
        [*gpg, "--passphrase", "", "--quick-gen-key", name, "ed25519", "sign"],
        check=True,
        capture_output=True,
    )
    public = subprocess.run(
        [*gpg, "--armor", "--export"], check=True, capture_output=True, text=True
    ).stdout
    listing = subprocess.run(
        [*gpg, "--with-colons", "--list-keys"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    fpr = next(x.split(":")[9] for x in listing.splitlines() if x.startswith("fpr:"))
    subprocess.run(["gpgconf", "--homedir", str(home), "--kill", "all"], check=False)
    return public, fpr


class RepoFileTest(unittest.TestCase):
    def setUp(self) -> None:
        parser = configparser.ConfigParser(interpolation=None)
        parser.read_string(REPO_FILE.read_text(encoding="utf-8"))
        self.assertEqual(parser.sections(), ["claude-code"])
        self.repo = parser["claude-code"]

    def test_repo_is_disabled_so_routine_upgrades_cannot_change_the_agent(self) -> None:
        self.assertEqual(self.repo["enabled"], "0")

    def test_packages_must_be_signed_by_the_locally_checked_key(self) -> None:
        self.assertEqual(self.repo["gpgcheck"], "1")
        self.assertEqual(
            self.repo["gpgkey"], "file:///etc/pki/rpm-gpg/RPM-GPG-KEY-claude-code"
        )

    def test_repo_is_the_stable_channel_over_https(self) -> None:
        self.assertEqual(
            self.repo["baseurl"], "https://downloads.claude.ai/claude-code/rpm/stable"
        )


class KeyCheckTest(unittest.TestCase):
    """Run step 15's command block, as a person would (no `set -e`)."""

    def setUp(self) -> None:
        if shutil.which("gpg") is None:
            self.skipTest("gpg is needed to run the key check")

    def _run_step(self, served_key: str, commands: str, tmp: Path) -> str:
        """Run the block; return what it asked `sudo` to do."""
        bin_dir = tmp / "bin"
        bin_dir.mkdir()
        log = tmp / "sudo.log"
        log.touch()
        (tmp / "served.asc").write_text(served_key, encoding="utf-8")
        fakes = {
            "sudo": f'#!/bin/sh\necho "$@" >> "{log}"\n',
            # Copies the served key to whatever follows -o.
            "curl": '#!/bin/sh\nwhile [ "$1" != -o ]; do shift; done\n'
            f'cp "{tmp / "served.asc"}" "$2"\n',
        }
        for name, body in fakes.items():
            (bin_dir / name).write_text(body, encoding="utf-8")
            (bin_dir / name).chmod(0o755)
        env = {
            "PATH": f"{bin_dir}:{os.environ['PATH']}",
            "HOME": str(tmp),
            "D": str(REPO / "deploy" / "system"),
            "LC_ALL": "C",
        }
        subprocess.run(
            ["bash"],
            input=commands,
            env=env,
            text=True,
            capture_output=True,
            timeout=60,
            check=False,
        )
        return log.read_text(encoding="utf-8")

    def test_the_documented_fingerprint_is_the_one_checked(self) -> None:
        self.assertIn(FINGERPRINT, _commands())

    def test_matching_key_is_installed_before_the_package(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            tmp = Path(name)
            public, fpr = _new_key(tmp / "gen", "owner@example.com")
            log = self._run_step(public, _commands().replace(FINGERPRINT, fpr), tmp)
            key_at = log.index("RPM-GPG-KEY-claude-code")
            self.assertLess(key_at, log.index("dnf -y --enablerepo=claude-code"))

    def test_wrong_key_changes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            tmp = Path(name)
            public, _ = _new_key(tmp / "gen", "owner@example.com")
            log = self._run_step(public, _commands(), tmp)
            self.assertNotIn("claude-code", log)

    def test_extra_key_beside_the_right_one_changes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            tmp = Path(name)
            first, fpr = _new_key(tmp / "a", "owner@example.com")
            second, _ = _new_key(tmp / "b", "other@example.com")
            commands = _commands().replace(FINGERPRINT, fpr)
            log = self._run_step(first + second, commands, tmp)
            self.assertNotIn("claude-code", log)


if __name__ == "__main__":
    unittest.main()
