"""Behaviour of deploy/system/agent-ops/agent-ops, the ops agent's only root power (S11).

The script calls every program by absolute path, on purpose. So these tests run a
temporary COPY in which those paths point at fakes inside a throwaway folder. Each rewrite
is asserted, so a renamed path cannot silently leave a test running the real program. The
fakes only record their arguments, except where a test needs real behaviour (`find`,
`rm`, `stat`, `date`). Nothing here needs root or changes the machine.

This proves what the script asks for and what it refuses. It does NOT prove what the real
programs do on RHEL-compatible 9, what sudo allows, or the ownership of the installed
files. Those are checked on the host (runbook steps 17 and 18, then the M0 exit test).

Fictional fixtures only (S12). Standard-library unittest.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from typing import ClassVar

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "deploy" / "system" / "agent-ops" / "agent-ops"
SUDOERS = REPO / "deploy" / "system" / "sudoers" / "polaris-ops-agent"

VERBS = (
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

DISK_PATHS = (
    "/home",
    "/srv/polaris/mirrors",
    "/srv/polaris/jobs",
    "/var/log",
    "/var/log/journal",
    "/var/lib/pgsql",
    "/var/lib/claude-svc",
    "/var/spool/squid",
    "/var/cache/dnf",
)

IDLE_CHECK = (
    "systemctl --no-pager list-units --no-legend --plain "
    "--state=active,activating,deactivating,reloading polaris-job@*"
)

# Every program the script may run, by the path it must use.
FAKED = {
    "systemctl": "/usr/bin/systemctl",
    "journalctl": "/usr/bin/journalctl",
    "logrotate": "/usr/sbin/logrotate",
    "df": "/usr/bin/df",
    "free": "/usr/bin/free",
    "du": "/usr/bin/du",
    "dnf": "/usr/bin/dnf",
    "systemd-run": "/usr/bin/systemd-run",
    "setpriv": "/usr/bin/setpriv",
}
REAL = {
    "find": "/usr/bin/find",
    "rm": "/usr/bin/rm",
    "stat": "/usr/bin/stat",
    "date": "/usr/bin/date",
}

LOG = 'printf \'%s\\n\' "${0##*/} $*" >> "@LOG@"'
BODIES = {
    "systemctl": LOG
    + """
case " $* " in
*" list-units "*)
  [ ! -e "@CTL@/idle-check-fails" ] || exit 1
  [ ! -e "@CTL@/job-active" ] || echo 'example-job-unit loaded active running x'
  ;;
*"--property=LoadState --value"*)
  if [ -e "@CTL@/polaris-loaded" ]; then echo loaded; else echo not-found; fi
  ;;
esac""",
    # setpriv is faked: record the identity asked for, then run the rest unchanged.
    "setpriv": LOG
    + """
while [ $# -gt 0 ] && [ "$1" != -- ]; do shift; done
shift
exec "$@\"""",
}


