"""First-run failures of the host setup, one test per *kind* of bug (T-389).

The other host tests show that the files are well formed and that the script matches the
runbook. These show how the runbook's blocks behave: with a root-only path, with a tool
that no step installs, on a second run, with a missing input, with a check that fails,
and before a change that can lock the owner out.

Blocks that change things run for real inside a throwaway "fake root": absolute paths are
rewritten into a temporary folder, `sudo` and the system tools are fakes, and ordinary
tools (cp, sed, grep, tee) are real. So nothing on this machine can change.

Fakes cannot show SELinux, package file owners, boot order or real RHEL 9 versions. Only
a real host shows those. Fictional fixtures only (S12). Standard-library unittest.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import test_runbook_structure as runbook  # sibling module: tests/unit is the test root
import test_setup_script_sync as sync

REPO = Path(__file__).resolve().parents[2]
SYSTEM = REPO / "deploy" / "system"


def _commands(step: int, index: int = 1) -> str:
    found = runbook._steps()[step - 1].parts["Commands (run as admin)"]
    return str(runbook._fenced(found, "bash")[index - 1])


def _verify(step: int, index: int = 1) -> str:
    return str(
        runbook._fenced(runbook._steps()[step - 1].parts["Verify"], "bash")[index - 1]
    )


def _host_blocks() -> list[tuple[int, str]]:
    """Every block the runbook has you type on the host."""
    return [
        (b.step, b.text)
        for b in sync._blocks()
        if b.kind in ("run_host", "run_verify")
        or (b.kind == "show_manual" and "sudo " in b.text)
    ]


# ---- reading shell text --------------------------------------------------------------

ROOT_SHELL_RE = re.compile(r"sudo sh -c '\n(.*?)\n'", re.DOTALL)


def _segments(block: str) -> list[str]:
    """The simple commands of a block, roughly. Text run by `sudo sh -c` counts as sudo."""
    text = ROOT_SHELL_RE.sub("", block)
    # Quoted text and ${...} are data, not commands.
    text = re.sub(r"\$\{[^}]*\}", "", text)
    text = re.sub(r"'[^']*'|\"[^\"]*\"", lambda m: m[0] if "$(" in m[0] else "''", text)
    text = text.replace("$(", "\n").replace(">&", ">+")
    parts = re.split(r"\|\||&&|[;|&\n{}()]", text)
    out = []
    for part in parts:
        part = part.strip().strip('"')
        part = re.sub(r"^(?:(?:if|then|else|do|fi|done|!)(?:\s+|$))+", "", part)
        part = re.sub(r"^(?:\w+=\S*\s+)+", "", part)
        if part and not re.match(r"^\w+=", part):
            out.append(part)
    return out


def _command_word(segment: str) -> str:
    words = segment.split()
    if words and words[0] == "sudo":
        words = words[1:]
        if words and words[0] == "-u":
            words = words[2:]
        elif words and words[0].startswith("-"):
            return "sudo"
    return words[0] if words else ""


# Folders and files that a normal account cannot read on a RHEL-compatible 9 host, or
# that this setup closes to it. The owner and mode on a real host decide; this list is
# what the repository knows.
ROOT_ONLY = (
    "/etc/ssh/sshd_config",
    "/etc/polkit-1/rules.d",
    "/etc/polaris",
    "/var/lib/pgsql",
    "/var/lib/polaris",
    "/var/lib/claude-svc",
    "/var/log/squid",
    "/home/ops-agent",
)


def unprivileged_uses(block: str) -> list[str]:
    bad = []
    block = re.sub(r"s\|[^|\n]*\|[^|\n]*\|", "s|x|y|", block)  # sed text is not a path
    for segment in _segments(block.replace("'", "")):
        redirect = re.search(r">+\s*(\S+)", segment)
        if redirect and redirect.group(1).strip('"').startswith(ROOT_ONLY):
            bad.append(
                segment
            )  # the admin's own shell opens a redirect, even with sudo
        elif any(path in segment for path in ROOT_ONLY) and not segment.startswith(
            ("sudo ", "echo ", "ssh ")
        ):
            bad.append(segment)
    return bad


class RootOnlyPathTest(unittest.TestCase):
    def test_no_block_touches_a_root_only_path_without_sudo(self) -> None:
        for step, block in _host_blocks():
            with self.subTest(step=step):
                self.assertEqual(unprivileged_uses(ROOT_SHELL_RE.sub("", block)), [])

    def test_the_preconditions_in_the_text_use_sudo_too(self) -> None:
        for step in runbook._steps():
            for line in step.parts.get("STOP AND CHECK", "").splitlines():
                with self.subTest(step=step.number, line=line):
                    self.assertNotRegex(line, r"`(grep|cat|ls|stat)\b[^`]*/etc/ssh/")

    def test_the_checker_catches_a_bare_read_and_a_redirect(self) -> None:
        for bad in (
            "grep -n x /etc/ssh/sshd_config",
            "ls -Z /etc/polkit-1/rules.d/x",
            "test -f /var/lib/pgsql/data/PG_VERSION",
            "sudo cat x > /etc/ssh/sshd_config.d/a",
        ):
            with self.subTest(command=bad):
                self.assertTrue(unprivileged_uses(bad))


# Commands a minimal RHEL-compatible 9 install has before step 1. From knowledge of the
# distribution, not from a test on a host: a real host is the proof.
BASE_COMMANDS = frozenset(
    [
        "[",
        "awk",
        "cat",
        "cd",
        "chmod",
        "chown",
        "cp",
        "curl",
        "cut",
        "date",
        "dnf",
        "echo",
        "false",
        "for",
        "getent",
        "gpasswd",
        "grep",
        "groupadd",
        "groupdel",
        "head",
        "hostnamectl",
        "id",
        "install",
        "journalctl",
        "kill",
        "ls",
        "mkdir",
        "passwd",
        "ps",
        "printf",
        "restorecon",
        "rm",
        "rmdir",
        "sed",
        "semodule",
        "sh",
        "sleep",
        "sort",
        "ss",
        "stat",
        "sudo",
        "systemctl",
        "systemd-analyze",
        "systemd-tmpfiles",
        "tail",
        "tee",
        "test",
        "true",
        "uniq",
        "uptime",
        "useradd",
        "userdel",
        "usermod",
        "wc",
        "ausearch",
        "getenforce",
        "find",
        "mktemp",
        ".",
        "ssh-keygen",
        "setpriv",
        "command",
        "gpg",
        "readlink",
        "rpm",
        "logrotate",
        "chk",
        "sshd",
        "visudo",  # part of the sudo package
    ]
)
# command -> the package a step must install first
PACKAGE_COMMANDS = {
    "needs-restarting": "dnf-utils",
    "claude": "claude-code",
    "postgresql-setup": "postgresql-server",
    "psql": "postgresql-server",
    "squid": "squid",
    "nft": "nftables",
    "firewall-cmd": "firewalld",
    "pkaction": "polkit",
    "pkcheck": "polkit",
}
# folder -> the package that creates it; no command check can see a path
PACKAGE_PATHS = {"/etc/polkit-1/": "polkit"}
PACKAGE_UNITS = {
    "firewalld": "firewalld",
    "squid": "squid",
    "postgresql": "postgresql-server",
    "polkit": "polkit",
}


def provisioning_problems(blocks: list[tuple[int, str]]) -> list[str]:
    installed: set[str] = set()
    users = {"root", "admin"}
    problems = []
    for step, block in blocks:
        # `sudo sh -c` text is checked too, after the commands around it.
        inner = "\n".join(ROOT_SHELL_RE.findall(block))
        for segment in _segments(block) + _segments(inner):
            for path, package in PACKAGE_PATHS.items():
                if path in segment and package not in installed:
                    problems.append(f"step {step}: {path} before {package}")
            word = _command_word(segment)
            if word.startswith("-") or not re.match(r"^[\w.\[-]+$", word):
                continue
            if word in PACKAGE_COMMANDS:
                if PACKAGE_COMMANDS[word] not in installed:
                    problems.append(f"step {step}: {word} before its package")
            elif word not in BASE_COMMANDS:
                problems.append(f"step {step}: unknown command {word}")
            if " dnf " in segment and " install " in segment:
                installed.update(segment.split(" install ", 1)[1].split())
                if "postgresql-server" in installed:
                    users.add("postgres")
            enable = re.search(r"systemctl (?:enable --now|start) (\w+)$", segment)
            needs = PACKAGE_UNITS.get(enable.group(1)) if enable else None
            if needs and needs not in installed:
                problems.append(f"step {step}: {needs} not installed before enable")
            made = re.search(r"(?:useradd|groupadd) .*?([\w-]+)$", segment)
            if made:
                users.add(made.group(1))
            owners = (
                re.findall(r" -[og] ([a-z][\w-]*)", segment)
                if " install " in segment
                else []
            )
            owners += re.findall(r"^sudo -u ([\w-]+)", segment)
            for name in owners:
                if name not in users:
                    problems.append(f"step {step}: user {name} before it exists")
    return problems


class ProvisioningOrderTest(unittest.TestCase):
    def test_every_command_and_account_exists_when_it_is_used(self) -> None:
        self.assertEqual(provisioning_problems(_host_blocks()), [])

    def test_the_checker_catches_a_missing_package_and_account(self) -> None:
        for bad in (
            "sudo systemctl enable --now firewalld",
            "sudo firewall-cmd --list-all",
            "sudo -u nobody-yet true",
            "frobnicate --all",
            "pkaction --version",
            "sudo stat -c %a /etc/polkit-1/rules.d",
            "sudo systemctl start polkit",
            "sudo sh -c '\npkcheck --version\n'",
        ):
            with self.subTest(command=bad):
                self.assertTrue(provisioning_problems([(1, bad)]))


# ---- the fake root -------------------------------------------------------------------

FAKES = {
    "sudo": 'if [ "$1" = -u ]; then shift 2; fi\nexec "$@"',
    "id": 'if [ "$1" = -un ]; then echo admin; else echo 990; fi',
    "install": """a=()
