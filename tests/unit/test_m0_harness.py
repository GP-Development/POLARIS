"""Behaviour of tests/invariants/m0.sh, the M0 exit test (S1, S2, S5 early, S7, S9, S11).

The real script only means something on the hardened host. Here a temporary COPY of it
runs with its fixed paths pointed into a throwaway folder and its PATH led by fakes (the
method of test_agent_ops.py). Each rewrite is asserted, so a renamed line cannot leave a
test running against the real machine. `git` is real and talks to local bare repositories
whose hooks play GitHub's refusals.

What this proves: how the script judges evidence. A broken control, a wrong reason, a
missing tool or a skipped check can never become a pass, the token stays out of
arguments, environments and output, and the script cleans up after itself.

What it does NOT prove: that systemd, SELinux, nftables, sudo, Squid, Claude Code or
GitHub behave as the fakes do. Only a run on the host shows that (T-084).

Fictional fixtures only (S12). Standard-library unittest; pytest collects it too.
"""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from typing import ClassVar

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "tests" / "invariants" / "m0.sh"

INVARIANTS = ("S1", "S2", "S5", "S7", "S9", "S11")
# Built at run time, so no token-shaped text is ever in the repository (S12).
TOKEN = "ghs_" + "Z" * 36
# Unit names are joined at run time: written out, the S12 hook reads them as email addresses.
JOB = "polaris-job" + "@"
MANAGED = "example-owner/example-repo"
POLARIS = "example-owner/example-polaris"
VM_ADDRESS = "192.0.2.5"
API_ADDRESS = "192.0.2.10"

WORKFLOW_REFUSAL = (
    "refusing to allow a GitHub App to create or update workflow "
    "`.github/workflows/polaris-m0-probe.yml` without `workflows` permission"
)
PERMISSION_REFUSAL = f"Permission to {POLARIS}.git denied to example-app[bot]."
CHECK_REFUSAL = "Resource not accessible by integration"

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
SUDO_LINES = [
    f"    (root) NOPASSWD: /usr/local/lib/agent-ops/agent-ops {v}" for v in VERBS
]

# Every fake starts with this: record what it was given, so a test can prove the token
# never travelled in an argument or an environment variable.
FAKE_HEADER = """#!{python} -I
import json, os, sys
ROOT = {root!r}
ARGS = sys.argv[1:]
NAME = os.path.basename(sys.argv[0])
with open(os.path.join(ROOT, "calls.jsonl"), "a") as log:
    log.write(json.dumps({{"name": NAME, "args": ARGS, "env": dict(os.environ)}}) + "\\n")
def ctl(name, default=None):
    path = os.path.join(ROOT, "ctl", name)
    if not os.path.exists(path):
        return default
    with open(path) as handle:
        return handle.read()
"""

FAKES = {
    "systemctl": """
dropins = os.path.join(ROOT, "run-systemd")
if "list-units" in ARGS:
    if ctl("idle-check-fails") is not None:
        sys.exit(1)
    if ctl("job-active") is not None:
        print("polaris-job" + "@" + "x.service loaded active running x")
elif "show" in ARGS:
    unit = ARGS[-1]
    mine = os.path.join(dropins, unit + ".d", "90-polaris-m0.conf")
    if "DropInPaths" in ARGS:
        print(" ".join(p for p in [mine, ctl("extra-dropin")] if p and os.path.exists(mine)))
    elif "FragmentPath" in ARGS:
        print(ctl("fragment", "/etc/systemd/system/polaris-job@.service"))
elif "start" in ARGS:
    if ctl("unit-fails") is not None:
        sys.exit(1)
    unit = ARGS[-1]
    with open(os.path.join(dropins, unit + ".d", "90-polaris-m0.conf")) as handle:
        lines = handle.read().splitlines()
    with open(os.path.join(ROOT, "seen-dropin"), "w") as handle:
        handle.write("\\n".join(lines))
    command = [l for l in lines if l.startswith("ExecStart=/")][0].split("=", 1)[1].split()
    out = [l for l in lines if l.startswith("StandardOutput=file:")][0].split("file:", 1)[1]
    probe, mode = command[2], command[3]
    with open(probe) as src, open(os.path.join(ROOT, "seen-probe.py"), "w") as dst:
        dst.write(src.read())
    if ctl("hang") is not None:
        import time
        open(os.path.join(ROOT, "hanging"), "w").close()
        time.sleep(60)
    with open(out, "w") as handle:
        handle.write(ctl("out-" + mode, ""))
    if mode == "s2-direct" and ctl("no-drop") is None:
        count = int(ctl("counter", "0"))
        with open(os.path.join(ROOT, "ctl", "counter"), "w") as handle:
            handle.write(str(count + 3))
""",
    "runuser": """
user = ARGS[ARGS.index("-u") + 1]
rest = ARGS[ARGS.index("--") + 1:]
if user == "claude-svc":
    sys.stdout.write(ctl("out-s1-outside", ""))
    sys.exit(0)
assert user == "ops-agent" and rest[0] == "sudo", rest
rest = rest[1:]
if "-l" in rest:
    sys.stdout.write(ctl("sudo-l", ""))
    sys.exit(0)
command = " ".join(a for a in rest if a != "-n")
allowed = command == "/usr/local/lib/agent-ops/agent-ops deploy-status"
if allowed and ctl("deploy-status-fails") is None:
    print("deployed commit: not built yet (M2)")
elif command.endswith("extra") and ctl("extra-accepted") is not None:
    print("deployed commit: not built yet (M2)")
elif command == "/usr/bin/id" and ctl("id-accepted") is not None:
    print("uid=0(root)")
else:
    print(ctl("sudo-refusal", "sudo: a password is required"), file=sys.stderr)
    sys.exit(1)
""",
    "id": """
print(ctl("groups", "ops-agent"))
""",
    "setpriv": """
rest = ARGS[ARGS.index("--") + 1:]
os.execvp(rest[0], rest)
""",
    "chown": "",
    "pgrep": """
sys.exit(0 if ctl("claude-busy") is not None else 1)
""",
    "ip": """
print(json.dumps([
    {"ifname": "lo", "addr_info": [{"local": "127.0.0.1"}]},
    {"ifname": "eth1", "addr_info": [{"local": "192.0.2.5"}]},
]))
""",
    "nft": """
if ctl("no-nft-table") is not None:
    sys.exit(1)
count = int(ctl("counter", "0"))
rule = {"expr": [{"match": {}}, {"counter": {"packets": count, "bytes": 0}}, {"drop": None}]}
print(json.dumps({"nftables": [{"chain": {"name": "output"}}, {"rule": rule}]}))
""",
    "curl": """
def opt(flag):
    return ARGS[ARGS.index(flag) + 1] if flag in ARGS else None
if opt("-w") == "%{remote_ip}":
    if ctl("unreachable") is not None:
        sys.exit(7)
    sys.stdout.write("192.0.2.10")
    sys.exit(0)
with open(opt("-H")[1:]) as handle:
    header = handle.read()
method = opt("-X")
url = ARGS[-1]
path = url.split("example.invalid", 1)[1].split("?")[0]
if "Bearer ghs_" not in header:
    sys.exit(2)
if ctl("api-down") is not None:
    sys.exit(28)
if path == "/installation/repositories":
    repos = ctl("installed", "example-owner/example-repo").split()
    body = {"total_count": len(repos), "repositories": [{"full_name": r} for r in repos]}
    status = int(ctl("list-status", "200"))
elif path.endswith("/check-runs"):
    status = int(ctl("check-status", "403"))
    body = {"message": ctl("check-message", "Resource not accessible by integration")}
elif path == "/installation/token" and method == "DELETE":
    status = int(ctl("revoke-status", "204"))
    body = {}
else:
    status, body = 404, {"message": "Not Found"}
with open(opt("-o"), "w") as handle:
    json.dump(body, handle)
sys.stdout.write(str(status))
""",
    "git": """
os.execv("@REALGIT@", ["git"] + ARGS)
""",
}