class Host:
    """A temporary folder standing for the host, with a rewritten copy of the script."""

    def __init__(self, case: unittest.TestCase) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="polaris-agent-ops-")
        case.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.log = self.root / "calls.log"
        self.ctl = self.root / "ctl"
        self.bin = self.root / "bin"
        self.etc = self.root / "etc" / "polaris"
        self.jobs = self.root / "srv" / "polaris" / "jobs"
        for folder in (self.ctl, self.bin, self.etc, self.jobs):
            folder.mkdir(parents=True)
        for name in FAKED:
            path = self.bin / name
            body = BODIES.get(name, LOG)
            body = body.replace("@LOG@", str(self.log)).replace("@CTL@", str(self.ctl))
            path.write_text(f"#!/usr/bin/bash\n{body}\n", encoding="utf-8")
            path.chmod(0o755)
        self.script = self.root / "agent-ops"
        self.script.write_text(self._rewritten(case), encoding="utf-8")
        self.script.chmod(0o755)

    def _rewritten(self, case: unittest.TestCase) -> str:
        text = SCRIPT.read_text(encoding="utf-8")
        shebang, _, body = text.partition("\n")

        def swap(old: str, new: str) -> None:
            nonlocal body
            case.assertIn(old, body, f"the script no longer contains {old!r}")
            body = body.replace(old, new)

        block = "readonly DISK_PATHS=(\n" + "".join(f"  {p}\n" for p in DISK_PATHS)
        swap(block + ")\n", f"readonly DISK_PATHS=(\n  {self.jobs}\n  /no/such\n)\n")
        for name, real in FAKED.items():
            swap(real, str(self.bin / name))
        swap("/etc/polaris/", f"{self.etc}/")
        swap(
            "readonly JOBS_DIR=/srv/polaris/jobs\n", f"readonly JOBS_DIR={self.jobs}\n"
        )
        swap("readonly ROOT_UID=0\n", f"readonly ROOT_UID={os.getuid()}\n")
        return f"{shebang}\n{body}"

    def run(self, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(self.script), *args],
            cwd=self.root,
            env={"PATH": "/usr/bin:/bin", "HOME": str(self.root), **env},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

    def calls(self) -> list[str]:
        if not self.log.exists():
            return []
        text = self.log.read_text(encoding="utf-8")
        return text.replace(f"{self.root}", "").splitlines()

    def flag(self, name: str) -> None:
        (self.ctl / name).touch()

    def permit(self, age: int = 0, mode: int = 0o600) -> Path:
        path = self.etc / "agent-ops.permit-security-updates"
        path.touch()
        path.chmod(mode)
        stamp = time.time() - age
        os.utime(path, (stamp, stamp))
        return path

    def retention(self, text: str, mode: int = 0o644) -> Path:
        path = self.etc / "agent-ops.clean-jobs-days"
        path.write_text(text, encoding="utf-8")
        path.chmod(mode)
        return path

    def job(self, name: str, days_old: float) -> Path:
        path = self.jobs / name
        path.mkdir()
        (path / "result.json").write_text("{}", encoding="utf-8")
        stamp = time.time() - days_old * 86400
        os.utime(path, (stamp, stamp))
        return path