while [ $# -gt 0 ]; do
  case "$1" in -o|-g) shift 2 ;; *) a+=("$1"); shift ;; esac
done
exec "$REAL_INSTALL" "${a[@]}\"""",
    "getent": 'grep -qx "$1 $2" "$FAKE/accounts" 2>/dev/null',
    "groupadd": """n="${@: -1}"
! grep -qx "group $n" "$FAKE/accounts" 2>/dev/null || exit 9
echo "group $n" >> "$FAKE/accounts\"""",
    "useradd": """n="${@: -1}"
! grep -qx "passwd $n" "$FAKE/accounts" 2>/dev/null || exit 9
echo "passwd $n" >> "$FAKE/accounts\"""",
    "postgresql-setup": """d="$FAKE/var/lib/pgsql/data"
[ ! -e "$d/PG_VERSION" ] || exit 1
mkdir -p "$d"
echo 16 > "$d/PG_VERSION"
echo stock-hba > "$d/pg_hba.conf"
echo stock-ident > "$d/pg_ident.conf"
echo '# stock' > "$d/postgresql.conf\"""",
    "psql": """case "$*" in
*-Atc*) [ ! -e "$FAKE/role" ] || echo 1 ;;
*) [ ! -e "$FAKE/role" ] || exit 3; cat >/dev/null; touch "$FAKE/role" ;;
esac""",
    "needs-restarting": 'exit "${REBOOT_RC:-0}"',
    "firewall-cmd": """echo "$*" >> "$FAKE/firewall.log"
case "$*" in
--get-active-zones) printf '%s\\n  interfaces: eth0\\n' "${ZONE:-public}" ;;
*--list-services) echo "ssh cockpit" ;;
esac""",
    # -t accepts unless SSHD_RC says otherwise. -T reports what the given config includes.
    "sshd": """f=""
for ((i = 1; i <= $#; i++)); do
  if [ "${!i}" = -f ]; then j=$((i + 1)); f="${!j}"; fi
done
case "$1" in
-t) exit "${SSHD_RC:-0}" ;;
-T)
  dir=$(sed -n 's|^Include \\(.*\\)/\\*\\.conf$|\\1|p' "$f")
  [ -z "${SSHD_NO_ADMIN:-}" ] || { echo 'allowusers ops-agent'; exit 0; }
  cat "$dir"/*.conf | awk '$1 == "AllowUsers" { for (i = 2; i <= NF; i++) print "allowusers " $i }
    $1 == "PasswordAuthentication" { print "passwordauthentication " $2 }
    $1 == "PermitRootLogin" { print "permitrootlogin " $2 }'
  ;;
esac""",
    "systemctl": 'echo "$*" >> "$FAKE/systemctl.log"',
    "dnf": "true",
    "usermod": "true",
    "passwd": "true",
    "chown": "true",
    "chmod": "true",
    "restorecon": "true",
}