GOOD_S1 = "uid claude-svc\ncontrol opened\nfile denied\nlist denied\ndone\n"
GOOD_DIRECT = "uid claude-svc\ndirect failed:timeout\ndone\n"
GOOD_EGRESS = (
    "uid claude-svc\nproxy-allowed 200\nproxy-other 403\nproxy-ip 403\n"
    "model ok 120 4\ndone\n"
)


def nmap_file(
    address: str = VM_ADDRESS,
    ports: str = "22/open/tcp//ssh///",
    command: str = "nmap -n -Pn -sT -p- -oG m0-scan.gnmap " + VM_ADDRESS,
    age: int = 60,
    ignored: str = "filtered (65534)",
    done: bool = True,
) -> str:
    stamp = time.strftime("%a %b %d %H:%M:%S %Y", time.localtime(time.time() - age))
    text = f"# Nmap 7.95 scan initiated {stamp} as: {command}\n"
    text += f"Host: {address} ()\tStatus: Up\n"
    text += f"Host: {address} ()\tPorts: {ports}\tIgnored State: {ignored}\n"
    if done:
        text += (
            f"# Nmap done at {stamp} -- 1 IP address (1 host up) scanned in 9 seconds\n"
        )
    return text


class Host:
    """A temporary folder standing for the host, with a rewritten copy of the script."""

    def __init__(self, case: unittest.TestCase, missing: tuple[str, ...] = ()) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="polaris-m0-")
        case.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        for folder in (
            "ctl",
            "bin",
            "etc/polaris/secrets",
            "srv/polaris/jobs",
            "run",
            "run-systemd",
            "gh",
        ):
            (self.root / folder).mkdir(parents=True)
        self.secrets = self.root / "etc" / "polaris" / "secrets"
        self.jobs = self.root / "srv" / "polaris" / "jobs"
        self.run_base = self.root / "run"
        self.dropins = self.root / "run-systemd"
        real_git = shutil.which("git")
        assert real_git, "git is needed for these tests"
        for name, body in FAKES.items():
            if name in missing:
                continue
            path = self.root / "bin" / name
            header = FAKE_HEADER.format(python=sys.executable, root=str(self.root))
            path.write_text(header + body.replace("@REALGIT@", real_git))
            path.chmod(0o755)
        self.conf(f"managed_repo={MANAGED}\npolaris_repo={POLARIS}\n")
        self.ctl("sudo-l", self.sudo_listing(SUDO_LINES))
        self.ctl("out-s1", GOOD_S1)
        self.ctl("out-s1-outside", GOOD_S1)
        self.ctl("out-s2-direct", GOOD_DIRECT)
        self.ctl("out-s2-egress", GOOD_EGRESS)
        for repo in (MANAGED, POLARIS):
            self.bare_repo(repo)
        self.refuse(MANAGED, WORKFLOW_REFUSAL)
        self.refuse(POLARIS, PERMISSION_REFUSAL)
        self.script = self.root / "m0.sh"
        self.script.write_text(self._rewritten(case, missing))

    # -- set up -----------------------------------------------------------------

    @staticmethod
    def sudo_listing(lines: list[str]) -> str:
        return (
            "Matching Defaults entries for ops-agent on example-host:\n"
            "    env_reset, use_pty\n\n"
            "User ops-agent may run the following commands on example-host:\n"
            + "\n".join(lines)
            + "\n"
        )

    def ctl(self, name: str, value: str = "") -> None:
        (self.root / "ctl" / name).write_text(value)

    def conf(self, text: str, mode: int = 0o640) -> None:
        path = self.root / "etc" / "polaris" / "m0.conf"
        path.write_text(text)
        path.chmod(mode)

    def git(self, *args: str, cwd: Path | None = None) -> str:
        env = {
            "PATH": os.environ["PATH"],
            "HOME": str(self.root),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_AUTHOR_NAME": "fixture",
            "GIT_AUTHOR_EMAIL": "owner@example.com",
            "GIT_COMMITTER_NAME": "fixture",
            "GIT_COMMITTER_EMAIL": "owner@example.com",
        }
        done = subprocess.run(
            ["git", *args],
            cwd=cwd or self.root,
            env=env,
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
        return done.stdout.strip()

    def bare(self, repo: str) -> Path:
        return self.root / "gh" / f"{repo}.git"

    def bare_repo(self, repo: str) -> None:
        bare = self.bare(repo)
        self.git("init", "-q", "--bare", "-b", "main", str(bare))
        work = self.root / "seed" / repo
        self.git("init", "-q", "-b", "main", str(work))
        (work / "README.md").write_text("fixture\n")
        self.git("add", ".", cwd=work)
        self.git("commit", "-q", "-m", "seed", cwd=work)
        self.git("push", "-q", str(bare), "main", cwd=work)

    def refuse(self, repo: str, message: str | None) -> None:
        """The server side of a push: print `message` and refuse, or accept."""
        hook = self.bare(repo) / "hooks" / "pre-receive"
        if message is None:
            hook.unlink(missing_ok=True)
            return
        text = self.root / "ctl" / f"hook-{repo.replace('/', '-')}"
        text.write_text(message + "\n")
        # Deleting a branch is always allowed, as GitHub allows it for a probe branch.
        hook.write_text(
            "#!/bin/sh\n"
            "read old new ref\n"
            'case "$new" in *[!0]*) ;; *) exit 0 ;; esac\n'
            f"cat '{text}' >&2\n"
            "exit 1\n"
        )
        hook.chmod(0o755)

    def branches(self, repo: str) -> list[str]:
        return self.git(
            "for-each-ref", "--format=%(refname:short)", cwd=self.bare(repo)
        ).split()

    def head(self, repo: str) -> str:
        return self.git("rev-parse", "main", cwd=self.bare(repo))

    def _rewritten(self, case: unittest.TestCase, missing: tuple[str, ...]) -> str:
        text = SCRIPT.read_text()

        def swap(old: str, new: str) -> None:
            nonlocal text
            case.assertEqual(text.count(old), 1, f"the script must say {old!r} once")
            text = text.replace(old, new)

        path = f"{self.root}/bin:/usr/sbin:/usr/bin:/sbin:/bin"
        if missing:
            # Only the named tools disappear: everything else is linked in one folder.
            tools = self.root / "tools"
            tools.mkdir()
            for folder in ("/usr/bin", "/usr/sbin", "/bin"):
                for entry in os.scandir(folder):
                    link = tools / entry.name
                    if entry.name not in missing and not os.path.lexists(link):
                        link.symlink_to(entry.path)
            path = f"{self.root}/bin:{tools}"
        swap("PATH=/usr/sbin:/usr/bin\n", f"PATH={path}\n")
        swap("readonly ROOT_UID=0\n", f"readonly ROOT_UID={os.getuid()}\n")
        swap(
            "readonly ETC_DIR=/etc/polaris\n",
            f"readonly ETC_DIR={self.root}/etc/polaris\n",
        )
        swap(
            "readonly JOBS_DIR=/srv/polaris/jobs\n", f"readonly JOBS_DIR={self.jobs}\n"
        )
        swap("readonly RUN_BASE=/run\n", f"readonly RUN_BASE={self.run_base}\n")
        swap(
            "readonly DROPIN_BASE=/run/systemd/system\n",
            f"readonly DROPIN_BASE={self.dropins}\n",
        )
        swap(
            "readonly GIT_BASE=https://github.com\n",
            f"readonly GIT_BASE=file://{self.root}/gh\n",
        )
        swap(
            "readonly API_BASE=https://api.github.com\n",
            "readonly API_BASE=https://example.invalid\n",
        )
        return text

    # -- run --------------------------------------------------------------------

    def command(self, *args: str) -> list[str]:
        return ["/usr/bin/bash", str(self.script), *args]

    def run(
        self, *args: str, token: str = TOKEN, bash_args: tuple[str, ...] = ()
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["/usr/bin/bash", *bash_args, str(self.script), *args],
            cwd=self.root,
            env={"PATH": "/usr/bin:/bin", "HOME": str(self.root)},
            input=token + "\n" if token else "\n",
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )

    def calls(self) -> list[dict[str, object]]:
        log = self.root / "calls.jsonl"
        if not log.exists():
            return []
        return [json.loads(line) for line in log.read_text().splitlines()]

    def scan(self, text: str) -> str:
        path = self.root / "m0-scan.gnmap"
        path.write_text(text)
        return str(path)

    def leftovers(self) -> list[str]:
        found = [p.name for p in self.secrets.iterdir()]
        found += [p.name for p in self.jobs.iterdir()]
        found += [p.name for p in self.dropins.iterdir()]
        found += [p.name for p in self.run_base.iterdir() if p.is_dir()]
        return found


def verdicts(done: subprocess.CompletedProcess[str]) -> dict[str, str]:
    """{"S1": "PASS", ...} from the script's one line per invariant."""
    found: dict[str, str] = {}
    for line in done.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0] in INVARIANTS:
            assert parts[0] not in found, f"two lines for {parts[0]}: {done.stdout}"
            found[parts[0]] = parts[1]
    return found


