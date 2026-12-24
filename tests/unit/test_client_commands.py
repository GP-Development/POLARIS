"""The commands the owner runs on their own computer, and the line endings they copy.

Two risks. A Windows checkout can turn LF into CRLF, so the files installed as root are
not the reviewed files and the scripts do not start. And a command that only works in
bash pushes a Windows owner to improvise on a security step. `.gitattributes` closes the
first; a tested PowerShell twin for every client-side block closes the second.

PowerShell tests run `pwsh` with fake `ssh` and `scp`: nothing leaves this machine. They
skip where pwsh is missing. Windows PowerShell 5.1 itself is not exercised.

Fictional fixtures only (S12). Standard-library unittest; pytest collects it too.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RUNBOOK_TEXT = (REPO / "docs" / "runbook.md").read_text(encoding="utf-8")
FENCE_RE = re.compile(r"^```(\w+)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
# A bash block with any of these runs on the owner's computer.
# `ssh-keygen -lf` only reads a key file, and the host runs it (step 11).
CLIENT_RE = re.compile(r"ssh-keygen -t\b|\bscp\b|@example-host\b|~/\.ssh/example-host")
NOT_POWERSHELL = (
    r"\bgrep\b",
    r"\bsha256sum\b",
    r"\bxargs\b",
    r"&&",
    r"~/\.ssh",
    r"/dev/null",
)


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "core.fsmonitor=false", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    ).stdout


def _fences() -> list[tuple[str, str]]:
    return [(m.group(1), m.group(2)) for m in FENCE_RE.finditer(RUNBOOK_TEXT)]


def _pairs() -> list[tuple[str, str]]:
    """Each client-side bash block with the block that follows it."""
    fences = _fences()
    out = []
    for i, (lang, body) in enumerate(fences):
        if lang == "bash" and CLIENT_RE.search(body):
            twin = fences[i + 1] if i + 1 < len(fences) else ("", "")
            out.append((body, twin[1] if twin[0] == "powershell" else ""))
    return out


class LineEndingTest(unittest.TestCase):
    def test_the_rule_is_present(self) -> None:
        lines = (REPO / ".gitattributes").read_text(encoding="utf-8").splitlines()
        self.assertIn("* text=auto eol=lf", lines)

    def test_no_file_is_committed_with_crlf(self) -> None:
        bad = [
            row
            for row in _git(REPO, "ls-files", "--eol").splitlines()
            if row.split()[0] in ("i/crlf", "i/mixed")
        ]
        self.assertEqual(bad, [])

    def test_every_deploy_file_is_checked_out_as_lf(self) -> None:
        files = _git(REPO, "ls-files", "deploy/system").splitlines()
        self.assertTrue(files)
        for row in _git(REPO, "check-attr", "eol", "--", *files).splitlines():
            self.assertTrue(row.endswith(": eol: lf"), row)

    def test_the_rule_beats_a_windows_autocrlf_setting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            src.mkdir()
            _git(src, "init", "-q")
            shutil.copy(REPO / ".gitattributes", src)
            (src / "a.sh").write_bytes(b"#!/usr/bin/env bash\necho ok\n")
            _git(src, "add", ".")
            _git(
                src,
                "-c",
                "user.name=example",
                "-c",
                "user.email=owner@example.com",
                "commit",
                "-qm",
                "fixture",
            )
            _git(Path(tmp), "clone", "-q", "-c", "core.autocrlf=true", "src", "out")
            self.assertNotIn(b"\r", (Path(tmp) / "out" / "a.sh").read_bytes())


class PowerShellTwinTest(unittest.TestCase):
    def test_every_client_block_has_a_powershell_twin(self) -> None:
        pairs = _pairs()
        self.assertGreaterEqual(len(pairs), 7)
        for bash, ps in pairs:
            with self.subTest(block=bash.splitlines()[0]):
                self.assertTrue(ps, "no powershell block follows")
                for bad in NOT_POWERSHELL:
                    self.assertNotRegex(ps, bad)

    def test_twins_make_the_same_connections(self) -> None:
        for bash, ps in _pairs():
            with self.subTest(block=bash.splitlines()[0]):
                for pattern in (
                    r"\bssh ",
                    r"\bscp ",
                    r"\bssh-keygen ",
                    r"[\w-]+@example-host",
                    r"BatchMode=yes",
                    r"PubkeyAuthentication=no",
                ):
                    self.assertEqual(
                        sorted(re.findall(pattern, bash)),
                        sorted(re.findall(pattern, ps)),
                        pattern,
                    )

    def test_the_setup_script_is_started_with_bash(self) -> None:
        # Windows scp does not keep the executable bit.
        self.assertIn('bash "$D/bootstrap/setup-host.sh" --dry-run', RUNBOOK_TEXT)
        self.assertNotRegex(RUNBOOK_TEXT, r'(?m)^"\$D/bootstrap/setup-host\.sh"')


class PowerShellRunTest(unittest.TestCase):
    def setUp(self) -> None:
        if not shutil.which("pwsh"):
            self.skipTest("pwsh is not installed")

    def _run(self, block: str, cwd: Path, ssh_error: str = "") -> str:
        bin_dir = cwd / "bin"
        bin_dir.mkdir(exist_ok=True)
        for name in ("ssh", "scp"):
            fake = bin_dir / name
            body = f"echo '{ssh_error}' >&2; exit 255" if ssh_error else "exit 0"
            fake.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
            fake.chmod(0o755)
        script = cwd / "block.ps1"
        script.write_text(block, encoding="utf-8")
        done = subprocess.run(
            ["pwsh", "-NoProfile", "-NonInteractive", "-File", str(script)],
            cwd=cwd,
            env={
                **os.environ,
                "PATH": f"{bin_dir}:{os.environ['PATH']}",
                "HOME": str(cwd),
            },
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        return done.stdout + done.stderr

    def _copy_block(self) -> str:
        return next(ps for bash, ps in _pairs() if "sha256sum" in bash)

    def _tree(self, cwd: Path, content: bytes) -> None:
        folder = cwd / "deploy" / "system" / "sub dir"
        folder.mkdir(parents=True)
        (folder.parent / ".hidden").write_bytes(b"one\n")
        (folder / "b.conf").write_bytes(content)

    def test_the_checksum_list_passes_sha256sum(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp)
            self._tree(cwd, b"two\n")
            self._run(self._copy_block(), cwd)
            raw = (cwd / "polaris-system.sha256").read_bytes()
            self.assertNotIn(b"\r", raw)
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), "no byte order mark")
            done = subprocess.run(
                ["sha256sum", "-c", "../../polaris-system.sha256"],
                cwd=cwd / "deploy" / "system",
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertEqual(done.stdout.count(": OK"), 2)

    def test_crlf_stops_the_copy_and_leaves_no_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp)
            self._tree(cwd, b"two\r\n")
            (cwd / "polaris-system.sha256").write_text("stale\n", encoding="utf-8")
            out = self._run(self._copy_block(), cwd)
            self.assertIn("Windows line endings", out)
            self.assertFalse((cwd / "polaris-system.sha256").exists())

    def test_refused_logins_are_counted_as_the_runbook_expects(self) -> None:
        for bash, ps in _pairs():
            want = bash.count("grep -c")
            if not want:
                continue
            with (
                self.subTest(block=bash.splitlines()[0]),
                tempfile.TemporaryDirectory() as tmp,
            ):
                out = self._run(
                    ps, Path(tmp), "x@example-host: Permission denied (publickey)."
                )
                self.assertEqual(out.split().count("1"), want, out)


if __name__ == "__main__":
    unittest.main()