class FakeRoot:
    """A temporary folder that stands for the host's file system."""

    def __init__(self, case: unittest.TestCase) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="polaris-first-run-")
        case.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.bin = self.root / "fakebin"
        self.home = self.root / "home" / "admin"
        self.deploy = self.root / "deploy"
        shutil.copytree(SYSTEM, self.deploy)
        for folder in (self.bin, self.home, self.root / "tmp"):
            folder.mkdir(parents=True)
        for name, body in FAKES.items():
            path = self.bin / name
            path.write_text(f"#!/usr/bin/env bash\n{body}\n", encoding="utf-8")
            path.chmod(0o755)

    def path(self, name: str) -> Path:
        return self.root / name.lstrip("/")

    def write(self, name: str, text: str) -> Path:
        path = self.path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def read(self, name: str) -> str:
        path = self.path(name)
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def run(
        self, block: str, *, by_hand: bool = False, **env: str
    ) -> subprocess.CompletedProcess[str]:
        """As the script runs a block (stop at the first failure), or as pasted by hand."""
        text = re.sub(
            r"(?<![\w.$}/])/(etc|var|home|srv|run|root|opt)(?![\w-])",
            rf"{self.root}/\1",
            block,
        )
        flags = [] if by_hand else ["-euo", "pipefail"]
        real_install = shutil.which("install")
        assert real_install
        full = {
            "PATH": f"{self.bin}:{os.environ['PATH']}",
            "HOME": str(self.home),
            "D": str(self.deploy),
            "FAKE": str(self.root),
            "TMPDIR": str(self.root / "tmp"),
            "REAL_INSTALL": real_install,
            "LC_ALL": "C",
            **env,
        }
        return subprocess.run(
            ["bash", *flags, "-c", text],
            cwd=self.root,
            env=full,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )


class SecondRunTest(unittest.TestCase):
    """A block that stopped half way, or is run again, must finish and keep the backups."""

    def test_the_users_block_resumes_after_a_partial_run(self) -> None:
        host = FakeRoot(self)
        host.write("accounts", "group polaris-read\npasswd polaris\n")
        done = host.run(_commands(5))
        self.assertEqual(done.returncode, 0, done.stderr)
        accounts = host.read("accounts")
        for line in ("group polaris-job", "passwd claude-svc", "passwd ops-agent"):
            self.assertIn(line, accounts)

    def test_the_database_block_runs_twice_and_keeps_the_original_backups(self) -> None:
        for by_hand in (False, True):
            with self.subTest(by_hand=by_hand):
                host = FakeRoot(self)
                for _ in range(2):
                    done = host.run(_commands(7), by_hand=by_hand)
                    self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                data = "/var/lib/pgsql/data"
                self.assertEqual(host.read(f"{data}/pg_hba.conf.orig"), "stock-hba\n")
                self.assertEqual(
                    host.read(f"{data}/pg_ident.conf.orig"), "stock-ident\n"
                )
                self.assertEqual(
                    host.read(f"{data}/postgresql.conf").count(
                        "include 'polaris.conf'"
                    ),
                    1,
                )


class PolkitPackageTest(unittest.TestCase):
    """S1 + S11: step 14 must work on a host that has no polkit yet (T-390).

    A minimal install has no polkit, so /etc/polkit-1/rules.d does not exist. The fake
    `dnf` makes that folder only when it is asked to install polkit.
    """

    FAKE_DNF = (
        'echo "$*" >> "$FAKE/dnf.log"\n'
        'case " $* " in *" install polkit "*) mkdir -p "$FAKE/etc/polkit-1/rules.d" ;; esac'
    )
    RULE = "/etc/polkit-1/rules.d/50-polaris-jobs.rules"

    def test_step_14_installs_polkit_first_and_runs_twice(self) -> None:
        for by_hand in (False, True):
            with self.subTest(by_hand=by_hand):
                host = FakeRoot(self)
                (host.bin / "dnf").write_text(
                    f"#!/usr/bin/env bash\n{self.FAKE_DNF}\n", encoding="utf-8"
                )
                for _ in range(2):
                    done = host.run(_commands(14), by_hand=by_hand)
                    self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                    self.assertEqual(done.stderr, "")
                self.assertNotEqual(host.read(self.RULE), "")
                self.assertIn(
                    "--setopt=install_weak_deps=False install polkit",
                    host.read("dnf.log"),
                )
                self.assertIn("start polkit", host.read("systemctl.log"))

    def test_the_journal_is_read_after_polkit_has_been_asked(self) -> None:
        """polkitd logs only once it runs, so an earlier read can show nothing."""
        check = _verify(14)
        self.assertIn("systemctl is-active polkit\n", check)
        self.assertLess(check.index("pkcheck"), check.index("journalctl -u polkit"))