class ArgumentTest(unittest.TestCase):
    """S11: one fixed word, or nothing happens."""

    BAD: ClassVar[list[tuple[str, ...]]] = [
        (),
        ("",),
        ("status", "extra"),
        ("status", "status"),
        ("Status",),
        (" status",),
        ("status ",),
        ("status\n",),
        ("status;id",),
        ("status && id",),
        ("status|id",),
        ("$(id)",),
        ("`id`",),
        ("*",),
        ("restart-*",),
        ("--help",),
        ("-x",),
        ("../status",),
        ("shell",),
    ]

    def test_anything_but_one_known_verb_is_refused_and_runs_nothing(self) -> None:
        host = Host(self)
        for args in self.BAD:
            with self.subTest(args=args):
                done = host.run(*args)
                self.assertEqual(done.returncode, 64, done.stderr)
                self.assertEqual(host.calls(), [])
                self.assertEqual(done.stdout, "")

    def test_the_argument_is_never_echoed_back(self) -> None:
        done = Host(self).run("$(echo marker-4711)")
        self.assertNotIn("marker-4711", done.stdout + done.stderr)

    def test_a_poisoned_environment_changes_nothing(self) -> None:
        host = Host(self)
        evil = host.root / "evil"
        evil.mkdir()
        mark = host.root / "evil-ran"
        for name in ("systemctl", "stat", "bash"):
            (evil / name).write_text(f"#!/bin/sh\ntouch {mark}\n", encoding="utf-8")
            (evil / name).chmod(0o755)
        env_file = evil / "env.sh"
        env_file.write_text(f"touch {mark}\n", encoding="utf-8")
        done = host.run(
            "status",
            PATH=str(evil),
            BASH_ENV=str(env_file),
            ENV=str(env_file),
            PAGER=str(evil / "bash"),
            SYSTEMD_PAGER=str(evil / "bash"),
            **{"BASH_FUNC_exit%%": f"() {{ touch {mark}; }}"},
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse(mark.exists(), "something from the caller's environment ran")


class VerbTest(unittest.TestCase):
    def ok(self, host: Host, verb: str) -> subprocess.CompletedProcess[str]:
        done = host.run(verb)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done

    def test_status_reads_state_and_prints_no_log_lines(self) -> None:
        host = Host(self)
        self.ok(host, "status")
        self.assertEqual(
            host.calls(),
            [
                (
                    "systemctl --no-pager show --property=Id,LoadState,ActiveState "
                    "polaris.service squid.service postgresql.service"
                ),
                "df -h -- / /var /home /srv",
                "free -h",
            ],
        )

    def test_restarts_name_exactly_one_unit(self) -> None:
        for verb, unit in (
            ("restart-proxy", "squid.service"),
            ("restart-postgres", "postgresql.service"),
        ):
            with self.subTest(verb=verb):
                host = Host(self)
                self.ok(host, verb)
                self.assertEqual(
                    host.calls(), [IDLE_CHECK, f"systemctl --no-pager restart {unit}"]
                )

    def test_restart_polaris_says_not_installed_until_it_exists(self) -> None:
        host = Host(self)
        done = host.run("restart-polaris")
        self.assertEqual(done.returncode, 1)
        self.assertIn("not installed", done.stdout + done.stderr)
        self.assertNotIn("systemctl --no-pager restart polaris.service", host.calls())
        host.flag("polaris-loaded")
        self.ok(host, "restart-polaris")
        self.assertEqual(
            host.calls()[-1], "systemctl --no-pager restart polaris.service"
        )

    def test_an_active_job_or_a_failed_check_blocks_every_guarded_verb(self) -> None:
        guarded = (
            "restart-polaris",
            "restart-proxy",
            "restart-postgres",
            "clean-jobs",
            "security-updates",
        )
        for flag in ("job-active", "idle-check-fails"):
            for verb in guarded:
                with self.subTest(flag=flag, verb=verb):
                    host = Host(self)
                    host.flag(flag)
                    host.flag("polaris-loaded")
                    host.retention("1\n")
                    old = host.job("old-job", 30)
                    permit = host.permit()
                    done = host.run(verb)
                    self.assertEqual(done.returncode, 1, done.stdout)
                    self.assertTrue(old.is_dir())
                    self.assertTrue(permit.exists(), "a refused run must keep it")
                    for call in host.calls():
                        self.assertNotRegex(call, r"restart |^systemd-run|^dnf|^rm")

    def test_rotate_logs_never_forces_a_rotation(self) -> None:
        host = Host(self)
        self.ok(host, "rotate-logs")
        self.assertEqual(
            host.calls(),
            [
                "journalctl --no-pager --rotate",
                "journalctl --no-pager --vacuum-size=500M",
                "logrotate /etc/logrotate.d/polaris",
            ],
        )

    def test_disk_report_sizes_only_the_listed_paths(self) -> None:
        host = Host(self)
        host.job("example-project-job", 1)
        done = self.ok(host, "disk-report")
        self.assertEqual(host.calls(), ["du -shx -- /srv/polaris/jobs"])
        self.assertIn("absent", done.stdout)
        self.assertNotIn("example-project", done.stdout)

    def test_the_script_lists_the_paths_the_decision_names(self) -> None:
        text = SCRIPT.read_text(encoding="utf-8")
        found = re.search(r"readonly DISK_PATHS=\(\n(.*?)\n\)", text, re.DOTALL)
        assert found
        self.assertEqual(tuple(found.group(1).split()), DISK_PATHS)

    def test_deploy_status_only_says_it_is_not_built(self) -> None:
        host = Host(self)
        done = self.ok(host, "deploy-status")
        self.assertEqual(done.stdout.count("not built yet"), 3)
        self.assertEqual(host.calls(), [])


class SecurityUpdatesTest(unittest.TestCase):
    """S11 + ADR 0004: an update needs a permit that only the owner can make."""

    def refused(self, host: Host) -> None:
        done = host.run("security-updates")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertNotIn("systemd-run", " ".join(host.calls()))

    def test_without_a_permit_nothing_is_installed(self) -> None:
        self.refused(Host(self))

    def test_a_good_permit_gives_exactly_one_run(self) -> None:
        host = Host(self)
        permit = host.permit(age=60)
        done = host.run("security-updates")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertFalse(permit.exists())
        runs = [c for c in host.calls() if c.startswith("systemd-run")]
        self.assertEqual(
            runs,
            [
                (
                    "systemd-run --unit=agent-ops-security-updates --collect --wait --quiet "
                    "-- /bin/dnf -y --security --setopt=*.gpgkey= upgrade"
                )
            ],
        )
        host.log.unlink()
        self.refused(host)

    def test_an_old_future_or_loose_permit_is_refused(self) -> None:
        for age, mode in ((3700, 0o600), (-600, 0o600), (0, 0o620), (0, 0o602)):
            with self.subTest(age=age, mode=oct(mode)):
                host = Host(self)
                host.permit(age=age, mode=mode)
                self.refused(host)

    def test_a_linked_permit_or_a_folder_is_refused(self) -> None:
        host = Host(self)
        target = host.root / "target"
        target.touch()
        path = host.etc / "agent-ops.permit-security-updates"
        path.symlink_to(target)
        self.refused(host)
        path.unlink()
        path.mkdir()
        self.refused(host)

    def test_a_permit_owned_by_someone_else_is_refused(self) -> None:
        host = Host(self)
        host.permit()
        text = host.script.read_text(encoding="utf-8")
        host.script.write_text(
            text.replace(
                f"readonly ROOT_UID={os.getuid()}\n",
                f"readonly ROOT_UID={os.getuid() + 1}\n",
            ),
            encoding="utf-8",
        )
        self.refused(host)


class CleanJobsTest(unittest.TestCase):
    """S11: root's one deletion must not be steerable."""

    def test_only_old_job_folders_go_and_no_name_is_printed(self) -> None:
        host = Host(self)
        host.retention("7\n")
        old = host.job("example-old", 8)
        young = host.job("example-young", 6)
        done = host.run("clean-jobs")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse(old.exists())
        self.assertTrue(young.is_dir())
        self.assertNotIn("example-", done.stdout + done.stderr)
        self.assertIn("deleted 1", done.stdout)

    def test_listing_and_deletion_run_as_polaris(self) -> None:
        host = Host(self)
        host.retention("7\n")
        host.job("example-old", 8)
        self.assertEqual(host.run("clean-jobs").returncode, 0)
        drops = [c for c in host.calls() if c.startswith("setpriv")]
        self.assertGreaterEqual(len(drops), 2)
        for call in drops:
            self.assertIn(
                "setpriv --reuid=polaris --regid=polaris --init-groups "
                "--no-new-privs -- ",
                call,
            )
        source = SCRIPT.read_text(encoding="utf-8")
        for line in source.splitlines():
            if re.search(r"/usr/bin/(find|rm) ", line) and "PERMIT" not in line:
                self.assertIn('"${AS_POLARIS[@]}"', line, line)

    def test_names_that_are_not_job_ids_and_links_are_left_alone(self) -> None:
        host = Host(self)
        host.retention("1\n")
        kept = [
            host.job(name, 30)
            for name in ("Upper", "dot.ted", "-dash", "a" * 65, "with space")
        ]
        outside = host.root / "outside"
        outside.mkdir()
        (outside / "precious").write_text("x", encoding="utf-8")
        (host.jobs / "linked").symlink_to(outside)
        # A newline in a name must not turn into a second, young folder's name.
        young = host.job("example-young", 0)
        kept.append(host.job("x\nexample-young", 30))
        kept.append(young)
        (host.job("example-old", 30) / "inner").symlink_to(outside)
        os.utime(host.jobs / "example-old", (0, 0))
        done = host.run("clean-jobs")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse((host.jobs / "example-old").exists())
        self.assertTrue((outside / "precious").is_file())
        self.assertTrue((host.jobs / "linked").is_symlink())
        for folder in kept:
            self.assertTrue(folder.is_dir(), folder.name)

    def test_a_swapped_jobs_folder_is_refused(self) -> None:
        host = Host(self)
        host.retention("1\n")
        elsewhere = host.root / "elsewhere"
        (elsewhere / "example-old").mkdir(parents=True)
        os.utime(elsewhere / "example-old", (0, 0))
        host.jobs.rmdir()
        host.jobs.symlink_to(elsewhere)
        done = host.run("clean-jobs")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertTrue((elsewhere / "example-old").is_dir())

    def test_a_missing_or_bad_retention_value_deletes_nothing(self) -> None:
        bad = (
            None,
            "",
            "0\n",
            "-1\n",
            "3651\n",
            "99999999999999999999\n",
            "07\n",
            "7 \n",
            "7\n8\n",
            "seven\n",
            "a[$(id)]\n",
        )
        for value in bad:
            with self.subTest(value=value):
                host = Host(self)
                if value is not None:
                    host.retention(value)
                old = host.job("example-old", 4000)
                done = host.run("clean-jobs")
                self.assertEqual(done.returncode, 1, done.stdout)
                self.assertTrue(old.is_dir())

    def test_a_loose_or_linked_retention_file_deletes_nothing(self) -> None:
        host = Host(self)
        old = host.job("example-old", 30)
        host.retention("1\n", mode=0o666)
        self.assertEqual(host.run("clean-jobs").returncode, 1)
        path = host.etc / "agent-ops.clean-jobs-days"
        path.unlink()
        target = host.root / "days"
        target.write_text("1\n", encoding="utf-8")
        path.symlink_to(target)
        self.assertEqual(host.run("clean-jobs").returncode, 1)
        self.assertTrue(old.is_dir())


class StaticTest(unittest.TestCase):
    """S11: rules about the code itself, so a later edit cannot quietly open a door."""

    def setUp(self) -> None:
        self.text = SCRIPT.read_text(encoding="utf-8")
        self.code = "\n".join(
            line for line in self.text.splitlines() if not line.lstrip().startswith("#")
        )

    def test_privileged_mode_shell_and_fails_closed(self) -> None:
        self.assertEqual(self.text.splitlines()[0], "#!/usr/bin/bash -p")
        self.assertIn("set -euo pipefail", self.code)
        self.assertIn("export PATH=/usr/sbin:/usr/bin\n", self.code)
        for setting in ("SYSTEMD_PAGER=cat", "PAGER=cat", "SYSTEMD_PAGERSECURE=1"):
            self.assertIn(setting, self.code)

    def test_nothing_that_could_turn_input_into_a_command(self) -> None:
        for bad in (
            r"\beval\b",
            r"\bsource\b",
            r"^\s*\.\s",
            r"\$@",
            r"\$\*",
            r"\b(sh|bash)\s+-c\b",
            r"\bless\b|\bmore\b|\bvi\b|\bnano\b",
        ):
            with self.subTest(pattern=bad):
                self.assertNotRegex(self.code, re.compile(bad, re.MULTILINE))

    def test_the_argument_reaches_only_the_case_statement(self) -> None:
        uses = [
            line.strip()
            for line in self.code.splitlines()
            if re.search(r"\$\{?1\b", line)
        ]
        # The two `local` lines are helpers' own parameters: a fixed message or path.
        allowed = {'case "$1" in', "local file=$1 meta", "local message=$1"}
        self.assertEqual(set(uses), allowed)

    def test_every_program_is_called_by_absolute_path(self) -> None:
        for name in [*FAKED, *REAL]:
            with self.subTest(program=name):
                pattern = rf"(?:^\s*|[;&|(]\s*|\]\}}\"\s+|--\s+){re.escape(name)}\s"
                self.assertNotRegex(self.code, re.compile(pattern, re.MULTILINE))

    def test_case_labels_and_sudoers_lines_are_the_same_nine_verbs(self) -> None:
        labels = re.findall(r"^  ([a-z-]+)\) ", self.code, re.MULTILINE)
        self.assertEqual(sorted(labels), sorted(VERBS))
        lines = [
            line
            for line in SUDOERS.read_text(encoding="utf-8").splitlines()
            if line.startswith("ops-agent ")
        ]
        prefix = "ops-agent ALL=(root) NOPASSWD: /usr/local/lib/agent-ops/agent-ops "
        self.assertEqual(
            sorted(lines), sorted(prefix + verb for verb in VERBS), "nine exact lines"
        )

    def test_bash_accepts_the_syntax(self) -> None:
        bash = shutil.which("bash")
        assert bash
        done = subprocess.run(
            [bash, "-n", str(SCRIPT)], capture_output=True, text=True, check=False
        )
        self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