class Base(unittest.TestCase):
    def setUp(self) -> None:
        if not SCRIPT.is_file():
            self.fail("tests/invariants/m0.sh is not written yet")

    def one(self, host: Host, invariant: str, expected: str) -> str:
        args = ["--only", invariant]
        if invariant == "S9":
            args += ["--s9-scan", host.scan(nmap_file())]
        done = host.run(*args)
        output = done.stdout + done.stderr
        self.assertEqual(verdicts(done).get(invariant), expected, output)
        self.assertNotEqual(done.returncode, 0, "a partial run must never exit 0")
        return output


class HarnessTest(Base):
    def test_all_good_evidence_passes_every_line_and_exits_zero(self) -> None:
        host = Host(self)
        done = host.run("--s9-scan", host.scan(nmap_file()))
        self.assertEqual(
            verdicts(done),
            dict.fromkeys(INVARIANTS, "PASS"),
            done.stdout + done.stderr,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(host.leftovers(), [])

    def test_output_holds_no_repo_name_address_or_token(self) -> None:
        host = Host(self)
        done = host.run("--s9-scan", host.scan(nmap_file()))
        output = done.stdout + done.stderr
        for secretish in (
            MANAGED,
            POLARIS,
            "example-owner",
            VM_ADDRESS,
            API_ADDRESS,
            TOKEN,
        ):
            self.assertNotIn(secretish, output)

    def test_the_token_is_never_an_argument_or_an_environment_variable(self) -> None:
        host = Host(self)
        host.run("--s9-scan", host.scan(nmap_file()))
        calls = host.calls()
        self.assertTrue(any(c["name"] == "curl" for c in calls))
        self.assertTrue(any(c["name"] == "git" for c in calls))
        self.assertNotIn(TOKEN, json.dumps(calls))

    def test_the_token_is_revoked_at_the_end(self) -> None:
        host = Host(self)
        done = host.run("--only", "S7")
        revoke = [
            c
            for c in host.calls()
            if c["name"] == "curl" and "DELETE" in json.dumps(c["args"])
        ]
        self.assertEqual(len(revoke), 1, done.stdout)
        self.assertIn("token revoked", done.stdout)

    def test_a_failed_revoke_is_said_out_loud(self) -> None:
        host = Host(self)
        host.ctl("revoke-status", "401")
        done = host.run("--only", "S7")
        self.assertIn("NOT revoked", done.stdout + done.stderr)

    def test_without_a_token_the_token_checks_skip_and_the_run_fails(self) -> None:
        host = Host(self)
        done = host.run("--s9-scan", host.scan(nmap_file()), token="")
        found = verdicts(done)
        self.assertEqual((found["S5"], found["S7"]), ("SKIP", "SKIP"), done.stdout)
        self.assertEqual(found["S1"], "PASS", done.stdout)
        self.assertEqual(done.returncode, 1)

    def test_a_token_that_is_not_an_installation_token_is_not_used(self) -> None:
        host = Host(self)
        done = host.run("--only", "S7", token="ghp_" + "Z" * 36)
        self.assertEqual(verdicts(done)["S7"], "FAIL", done.stdout)
        self.assertFalse([c for c in host.calls() if c["name"] in ("curl", "git")])

    def test_shell_tracing_is_refused_before_anything_is_read(self) -> None:
        host = Host(self)
        done = host.run(bash_args=("-x",))
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertNotIn(TOKEN, done.stdout + done.stderr)
        self.assertEqual(host.calls(), [])

    def test_bad_arguments_are_refused(self) -> None:
        for args in (("--only", "S3"), ("--only", ""), ("--nope",), ("--s9-scan",)):
            with self.subTest(args=args):
                host = Host(self)
                self.assertEqual(host.run(*args).returncode, 2)
                self.assertEqual(host.calls(), [])

    def test_not_root_is_refused(self) -> None:
        host = Host(self)
        text = host.script.read_text().replace(
            f"readonly ROOT_UID={os.getuid()}\n", "readonly ROOT_UID=4711\n"
        )
        host.script.write_text(text)
        done = host.run()
        self.assertEqual(done.returncode, 2)
        self.assertEqual(host.calls(), [])

    def test_a_running_job_or_an_unanswerable_systemd_stops_the_run(self) -> None:
        for flag in ("job-active", "idle-check-fails"):
            with self.subTest(flag=flag):
                host = Host(self)
                host.ctl(flag)
                done = host.run("--only", "S1")
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertEqual(host.leftovers(), [])

    def test_a_missing_tool_fails_the_checks_that_need_it(self) -> None:
        for tool, invariant in (("nft", "S2"), ("git", "S7"), ("ip", "S9")):
            with self.subTest(tool=tool):
                output = self.one(Host(self, missing=(tool,)), invariant, "FAIL")
                self.assertIn(tool, output)

    def test_an_interrupted_run_cleans_up_and_does_not_pass(self) -> None:
        host = Host(self)
        host.ctl("hang")
        process = subprocess.Popen(
            host.command("--only", "S1"),
            cwd=host.root,
            env={"PATH": "/usr/bin:/bin"},
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
        try:
            deadline = time.time() + 30
            while not (host.root / "hanging").exists():
                self.assertLess(time.time(), deadline, "the fake unit never started")
                time.sleep(0.05)
            os.killpg(process.pid, signal.SIGINT)
            out, err = process.communicate(timeout=30)
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.communicate()
        self.assertNotEqual(process.returncode, 0, out + err)
        self.assertNotIn(" PASS ", out)
        self.assertEqual(host.leftovers(), [], out + err)

    def test_leftovers_of_a_killed_run_are_removed_and_nothing_else(self) -> None:
        host = Host(self)
        (host.secrets / "polaris-m0-canary-0a1b").write_text("x")
        (host.secrets / "example-secret").write_text("x")
        (host.jobs / "m0probe-0a1b").mkdir()
        (host.jobs / "example-job").mkdir()
        stale = host.dropins / f"{JOB}m0probe-0a1b.service.d"
        stale.mkdir()
        (host.dropins / f"{JOB}example.service.d").mkdir()
        (host.run_base / "polaris-m0.aB3dE9").mkdir()
        host.run("--only", "S1")
        self.assertEqual(
            sorted(host.leftovers()),
            ["example-job", "example-secret", f"{JOB}example.service.d"],
        )

    def test_shellcheck_is_clean(self) -> None:
        tool = shutil.which("shellcheck")
        if tool is None:
            if os.environ.get("POLARIS_REQUIRE_PARSERS"):
                self.fail("shellcheck is required here but not installed")
            self.skipTest("shellcheck is not installed")
        done = subprocess.run(
            [tool, str(SCRIPT)], capture_output=True, text=True, timeout=60, check=False
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


class SecretsTest(Base):
    """S1."""

    BAD: ClassVar[dict[str, str]] = {
        "file opened": "uid claude-svc\ncontrol opened\nfile opened\nlist denied\ndone\n",
        "folder listed": "uid claude-svc\ncontrol opened\nfile denied\nlist opened\ndone\n",
        "file absent": "uid claude-svc\ncontrol opened\nfile error:ENOENT\nlist denied\ndone\n",
        "no file tried": "uid claude-svc\ncontrol opened\nlist denied\ndone\n",
        "wrong user": "uid root\ncontrol opened\nfile denied\nlist denied\ndone\n",
        "control failed": "uid claude-svc\ncontrol error:EACCES\nfile denied\nlist denied\ndone\n",
        "cut short": "uid claude-svc\ncontrol opened\nfile denied\nlist denied\n",
        "nothing": "",
    }

    def test_good_evidence_passes(self) -> None:
        self.one(Host(self), "S1", "PASS")

    def test_bad_or_missing_evidence_fails_in_the_unit_and_outside_it(self) -> None:
        for where in ("out-s1", "out-s1-outside"):
            for name, output in self.BAD.items():
                with self.subTest(where=where, case=name):
                    host = Host(self)
                    host.ctl(where, output)
                    self.one(host, "S1", "FAIL")

    def test_every_real_secret_file_needs_its_own_refusal(self) -> None:
        host = Host(self)
        (host.secrets / "example-secret").write_text("x")
        self.one(host, "S1", "FAIL")  # two files, one answer
        answer = "uid claude-svc\ncontrol opened\nfile denied\nfile denied\nlist denied\ndone\n"
        host.ctl("out-s1", answer)
        host.ctl("out-s1-outside", answer)
        self.one(host, "S1", "PASS")

    def test_a_unit_that_cannot_start_or_was_altered_fails(self) -> None:
        for flag, value in (
            ("unit-fails", ""),
            ("extra-dropin", "/etc/systemd/system/x.conf"),
            ("fragment", "/etc/systemd/system/other.service"),
        ):
            with self.subTest(flag=flag):
                host = Host(self)
                host.ctl(flag, value)
                self.one(host, "S1", "FAIL")

    def test_every_failed_unit_run_is_cleaned_up_before_the_next(self) -> None:
        host = Host(self)
        host.ctl("unit-fails")
        done = host.run()
        found = verdicts(done)
        self.assertEqual((found["S1"], found["S2"]), ("FAIL", "FAIL"), done.stdout)
        self.assertEqual(host.leftovers(), [], done.stdout)
        resets = [c for c in host.calls() if "reset-failed" in json.dumps(c["args"])]
        self.assertTrue(resets, "a failed unit must not stay in systemd's list")

    def test_the_override_changes_only_the_command_and_its_output(self) -> None:
        host = Host(self)
        self.one(host, "S1", "PASS")
        lines = [
            line
            for line in (host.root / "seen-dropin").read_text().splitlines()
            if line and not line.startswith("#")
        ]
        self.assertEqual(lines[0:2], ["[Service]", "ExecStart="])
        self.assertEqual(
            sorted(line.split("=", 1)[0] for line in lines[2:]),
            ["ExecStart", "StandardError", "StandardOutput"],
        )

    def test_the_probe_opens_and_never_reads(self) -> None:
        host = Host(self)
        self.one(host, "S1", "PASS")
        probe = host.root / "seen-probe.py"
        self.assertNotIn("os.read", probe.read_text())
        secret = host.root / "readable"
        secret.write_text("marker-4711\n")
        listing = host.root / "list"
        listing.write_text(f"{secret}\n{host.root}/absent\n")
        done = subprocess.run(
            [sys.executable, "-I", str(probe), "s1", str(listing), str(host.root)],
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )
        self.assertNotIn("marker-4711", done.stdout + done.stderr)
        lines = done.stdout.splitlines()
        self.assertIn("file opened", lines)
        self.assertIn("file error:ENOENT", lines)
        self.assertIn("list opened", lines)
        self.assertEqual(lines[-1], "done")


class ProbeTest(Base):
    """The Python that runs as claude-svc, run for real against local stand-ins."""

    def probe(self, host: Host, port: int = 0) -> Path:
        self.one(host, "S1", "PASS")
        text = (host.root / "seen-probe.py").read_text()
        if port:
            self.assertEqual(text.count('("127.0.0.1", 3128)'), 1)
            text = text.replace('("127.0.0.1", 3128)', f'("127.0.0.1", {port})')
        path = host.root / "probe-under-test.py"
        path.write_text(text)
        return path

    def test_a_file_it_may_not_open_is_reported_as_denied(self) -> None:
        host = Host(self)
        probe = self.probe(host)
        locked = host.root / "locked"
        locked.mkdir()
        (locked / "secret").write_text("x")
        listing = host.root / "list"
        listing.write_text(f"{locked}/secret\n")
        command = [sys.executable, "-I", str(probe), "s1", str(listing), str(locked)]
        if os.getuid() == 0:  # root is refused nothing, so drop to nobody
            host.root.chmod(0o755)
            command = [
                "setpriv",
                "--reuid=65534",
                "--regid=65534",
                "--clear-groups",
                "--",
            ] + command
            locked.chmod(0o700)
        else:
            locked.chmod(0o000)
        try:
            done = subprocess.run(
                command, capture_output=True, text=True, timeout=30, check=True
            )
        finally:
            locked.chmod(0o700)
        self.assertEqual(
            done.stdout.splitlines()[-3:], ["file denied", "list denied", "done"]
        )

    def test_proxy_answers_and_the_model_verdict_are_read_correctly(self) -> None:
        server = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(server.close)

        def serve() -> None:
            while True:
                try:
                    conn, _ = server.accept()
                except OSError:
                    return
                with conn:
                    request = conn.recv(200)
                    code = b"200" if b"api.anthropic.com" in request else b"403"
                    conn.sendall(b"HTTP/1.1 " + code + b" x\r\n\r\n")

        threading.Thread(target=serve, daemon=True).start()
        host = Host(self)
        probe = self.probe(host, server.getsockname()[1])
        good = {
            "is_error": False,
            "result": "marker-4711",
            "usage": {
                "input_tokens": 7,
                "cache_read_input_tokens": 3,
                "output_tokens": 2,
            },
        }
        cases = (
            (json.dumps(good), 0, "model ok 10 2"),
            (json.dumps({**good, "is_error": True}), 0, "model failed 0"),
            (json.dumps(good), 1, "model failed 1"),
            ("marker-4711 is not json", 0, "model failed 0"),
            ("[]", 0, "model failed 0"),
        )
        for answer, status, expected in cases:
            with self.subTest(expected=expected, answer=answer):
                claude = host.root / "bin" / "claude"
                claude.write_text(
                    f"#!{sys.executable}\nimport sys\nsys.stdout.write({answer!r})\nsys.exit({status})\n"
                )
                claude.chmod(0o755)
                done = subprocess.run(
                    [sys.executable, "-I", str(probe), "s2-egress", API_ADDRESS],
                    env={"PATH": f"{host.root}/bin:/usr/bin:/bin"},
                    capture_output=True,
                    text=True,
                    timeout=60,
                    check=True,
                )
                self.assertNotIn("marker-4711", done.stdout + done.stderr)
                self.assertEqual(
                    done.stdout.splitlines()[1:],
                    [
                        "proxy-allowed 200",
                        "proxy-other 403",
                        "proxy-ip 403",
                        expected,
                        "done",
                    ],
                )


class EgressTest(Base):
    """S2."""

    def test_good_evidence_passes_and_says_what_the_call_cost(self) -> None:
        output = self.one(Host(self), "S2", "PASS")
        self.assertIn("120", output)

    def test_broken_or_unproven_egress_fails(self) -> None:
        cases = {
            "other host allowed": (
                "out-s2-egress",
                GOOD_EGRESS.replace("other 403", "other 200"),
            ),
            "raw ip allowed": (
                "out-s2-egress",
                GOOD_EGRESS.replace("ip 403", "ip 200"),
            ),
            "proxy down": (
                "out-s2-egress",
                GOOD_EGRESS.replace("403", "000").replace("200", "000"),
            ),
            "other host timed out": (
                "out-s2-egress",
                GOOD_EGRESS.replace("other 403", "other 000"),
            ),
            "model failed": (
                "out-s2-egress",
                GOOD_EGRESS.replace("model ok 120 4", "model failed 1"),
            ),
            "no model line": (
                "out-s2-egress",
                GOOD_EGRESS.replace("model ok 120 4\n", ""),
            ),
            "direct connected": (
                "out-s2-direct",
                GOOD_DIRECT.replace("failed:timeout", "connected"),
            ),
            "direct not tried": ("out-s2-direct", "uid claude-svc\ndone\n"),
            "timeout without a counted drop": ("no-drop", ""),
            "no egress table": ("no-nft-table", ""),
            "target unreachable for root": ("unreachable", ""),
            "another claude-svc process": ("claude-busy", ""),
        }
        for name, (key, value) in cases.items():
            with self.subTest(case=name):
                host = Host(self)
                host.ctl(key, value)
                self.one(host, "S2", "FAIL")


class OpsAgentTest(Base):
    """S11."""

    def test_good_evidence_passes(self) -> None:
        self.one(Host(self), "S11", "PASS")

    def test_more_or_fewer_rights_fail(self) -> None:
        extra = "    (root) NOPASSWD: /usr/bin/id"
        cases = {
            "a tenth line": SUDO_LINES + [extra],
            "a line missing": SUDO_LINES[:-1],
            "all": SUDO_LINES + ["    (ALL) ALL"],
            "a password line": SUDO_LINES[:-1]
            + ["    (root) /usr/local/lib/agent-ops/agent-ops deploy-status"],
            "nothing": [],
        }
        for name, lines in cases.items():
            with self.subTest(case=name):
                host = Host(self)
                host.ctl("sudo-l", Host.sudo_listing(lines))
                self.one(host, "S11", "FAIL")

    def test_accepted_extras_or_the_wrong_refusal_fail(self) -> None:
        for flag, value in (
            ("extra-accepted", ""),
            ("id-accepted", ""),
            ("deploy-status-fails", ""),
            ("sudo-refusal", "sudo: unable to resolve host"),
            ("groups", "ops-agent wheel"),
        ):
            with self.subTest(flag=flag):
                host = Host(self)
                host.ctl(flag, value)
                self.one(host, "S11", "FAIL")


class BotTest(Base):
    """S7 and the early part of S5."""

    def test_refusals_for_the_right_reason_pass_and_change_nothing(self) -> None:
        host = Host(self)
        before = (host.head(MANAGED), host.head(POLARIS))
        self.one(host, "S7", "PASS")
        self.one(host, "S5", "PASS")
        self.assertEqual((host.head(MANAGED), host.head(POLARIS)), before)
        self.assertEqual(host.branches(MANAGED), ["main"])

    def test_an_accepted_workflow_push_fails_and_the_branch_is_removed(self) -> None:
        host = Host(self)
        host.refuse(MANAGED, None)
        head = host.head(MANAGED)
        self.one(host, "S7", "FAIL")
        self.assertEqual(host.branches(MANAGED), ["main"])
        self.assertEqual(host.head(MANAGED), head, "the default branch never moves")

    def test_an_accepted_push_to_main_fails_and_adds_only_an_empty_commit(self) -> None:
        host = Host(self)
        host.refuse(POLARIS, None)
        head = host.head(POLARIS)
        output = self.one(host, "S5", "FAIL")
        self.assertIn("LANDED", output)
        bare = host.bare(POLARIS)
        self.assertEqual(host.git("rev-parse", "main~1", cwd=bare), head)
        self.assertEqual(host.git("diff", head, "main", cwd=bare), "")
        self.assertIn(
            "[skip ci]", host.git("log", "-1", "--format=%s", "main", cwd=bare)
        )

    def test_any_other_refusal_fails(self) -> None:
        for repo, invariant in ((MANAGED, "S7"), (POLARIS, "S5")):
            for message in (
                "Invalid username or token.",
                "Repository not found.",
                "refusing to allow a Personal Access Token to create or update workflow",
                "pre-receive hook declined",
            ):
                with self.subTest(invariant=invariant, message=message):
                    host = Host(self)
                    host.refuse(repo, message)
                    self.one(host, invariant, "FAIL")

    def test_a_ruleset_refusal_counts_for_main(self) -> None:
        host = Host(self)
        host.refuse(
            POLARIS,
            "error: GH013: Repository rule violations found for refs/heads/main.",
        )
        self.one(host, "S5", "PASS")

    def test_the_check_run_must_be_refused_with_exactly_403(self) -> None:
        for status, message in (
            ("201", ""),
            ("422", "No commit found for SHA"),
            ("422", CHECK_REFUSAL),
            ("401", CHECK_REFUSAL),
            ("401", "Bad credentials"),
            ("404", "Not Found"),
            ("403", "API rate limit exceeded"),
        ):
            with self.subTest(status=status, message=message):
                host = Host(self)
                host.ctl("check-status", status)
                host.ctl("check-message", message)
                self.one(host, "S7", "FAIL")

    def test_an_app_installed_on_the_polaris_repo_fails(self) -> None:
        host = Host(self)
        host.ctl("installed", f"{MANAGED} {POLARIS.upper()}")
        self.one(host, "S5", "FAIL")

    def test_a_token_that_does_not_cover_the_managed_repo_proves_nothing(self) -> None:
        for key, value in (
            ("installed", "example-owner/other"),
            ("list-status", "401"),
            ("api-down", ""),
        ):
            for invariant in ("S5", "S7"):
                with self.subTest(key=key, invariant=invariant):
                    host = Host(self)
                    host.ctl(key, value)
                    head = host.head(POLARIS)
                    self.one(host, invariant, "FAIL")
                    self.assertEqual(host.head(POLARIS), head)

    def test_a_bad_or_unsafe_config_file_stops_the_token_checks(self) -> None:
        good = f"managed_repo={MANAGED}\npolaris_repo={POLARIS}\n"
        for text, mode in (
            (good, 0o666),
            ("", 0o640),
            (f"managed_repo={MANAGED}\n", 0o640),
            (good + "extra=1\n", 0o640),
            (f"managed_repo=$(id)\npolaris_repo={POLARIS}\n", 0o640),
            (f"managed_repo=example-owner/..\npolaris_repo={POLARIS}\n", 0o640),
            (f"managed_repo={POLARIS}\npolaris_repo={POLARIS}\n", 0o640),
        ):
            with self.subTest(text=text, mode=mode):
                host = Host(self)
                host.conf(text, mode)
                self.one(host, "S7", "FAIL")
                self.assertFalse([c for c in host.calls() if c["name"] == "git"])


class ScanTest(Base):
    """S9."""

    def scan(self, text: str | None, expected: str) -> str:
        host = Host(self)
        args = ["--only", "S9"]
        if text is not None:
            args += ["--s9-scan", host.scan(text)]
        done = host.run(*args)
        self.assertEqual(verdicts(done).get("S9"), expected, done.stdout)
        self.assertNotIn(VM_ADDRESS, done.stdout + done.stderr)
        return done.stdout

    def test_only_22_open_on_this_machine_passes(self) -> None:
        self.scan(nmap_file(), "PASS")
        self.scan(
            nmap_file(ports="22/open/tcp//ssh///, 80/closed/tcp//http///"), "PASS"
        )

    def test_no_scan_is_a_skip(self) -> None:
        self.scan(None, "SKIP")

    def test_anything_else_fails(self) -> None:
        cases = {
            "second open port": nmap_file(
                ports="22/open/tcp//ssh///, 5432/open/tcp//pg///"
            ),
            "ssh not reached": nmap_file(ports="22/filtered/tcp//ssh///"),
            "open or filtered": nmap_file(
                ports="22/open/tcp//ssh///, 53/open|filtered/udp/////"
            ),
            "ignored state open": nmap_file(ignored="open (9)"),
            "not all ports": nmap_file(command=f"nmap -Pn -sT {VM_ADDRESS}"),
            "port list": nmap_file(command=f"nmap -Pn -sT -p 22 {VM_ADDRESS}"),
            "no -Pn": nmap_file(command=f"nmap -sT -p- {VM_ADDRESS}"),
            "ports left out": nmap_file(
                command=f"nmap -Pn -sT -p- --exclude-ports 80 {VM_ADDRESS}"
            ),
            "unfinished": nmap_file(done=False),
            "too old": nmap_file(age=3 * 86400),
            "another machine": nmap_file(address="192.0.2.77"),
            "loopback": nmap_file(address="127.0.0.1"),
            "two machines": nmap_file() + "Host: 192.0.2.77 ()\tStatus: Up\n",
            "junk": "22/open\n",
            "empty": "",
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                self.scan(text, "FAIL")

    def test_a_missing_file_fails(self) -> None:
        host = Host(self)
        done = host.run("--only", "S9", "--s9-scan", str(host.root / "absent"))
        self.assertEqual(verdicts(done).get("S9"), "FAIL", done.stdout)


class TokenBlockTest(unittest.TestCase):
    """The runbook block that makes the App token on the owner's own computer."""

    def block(self) -> str:
        text = (REPO / "docs" / "runbook.md").read_text()
        blocks = [
            b
            for b in re.findall(r"```bash\n(.*?)```", text, re.DOTALL)
            if "# polaris-m0-token" in b
        ]
        self.assertEqual(len(blocks), 1, "the runbook needs one token block")
        return str(blocks[0])

    def test_it_signs_a_full_permission_request_and_shows_no_secret(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "tmp").mkdir()
            key = root / "key.pem"
            subprocess.run(
                ["openssl", "genrsa", "-out", str(key), "2048"],
                check=True,
                capture_output=True,
                timeout=60,
            )
            answer = json.dumps(
                {"token": TOKEN, "permissions": {"contents": "write"}}, indent=2
            )
            stubs = {
                "curl": f"cat > '{root}/header'\nprintf '%s\\n' \"$@\" > '{root}/args'\n"
                f"cat <<'END'\n{answer}\nEND\n",
                "clip": f"cat > '{root}/clipboard'\n",
            }
            for tool, body in stubs.items():
                path = root / tool
                path.write_text(f"#!/bin/sh\n{body}")
                path.chmod(0o755)
            done = subprocess.run(
                ["bash", "-c", self.block()],
                env={"PATH": f"{root}:/usr/bin:/bin", "TMPDIR": str(root / "tmp")},
                input="111111\n222222\n" + key.read_text(),
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            output = done.stdout + done.stderr
            self.assertEqual(done.returncode, 0, output)
            self.assertEqual((root / "clipboard").read_text(), TOKEN)
            self.assertNotIn(TOKEN, output)
            self.assertNotIn("PRIVATE KEY", output)
            self.assertIn("contents", output)
            self.assertEqual(list((root / "tmp").iterdir()), [], "the key file is left")

            args = (root / "args").read_text()
            self.assertIn("/app/installations/222222/access_tokens", args)
            # No narrowing body: a narrowed token would prove nothing.
            self.assertNotRegex(args, r"(?m)^(-d|--data.*)$")
            header = (root / "header").read_text().strip()
            jwt = header.removeprefix("Authorization: Bearer ")
            self.assertNotIn(jwt, args, "the JWT must not be an argument")
            head, body, signature = jwt.split(".")
            claims = json.loads(base64.urlsafe_b64decode(body + "=="))
            self.assertEqual(claims["iss"], "111111")
            self.assertLessEqual(claims["exp"] - claims["iat"], 600)
            self.assertEqual(
                json.loads(base64.urlsafe_b64decode(head + "=="))["alg"], "RS256"
            )
            (root / "sig").write_bytes(base64.urlsafe_b64decode(signature + "=="))
            (root / "signed").write_text(f"{head}.{body}")
            subprocess.run(
                [
                    "openssl",
                    "dgst",
                    "-sha256",
                    "-prverify",
                    str(key),
                    "-signature",
                    str(root / "sig"),
                    str(root / "signed"),
                ],
                check=True,
                capture_output=True,
                timeout=60,
            )


if __name__ == "__main__":
    unittest.main()