class MissingInputTest(unittest.TestCase):
    """A missing key or folder must stop the block, not write an empty file."""

    KEYS = "/home/ops-agent/.ssh/authorized_keys"
    OLD = "restrict,pty ssh-ed25519 AAAAold\n"

    def test_a_missing_or_wrong_public_key_leaves_authorized_keys_alone(self) -> None:
        for label, content in (("missing", None), ("not a key", "hello\n")):
            for by_hand in (False, True):
                with self.subTest(key=label, by_hand=by_hand):
                    host = FakeRoot(self)
                    host.write(self.KEYS, self.OLD)
                    if content is not None:
                        host.write("/home/admin/ops-agent.pub", content)
                    done = host.run(sync_block(11, 2), by_hand=by_hand)
                    self.assertNotEqual(done.returncode, 0, done.stdout)
                    self.assertEqual(host.read(self.KEYS), self.OLD)

    def test_a_good_public_key_is_installed(self) -> None:
        keygen = shutil.which("ssh-keygen")
        if keygen is None:
            self.skipTest("ssh-keygen not available")
        host = FakeRoot(self)
        key = host.home / "k"
        subprocess.run(
            [
                keygen,
                "-q",
                "-t",
                "ed25519",
                "-N",
                "",
                "-C",
                "owner@example.com",
                "-f",
                str(key),
            ],
            check=True,
        )
        shutil.copy(f"{key}.pub", host.home / "ops-agent.pub")
        host.path("/home/ops-agent").mkdir(parents=True)
        done = host.run(sync_block(11, 2))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        data = (host.home / "k.pub").read_text(encoding="utf-8").split()[1]
        self.assertIn(f"restrict,pty ssh-ed25519 {data}\n", host.read(self.KEYS))
        self.assertFalse((host.home / "ops-agent.pub").exists())

    def test_the_key_search_refuses_an_empty_key(self) -> None:
        host = FakeRoot(self)
        host.write(self.KEYS, "restrict,pty ssh-ed25519\n")
        line = next(ln for ln in _verify(11).splitlines() if ln.startswith("KEY="))
        done = host.run(line, by_hand=True)
        self.assertNotIn("authorized_keys", done.stdout)
        self.assertIn("NO KEY", done.stdout)


def sync_block(step: int, index: int) -> str:
    """A print-only host block (the runbook numbers it after the owner's own blocks)."""
    return next(
        b.text
        for b in sync._blocks()
        if b.kind == "show_manual" and b.step == step and b.index == index
    )


class SshLockoutTest(unittest.TestCase):
    """S9/S11: the live SSH files change only after the new ones pass a check."""

    DROPINS = "/etc/ssh/sshd_config.d"

    def _host(self) -> FakeRoot:
        host = FakeRoot(self)
        host.write(
            "/etc/ssh/sshd_config",
            f"Include {host.root}{self.DROPINS}/*.conf\n",
        )
        host.write(f"{self.DROPINS}/50-redhat.conf", "X11Forwarding yes\n")
        return host

    def _live(self, host: FakeRoot) -> dict[str, str]:
        folder = host.path(self.DROPINS)
        return {p.name: p.read_text(encoding="utf-8") for p in folder.iterdir()}

    def _reloaded(self, host: FakeRoot) -> bool:
        return "reload sshd" in host.read("systemctl.log")

    def test_good_files_are_installed_and_sshd_reloads(self) -> None:
        for by_hand in (False, True):
            with self.subTest(by_hand=by_hand):
                host = self._host()
                for _ in range(2):
                    done = host.run(_commands(12), by_hand=by_hand)
                    self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn(
                    "AllowUsers admin ops-agent",
                    self._live(host)["10-polaris-allowusers.conf"],
                )
                self.assertIn("00-polaris-hardening.conf", self._live(host))
                self.assertTrue(self._reloaded(host))
                self.assertEqual(list(host.path("/tmp").iterdir()), [])

    def test_a_failed_check_changes_no_live_file(self) -> None:
        cases = {
            "sshd rejects the files": {"SSHD_RC": "1"},
            "admin not in allowusers": {"SSHD_NO_ADMIN": "1"},
            "D not set": {"D": "/nonexistent"},
        }
        for label, env in cases.items():
            for by_hand in (False, True):
                with self.subTest(case=label, by_hand=by_hand):
                    host = self._host()
                    host.write(
                        f"{self.DROPINS}/10-polaris-allowusers.conf",
                        "AllowUsers admin ops-agent\n",
                    )
                    before = self._live(host)
                    done = host.run(_commands(12), by_hand=by_hand, **env)
                    self.assertNotEqual(done.returncode, 0, done.stdout)
                    self.assertEqual(self._live(host), before)
                    self.assertFalse(self._reloaded(host))

    def test_an_include_that_cannot_be_redirected_is_refused(self) -> None:
        host = self._host()
        host.write("/etc/ssh/sshd_config", "Include sshd_config.d/*.conf\n")
        done = host.run(_commands(12))
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse(self._reloaded(host))


class FirewallTest(unittest.TestCase):
    """S9: rules for `public` mean nothing if the interface is in another zone."""

    def test_another_active_zone_stops_the_step_before_any_change(self) -> None:
        for by_hand in (False, True):
            with self.subTest(by_hand=by_hand):
                host = FakeRoot(self)
                done = host.run(_commands(9), by_hand=by_hand, ZONE="internal")
                self.assertNotEqual(done.returncode, 0, done.stdout)
                self.assertNotRegex(host.read("firewall.log"), r"--(add|remove)-")

    def test_the_public_zone_is_narrowed_to_ssh(self) -> None:
        host = FakeRoot(self)
        done = host.run(_commands(9))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("--remove-service=cockpit", host.read("firewall.log"))


class ExitStatusTest(unittest.TestCase):
    def test_a_needed_reboot_is_not_a_failure_but_an_error_is(self) -> None:
        line = next(
            ln for ln in _commands(4, 2).splitlines() if "needs-restarting" in ln
        )
        host = FakeRoot(self)
        for code, ok in (("0", True), ("1", True), ("2", False)):
            with self.subTest(exit=code):
                done = host.run(f"{line}\necho next", REBOOT_RC=code)
                self.assertEqual("next" in done.stdout, ok, done.stderr)

    def test_no_check_prints_a_passing_line_when_its_commands_fail(self) -> None:
        """Every `sudo` fails and nothing else exists: no output may look like success."""
        for step in runbook._steps():
            expected = set(
                "\n".join(runbook._fenced(step.parts["Expected output"], "text")).split(
                    "\n"
                )
            )
            for block in runbook._fenced(step.parts["Verify"], "bash"):
                if re.search(r"@example-host\b", block):
                    continue
                with self.subTest(step=step.number):
                    printed = set(self._run_with_everything_failing(block))
                    # "exit 1" is a refusal the check wants. On its own it cannot be
                    # told from a broken sudo; the "exit 0" line beside it can.
                    passing = {ln for ln in expected if not ln.endswith(": exit 1")}
                    self.assertEqual(printed & passing, set())

    def _run_with_everything_failing(self, block: str) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            for tool in (
                "bash",
                "cat",
                "wc",
                "grep",
                "awk",
                "head",
                "tail",
                "cut",
                "sort",
            ):
                real = shutil.which(tool)
                assert real, tool
                (Path(tmp) / tool).symlink_to(real)
            sudo = Path(tmp) / "sudo"
            sudo.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
            sudo.chmod(0o755)
            done = subprocess.run(
                [str(Path(tmp) / "bash"), "-c", block],
                cwd=tmp,
                env={"PATH": tmp, "HOME": tmp, "LC_ALL": "C"},
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            return [ln for ln in done.stdout.splitlines() if ln]


class PrivilegedCallerTest(unittest.TestCase):
    """polkit refuses `--detail` from anyone but root; systemctl may prompt."""

    def test_pkcheck_with_details_is_called_by_root(self) -> None:
        for step, block in _host_blocks():
            outside = ROOT_SHELL_RE.sub("", block)
            with self.subTest(step=step):
                self.assertNotIn("pkcheck", outside)
        self.assertIn("pkcheck", ROOT_SHELL_RE.search(_verify(14)).group(1))  # type: ignore[union-attr]

    def test_the_subject_is_shown_to_be_polaris(self) -> None:
        self.assertIn("ps -o user= -p", _verify(14))
        self.assertIn("--reuid=polaris", _verify(14))

    def test_systemctl_as_a_service_user_never_prompts(self) -> None:
        for step, block in _host_blocks():
            for line in block.splitlines():
                if re.match(r"sudo -u \S+ systemctl ", line):
                    with self.subTest(step=step, line=line):
                        self.assertIn("--no-ask-password", line)


class ScriptPauseTest(unittest.TestCase):
    """The script's own prompts come after the thing they ask about."""

    def test_step_3_confirms_after_it_shows_the_login_test(self) -> None:
        body = sync._step_bodies()[3]
        self.assertLess(body.index("show_verify 3 1"), body.index("ack_stop_and_check"))

    def test_step_4_stops_for_a_reboot_before_its_check(self) -> None:
        body = sync._step_bodies()[4]
        self.assertLess(body.index("run_host 4 2"), body.index("stop_if_reboot_needed"))
        self.assertLess(
            body.index("stop_if_reboot_needed"), body.index("run_verify 4 1")
        )

    def test_a_verify_only_run_starts_no_job_unit(self) -> None:
        body = sync._step_bodies()[14]
        guard = body.index('[ "$MODE" = verify ]')
        self.assertLess(guard, body.index("run_verify 14 2"))

    def test_step_10_says_to_check_again_after_a_restart(self) -> None:
        self.assertIn("--verify --only 10", sync._step_bodies()[10])
        self.assertIn("systemctl is-active polaris-egress.service", _verify(10))


if __name__ == "__main__":
    unittest.main()
