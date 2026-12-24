"""Run the real parsers (and, where safe, the real daemons) on the privileged config files.

This is the part of the proof that the static tests cannot give: that nft, squid, sshd
and PostgreSQL actually accept the files, and that Squid really answers 403 to anything
outside the allowlist (S2) and sshd really reports the hardened values (S9 support).

It still does NOT prove the controls on the real host (the host's SELinux policy, UIDs,
firewalld and cloud firewall). That is the M0 exit test (tests/invariants/m0.sh).

Missing tools: locally a missing tool SKIPS the test with a visible reason. In CI the
workflow sets POLARIS_REQUIRE_PARSERS=1, which turns every skip into a FAILURE, so CI can
never go green by silently not running the parsers.

Everything runs in a throwaway temp directory with throwaway ports. The one exception:
`sshd -t` refuses to run without the empty folder /run/sshd, so the sshd test creates it
if it is missing (harmless; the real daemon creates the same folder). Fictional fixtures
only (S12). Standard-library unittest.
"""

from __future__ import annotations

import json
import os
import pwd
import re
import shutil
import signal
import socket
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from typing import ClassVar

REPO = Path(__file__).resolve().parents[2]
SYSTEM = REPO / "deploy" / "system"
REQUIRE = os.environ.get("POLARIS_REQUIRE_PARSERS") == "1"
IS_ROOT = os.geteuid() == 0


def _find(name: str, extra_dirs: tuple[str, ...] = ()) -> str | None:
    found = shutil.which(
        name,
        path=os.pathsep.join(
            [os.environ.get("PATH", ""), "/usr/sbin", "/sbin", *extra_dirs]
        ),
    )
    return found


def _pg_bin(name: str) -> str | None:
    dirs = sorted(Path("/usr/lib/postgresql").glob("*/bin"), reverse=True)
    dirs += [Path("/usr/bin"), Path("/usr/pgsql-16/bin")]
    for directory in dirs:
        candidate = directory / name
        if candidate.is_file():
            return str(candidate)
    return None


def _run(
    cmd: list[str], *, stdin: str | None = None, timeout: int = 60
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd, input=stdin, capture_output=True, text=True, timeout=timeout, check=False
    )


class _ToolTest(unittest.TestCase):
    def need(self, path: str | None, what: str, root: bool = False) -> str:
        if path is None or (root and not IS_ROOT):
            reason = f"{what} not available" + (
                " (needs root)" if root and path else ""
            )
            if REQUIRE:
                self.fail(f"POLARIS_REQUIRE_PARSERS=1 but {reason}")
            self.skipTest(reason)
        assert path is not None
        return path

    def tmp(self) -> Path:
        directory = tempfile.TemporaryDirectory(prefix="polaris-hostcfg-")
        self.addCleanup(directory.cleanup)
        path = Path(directory.name)
        path.chmod(0o755)
        return path


class NftablesParserTest(_ToolTest):
    def test_nft_accepts_the_egress_file(self) -> None:
        nft = self.need(_find("nft"), "nft", root=True)
        source = (SYSTEM / "nftables" / "polaris-egress.nft").read_text(
            encoding="utf-8"
        )
        # nft resolves the user name when it parses. On the real host and in the CI
        # container the user exists; here we fall back to a user that always exists,
        # which still checks every other token in the file.
        try:
            pwd.getpwnam("claude-svc")
        except KeyError:
            source = source.replace('"claude-svc"', '"nobody"')
        path = self.tmp() / "polaris-egress.nft"
        path.write_text(source, encoding="utf-8")
        result = _run([nft, "-c", "-f", str(path)])  # -c: check only, changes nothing
        self.assertEqual(result.returncode, 0, result.stderr)


class SystemdUnitParserTest(_ToolTest):
    """S1 + S2: systemd itself accepts the job unit, and nothing in it is silently dropped.

    `systemd-analyze verify` is read-only. It loads the file, reports unknown keys,
    bad values and missing executables, and starts nothing. A setting that systemd does
    not understand would be ignored at run time, which for a sandbox means "not
    enforced"; this is the test that catches a typo in a security setting.
    """

    def _verify(self, source: Path, name: str) -> subprocess.CompletedProcess[str]:
        analyze = self.need(_find("systemd-analyze"), "systemd-analyze")
        unit = self.tmp() / name
        unit.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        # --man=no and --generators=no: no man-page lookups, no generator runs, so the
        # result depends only on the file.
        return _run([analyze, "verify", "--man=no", "--generators=no", str(unit)])

    def test_systemd_analyze_verify_accepts_the_job_unit(self) -> None:
        result = self._verify(
            SYSTEM / "systemd" / "polaris-job@.service", "polaris-job@.service"
        )
        output = (result.stdout + result.stderr).strip()
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual(output, "", "verify must print no warning: " + output)

    def test_the_template_instantiates_for_a_normal_job_id(self) -> None:
        # The runbook checks `polaris-job@test.service`. This proves %i expands to a
        # path systemd accepts for an ordinary job ID. (Odd instance names such as '..'
        # are the orchestrator's to refuse, M1 step 5; see ADR 0009.)
        analyze = self.need(_find("systemd-analyze"), "systemd-analyze")
        folder = self.tmp()
        shutil.copy(
            SYSTEM / "systemd" / "polaris-job@.service",
            folder / "polaris-job@.service",
        )
        result = subprocess.run(
            [
                analyze,
                "verify",
                "--man=no",
                "--generators=no",
                "polaris-job@test.service",
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
            env={**os.environ, "SYSTEMD_UNIT_PATH": f"{folder}:"},
        )
        output = (result.stdout + result.stderr).strip()
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual(output, "", "verify must print no warning: " + output)

    def test_verify_really_rejects_a_misspelt_security_setting(self) -> None:
        # Guards the guard: if verify stopped reporting unknown keys, the test above
        # would pass on a unit whose sandbox lines were all typos.
        analyze = self.need(_find("systemd-analyze"), "systemd-analyze")
        text = (SYSTEM / "systemd" / "polaris-job@.service").read_text(encoding="utf-8")
        broken = text.replace("ProtectSystem=strict", "ProtectSistem=strict")
        self.assertNotEqual(broken, text)
        unit = self.tmp() / "polaris-job@.service"
        unit.write_text(broken, encoding="utf-8")
        result = _run([analyze, "verify", "--man=no", "--generators=no", str(unit)])
        self.assertRegex(
            result.stdout + result.stderr, r"(?i)unknown (key|assignment)|ProtectSistem"
        )


class _Missing:
    """Marks a field that is left out of a case (an absent detail, not a null one)."""


MISSING = _Missing()

# Runs one rule against many fake (action, subject) pairs and prints what it returned.
# The rule sees only a fake `polkit` object in a fresh vm context: no require, process,
# console or timers, so it can touch nothing. Read-only: no file or network access.
POLKIT_HARNESS = r"""
"use strict";
const vm = require("vm");
const fs = require("fs");
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
const rules = [];
const polkit = {
  addRule: function (f) { rules.push(f); },
  Result: {
    NO: "no", YES: "yes", AUTH_SELF: "auth_self", AUTH_SELF_KEEP: "auth_self_keep",
    AUTH_ADMIN: "auth_admin", AUTH_ADMIN_KEEP: "auth_admin_keep",
  },
};
const context = vm.createContext({ polkit: polkit });
vm.runInContext(input.source, context, { timeout: 2000 });
const out = { rule_count: rules.length, results: [] };
for (const c of input.cases) {
  const action = {
    lookup: function (key) {
      if (c.lookup_throws) { throw new Error("lookup failed"); }
      return has(c.details, key) ? c.details[key] : undefined;
    },
  };
  if (has(c, "id")) { action.id = c.id; }
  const subject = {};
  if (has(c, "user")) { subject.user = c.user; }
  try {
    const r = rules[0](action, subject);
    out.results.push(r === undefined ? "<undefined>" : r);
  } catch (e) {
    out.results.push("<threw>");
  }
}
process.stdout.write(JSON.stringify(out));
"""


class PolkitRuleExecTest(_ToolTest):
    """S1 + S11: run the polkit rule against fake requests and check every answer.

    The rule may only ever say "yes" (user `polaris`, action manage-units, verb start or
    stop, a unit named `polaris-job@<id>.service` with a strict id) or "no decision"
    (null). Anything else must fall through to polkit's default. This runs the rule in
    Node, which is not the engine polkitd uses, so the rule is plain ES5 (checked by the
    static test). It does not prove polkitd loads the file or that systemd passes the
    `unit` and `verb` details; that is T-057 on the real host.
    """

    RULE = SYSTEM / "polkit" / "50-polaris-jobs.rules"
    ACTION = "org.freedesktop.systemd1.manage-units"
    GOOD_UNIT = "polaris-job@abc123.service"

    ALLOWED_UNITS: ClassVar[list[str]] = [
        "polaris-job@a.service",
        "polaris-job@0.service",
        "polaris-job@abc123.service",
        "polaris-job@test.service",
        "polaris-job@job-42.service",
        "polaris-job@a-.service",
        "polaris-job@a--b.service",
        "polaris-job@123e4567-e89b-12d3-a456-426614174000.service",
        "polaris-job@" + "a" * 64 + ".service",
        "polaris-job@" + "0123456789abcdef" * 4 + ".service",
    ]
    BAD_UNITS: ClassVar[list[object]] = [
        # empty instance, dots, drop-ins, paths (ADR 0009's `.` and `..` cases)
        "polaris-job@.service",
        "polaris-job@..service",
        "polaris-job@...service",
        "polaris-job@.service.d",
        "polaris-job@x.service.d",
        "polaris-job@x.service.d/",
        "polaris-job@../x.service",
        "polaris-job@..%2fx.service",
        "polaris-job@a/b.service",
        "polaris-job@a.service/../sshd.service",
        "polaris-job@a.b.service",
        "polaris-job@a.service.service",
        # anchoring: prefix, suffix, whitespace, newline, NUL
        "polaris-job@a.service\n",
        "polaris-job@a.service ",
        "polaris-job@a.service\x00",
        " polaris-job@a.service",
        "\npolaris-job@a.service",
        "xpolaris-job@a.service",
        "polaris-job@a b.service",
        # characters outside [a-z0-9-]
        "polaris-job@A.service",
        "polaris-job@aB.service",
        "polaris-job@-a.service",
        "polaris-job@a_b.service",
        "polaris-job@a:b.service",
        "polaris-job@a\\x2db.service",
        "polaris-job@a@b.service",
        "polaris-job@%i.service",
        "polaris-job@%.service",
        "polaris-job@$(id).service",
        "polaris-job@a;b.service",
        "polaris-job@а.service",  # Cyrillic a
        "polaris-job@１.service",  # full-width 1
        "polaris-job@é.service",
        # length: one over the limit
        "polaris-job@" + "a" * 65 + ".service",
        # other unit types, other names, other templates
        "polaris-job@a.timer",
        "polaris-job@a.socket",
        "polaris-job@a.scope",
        "polaris-job@a.target",
        "polaris-job@a.servic",
        "polaris-job@a",
        "polaris-job.service",
        "polaris-jobs@a.service",
        "polaris@a.service",
        "polaris.service",
        "sshd.service",
        "systemd-tmpfiles-clean.service",
        "",
        # not strings at all
        MISSING,
        None,
        5,
        True,
        ["polaris-job@a.service"],
        {"a": 1},
    ]
    BAD_USERS: ClassVar[list[object]] = [
        "root",
        "claude-svc",
        "ops-agent",
        "polaris-proxy",
        "polaris2",
        "polari",
        "Polaris",
        "POLARIS",
        "polaris ",
        " polaris",
        "polaris\n",
        "polaris\x00",
        "рolaris",  # Cyrillic r
        "",
        "0",
        MISSING,
        None,
        5,
        ["polaris"],
    ]
    BAD_ACTIONS: ClassVar[list[object]] = [
        "org.freedesktop.systemd1.manage-unit-files",
        "org.freedesktop.systemd1.reload-daemon",
        "org.freedesktop.systemd1.set-environment",
        "org.freedesktop.systemd1.manage-units.extra",
        "org.freedesktop.systemd1.manage-unit",
        "org.freedesktop.login1.power-off",
        "ORG.FREEDESKTOP.SYSTEMD1.MANAGE-UNITS",
        "org.freedesktop.systemd1.manage-units ",
        "",
        MISSING,
        None,
        5,
    ]
    BAD_VERBS: ClassVar[list[object]] = [
        "restart",
        "reload",
        "kill",
        "try-restart",
        "reload-or-restart",
        "try-reload-or-restart",
        "freeze",
        "thaw",
        "reset-failed",
        "enable",
        "disable",
        "mask",
        "isolate",
        "Start",
        "STOP",
        "start ",
        " stop",
        "stop\n",
        "start\x00",
        "start,stop",
        "start stop",
        "stаrt",  # Cyrillic a
        "",
        MISSING,
        None,
        1,
        True,
        ["start"],
        {"a": 1},
    ]

    def _case(
        self,
        *,
        user: object = "polaris",
        action: object = ACTION,
        unit: object = GOOD_UNIT,
        verb: object = "start",
        throws: bool = False,
        expect: str | None,
        why: str,
    ) -> dict[str, object]:
        case: dict[str, object] = {"details": {}, "expect": expect, "why": why}
        details: dict[str, object] = {}
        if unit is not MISSING:
            details["unit"] = unit
        if verb is not MISSING:
            details["verb"] = verb
        case["details"] = details
        if action is not MISSING:
            case["id"] = action
        if user is not MISSING:
            case["user"] = user
        if throws:
            case["lookup_throws"] = True
        return case

    def _all_cases(self) -> list[dict[str, object]]:
        cases: list[dict[str, object]] = []
        for unit in self.ALLOWED_UNITS:
            for verb in ("start", "stop"):
                cases.append(
                    self._case(
                        unit=unit,
                        verb=verb,
                        expect="yes",
                        why=f"allowed {verb} {unit!r}",
                    )
                )
        # Mutation sweep: change ONE field of the allowed request at a time.
        for bad_user in self.BAD_USERS:
            cases.append(
                self._case(user=bad_user, expect=None, why=f"user {bad_user!r}")
            )
        for bad_action in self.BAD_ACTIONS:
            cases.append(
                self._case(action=bad_action, expect=None, why=f"action {bad_action!r}")
            )
        for bad_verb in self.BAD_VERBS:
            cases.append(
                self._case(verb=bad_verb, expect=None, why=f"verb {bad_verb!r}")
            )
        for bad_unit in self.BAD_UNITS:
            for good_verb in ("start", "stop"):
                cases.append(
                    self._case(
                        unit=bad_unit,
                        verb=good_verb,
                        expect=None,
                        why=f"unit {bad_unit!r} with {good_verb}",
                    )
                )
        cases.append(self._case(throws=True, expect=None, why="lookup throws"))
        # Several fields wrong at once is also refused.
        cases.append(
            self._case(
                user="root",
                unit="sshd.service",
                verb="restart",
                expect=None,
                why="all wrong",
            )
        )
        return cases

    def _run(self, source: str, cases: list[dict[str, object]]) -> dict[str, object]:
        node = self.need(_find("node", ("/usr/local/bin", "/usr/bin")), "node")
        payload = json.dumps({"source": source, "cases": cases})
        # A clean environment: no NODE_OPTIONS or similar can inject code into the test.
        result = subprocess.run(
            [node, "-e", POLKIT_HARNESS],
            input=payload,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
            cwd=self.tmp(),
            env={"PATH": os.environ.get("PATH", "")},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        parsed = json.loads(result.stdout)
        assert isinstance(parsed, dict)
        return parsed

    def _mismatches(self, source: str) -> list[str]:
        cases = self._all_cases()
        out = self._run(source, cases)
        self.assertEqual(
            out["rule_count"], 1, "the file must register exactly one rule"
        )
        results = out["results"]
        assert isinstance(results, list)
        self.assertEqual(len(results), len(cases))
        return [
            f"{case['why']}: got {got!r}, want {case['expect']!r}"
            for case, got in zip(cases, results, strict=True)
            if got != case["expect"]
        ]

    def _source(self) -> str:
        self.assertTrue(
            self.RULE.is_file(),
            "missing privileged file: deploy/system/polkit/50-polaris-jobs.rules",
        )
        return self.RULE.read_text(encoding="utf-8")

    def test_only_the_allowed_requests_get_yes_and_all_others_get_no_decision(
        self,
    ) -> None:
        self.assertEqual(self._mismatches(self._source()), [])

    def test_the_matrix_really_catches_a_widened_rule(self) -> None:
        # Guards the guard: if the harness always said "fine", the test above would pass
        # on a rule that matched every unit. Widen the pattern and demand a failure.
        source = self._source()
        widened = source.replace("[a-z0-9][a-z0-9-]{0,63}", ".*")
        self.assertNotEqual(widened, source)
        self.assertTrue(self._mismatches(widened), "a widened rule must be caught")

    def test_the_matrix_really_catches_a_rule_that_allows_other_verbs(self) -> None:
        source = self._source()
        loose = source.replace('verb !== "stop"', 'verb !== "restart"')
        self.assertNotEqual(loose, source)
        self.assertTrue(self._mismatches(loose), "an extra verb must be caught")


class SshdParserTest(_ToolTest):
    def _render(self) -> tuple[str, Path]:
        sshd = self.need(_find("sshd"), "sshd", root=True)
        keygen = self.need(_find("ssh-keygen"), "ssh-keygen")
        root = self.tmp()
        conf_d = root / "sshd_config.d"
        conf_d.mkdir()
        shutil.copy(
            SYSTEM / "ssh" / "00-polaris-hardening.conf",
            conf_d / "00-polaris-hardening.conf",
        )
        template = (SYSTEM / "ssh" / "10-polaris-allowusers.conf.template").read_text(
            encoding="utf-8"
        )
        (conf_d / "10-polaris-allowusers.conf").write_text(
            template.replace("@ADMIN_USER@", "admin")
        )
        # A cloud-image style default that must LOSE to our 00- file (sshd: first value wins).
        (conf_d / "50-cloud-init.conf").write_text(
            "PasswordAuthentication yes\nPermitRootLogin yes\n"
        )
        hostkey = root / "hostkey"
        _run([keygen, "-q", "-t", "ed25519", "-N", "", "-f", str(hostkey)])
        main = root / "sshd_config"
        main.write_text(
            f"Include {conf_d}/*.conf\nHostKey {hostkey}\nPidFile {root}/sshd.pid\n"
        )
        return sshd, main

    def test_sshd_accepts_the_dropin_and_reports_hardened_values(self) -> None:
        sshd, main = self._render()
        if not Path("/run/sshd").is_dir():
            os.makedirs(
                "/run/sshd", mode=0o755, exist_ok=True
            )  # privilege-separation dir sshd -t insists on
        check = _run([sshd, "-t", "-f", str(main)])
        self.assertEqual(check.returncode, 0, check.stderr)
        dump = _run(
            [
                sshd,
                "-T",
                "-f",
                str(main),
                "-C",
                "user=admin,host=example-host,addr=192.0.2.10",
            ]
        )
        self.assertEqual(dump.returncode, 0, dump.stderr)
        values: dict[str, list[str]] = {}
        for line in dump.stdout.splitlines():
            key, _, value = line.partition(" ")
            values.setdefault(key, []).append(value)
        expected = {
            "passwordauthentication": ["no"],
            "kbdinteractiveauthentication": ["no"],
            "permitrootlogin": ["no"],
            "pubkeyauthentication": ["yes"],
            "authenticationmethods": ["publickey"],
            "permitemptypasswords": ["no"],
            "x11forwarding": ["no"],
            "allowagentforwarding": ["no"],
            "allowtcpforwarding": ["no"],
            "maxauthtries": ["3"],
            "logingracetime": ["30"],
            "clientaliveinterval": ["300"],
            "clientalivecountmax": ["2"],
        }
        for key, want in expected.items():
            with self.subTest(option=key):
                self.assertEqual(values.get(key), want)
        self.assertIn(values.get("permittunnel", [""])[0], {"no", "false"})
        self.assertEqual(sorted(values.get("allowusers", [])), ["admin", "ops-agent"])


class SquidParserTest(_ToolTest):
    def _render(self, root: Path, port: int) -> Path:
        text = (SYSTEM / "squid" / "squid.conf").read_text(encoding="utf-8")
        text = text.replace("127.0.0.1:3128", f"127.0.0.1:{port}")
        text = text.replace("/var/log/squid/", f"{root}/").replace(
            "/run/squid/squid.pid", f"{root}/squid.pid"
        )
        text = text.replace("/var/spool/squid", str(root))
        text += "\ncache_effective_user nobody\n"  # a user that exists everywhere, used only when run as root
        path = root / "squid.conf"
        path.write_text(text, encoding="utf-8")
        return path

    def test_squid_parses_the_config(self) -> None:
        squid = self.need(_find("squid"), "squid")
        root = self.tmp()
        conf = self._render(root, 3128)
        result = _run([squid, "-k", "parse", "-f", str(conf)])
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, output)
        self.assertNotRegex(output, r"(?m)^.*\b(ERROR|FATAL)\b.*$", output)

    def test_squid_denies_everything_outside_the_allowlist_and_logs_it(self) -> None:
        squid = self.need(_find("squid"), "squid", root=True)
        root = self.tmp()
        root.chmod(
            0o777
        )  # the daemon drops to an unprivileged user and must write here
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        conf = self._render(root, port)
        proc = subprocess.Popen(
            [squid, "-N", "-f", str(conf)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        self.addCleanup(lambda: proc.stdout and proc.stdout.close())
        self.addCleanup(proc.wait)
        self.addCleanup(proc.terminate)
        deadline = time.time() + 20
        while time.time() < deadline:
            if proc.poll() is not None:
                self.fail(
                    f"squid exited early: {(proc.stdout.read() if proc.stdout else '')[-800:]}"
                )
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.5).close()
                break
            except OSError:
                time.sleep(0.2)
        else:
            self.fail("squid did not start listening in time")

        def status(request: str) -> int:
            with socket.create_connection(("127.0.0.1", port), timeout=15) as sock:
                sock.sendall(request.encode("ascii"))
                first = sock.makefile("rb").readline().decode("ascii", "replace")
            match = re.match(r"HTTP/\d\.\d (\d{3})", first)
            self.assertIsNotNone(match, first)
            assert match is not None
            return int(match.group(1))

        def connect(target: str) -> int:
            return status(f"CONNECT {target} HTTP/1.1\r\nHost: {target}\r\n\r\n")

        denied = [
            "example.com:443",  # not on the allowlist
            "api.anthropic.com:8443",  # right host, wrong port
            "api.anthropic.com:80",
            "192.0.2.1:443",  # raw IP
            "[2001:db8::1]:443",  # raw IPv6
            "evil.api.anthropic.com:443",  # sub-domain: the allowlist is EXACT
            "api.anthropic.com.example.net:443",  # allowed name as a prefix of another
            "anthropic.com:443",
        ]
        for target in denied:
            with self.subTest(denied=target):
                self.assertEqual(connect(target), 403)
        with self.subTest(denied="plain HTTP GET"):
            self.assertEqual(
                status(
                    "GET http://api.anthropic.com/ HTTP/1.1\r\nHost: api.anthropic.com\r\n\r\n"
                ),
                403,
            )
        # An allowed name is NOT refused by policy. Without internet this is 503, with
        # internet 200; either way the policy let it through. 403 would mean a wrong deny.
        for target in (
            "api.anthropic.com:443",
            "claude.ai:443",
            "platform.claude.com:443",
            "API.ANTHROPIC.COM:443",
        ):
            with self.subTest(allowed=target):
                self.assertNotEqual(connect(target), 403)

        # What logrotate does: rename the log, then signal Squid with USR1. Squid must
        # open a new file and must not shuffle the old ones itself (logfile_rotate 0).
        (root / "access.log").rename(root / "access.log.1")
        proc.send_signal(signal.SIGUSR1)
        deadline = time.time() + 10
        while not (root / "access.log").exists() and time.time() < deadline:
            time.sleep(0.2)
        self.assertTrue((root / "access.log").exists(), "USR1 did not reopen the log")
        self.assertFalse((root / "access.log.0").exists(), "squid rotated by itself")

        proc.terminate()
        proc.wait(timeout=20)  # shutdown flushes the access log
        log = (root / "access.log.1").read_text(encoding="utf-8")
        self.assertGreaterEqual(
            log.count("TCP_DENIED"), len(denied) + 1, "denied requests must be logged"
        )


class SquidTmpfilesTest(_ToolTest):
    """S2: the override really replaces the package's rule, and repairs file owners.

    Runs the real systemd-tmpfiles against a throwaway root that holds the package's
    own three lines and fictional account numbers.
    """

    VENDOR = (
        "d /run/squid         0755 squid squid - -\n"
        "d /var/log/squid     0770 squid root  - -\n"
        "d /var/spool/squid   0750 squid squid - -\n"
    )

    def test_boot_keeps_the_proxy_as_owner_of_folders_and_files(self) -> None:
        tool = self.need(_find("systemd-tmpfiles"), "systemd-tmpfiles", root=True)
        root = self.tmp()
        for folder in (
            "etc/tmpfiles.d",
            "usr/lib/tmpfiles.d",
            "var/log/squid",
            "var/spool/squid",
        ):
            (root / folder).mkdir(parents=True)
        (root / "etc/passwd").write_text(
            "root:x:0:0::/root:/bin/sh\nsquid:x:23:23::/:/bin/false\n"
            "polaris-proxy:x:990:990::/:/bin/false\n",
            encoding="utf-8",
        )
        (root / "etc/group").write_text(
            "root:x:0:\nsquid:x:23:\npolaris-proxy:x:990:\n", encoding="utf-8"
        )
        (root / "usr/lib/tmpfiles.d/squid.conf").write_text(
            self.VENDOR, encoding="utf-8"
        )
        shutil.copy(SYSTEM / "tmpfiles.d" / "squid.conf", root / "etc/tmpfiles.d")
        # What a squid package upgrade leaves behind: everything owned by `squid`.
        log = root / "var/log/squid/access.log"
        log.write_text("x\n", encoding="utf-8")
        log.chmod(0o640)
        for path in (log, log.parent, root / "var/spool/squid"):
            os.chown(path, 23, 23)

        result = _run([tool, f"--root={root}", "--create", "squid.conf"])
        self.assertEqual(result.returncode, 0, result.stderr)

        def owner(rel: str) -> tuple[int, int, int]:
            info = (root / rel).stat()
            return info.st_uid, info.st_gid, info.st_mode & 0o7777

        self.assertEqual(owner("var/log/squid"), (990, 0, 0o770))
        self.assertEqual(owner("var/log/squid/access.log"), (990, 990, 0o640))
        self.assertEqual(owner("var/spool/squid"), (990, 990, 0o750))
        self.assertFalse((root / "run/squid").exists(), "the package file still ran")


class SquidLogrotateTest(_ToolTest):
    """S2: denial logs keep rotating in the folder as the step leaves it."""

    def _rotate(self, group: int) -> tuple[subprocess.CompletedProcess[str], Path]:
        tool = self.need(_find("logrotate"), "logrotate", root=True)
        root = self.tmp()
        logs = root / "log"
        logs.mkdir()
        (logs / "access.log").write_text("TCP_DENIED\n", encoding="utf-8")
        os.chown(logs / "access.log", 990, 990)
        os.chown(logs, 990, group)
        logs.chmod(0o770)
        text = (SYSTEM / "logrotate" / "squid").read_text(encoding="utf-8")
        text = text.replace("/var/log/squid/", f"{logs}/")
        signal = "/usr/bin/systemctl kill --kill-who=main -s USR1 squid.service"
        self.assertIn(signal, text)
        text = text.replace(signal, f"touch {root}/signalled")
        conf = root / "squid.logrotate"
        conf.write_text(text, encoding="utf-8")
        conf.chmod(0o644)
        return _run([tool, "-f", "-s", str(root / "state"), str(conf)]), root

    def test_it_rotates_and_signals(self) -> None:
        result, root = self._rotate(group=0)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((root / "log/access.log.1").is_file(), result.stderr)
        self.assertTrue((root / "signalled").is_file())

    def test_a_folder_writable_by_another_group_would_not_rotate(self) -> None:
        """Why the folder's group is root and not polaris-proxy."""
        _, root = self._rotate(group=990)
        self.assertFalse((root / "log/access.log.1").exists())


class SudoersParserTest(_ToolTest):
    """S11: sudo's own parser reads the file as nine commands for ops-agent, as root.

    It reads the file only. It does not show what `sudo -l` says on the host, where other
    rules or group membership could add rights (runbook step 18).
    """

    FILE = SYSTEM / "sudoers" / "polaris-ops-agent"

    def test_visudo_accepts_it(self) -> None:
        tool = self.need(_find("visudo"), "visudo")
        copy = self.tmp() / "polaris-ops-agent"
        copy.write_text(self.FILE.read_text(encoding="utf-8"), encoding="utf-8")
        copy.chmod(0o440)
        result = _run([tool, "-c", "-s", "-f", str(copy)])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_the_parsed_policy_is_nine_commands_for_one_user(self) -> None:
        tool = self.need(_find("cvtsudoers"), "cvtsudoers")
        result = _run([tool, "-f", "json", str(self.FILE)])
        self.assertEqual(result.returncode, 0, result.stderr)
        policy = json.loads(result.stdout)
        commands: list[str] = []
        for spec in policy["User_Specs"]:
            self.assertEqual(spec["User_List"], [{"username": "ops-agent"}])
            for part in spec["Cmnd_Specs"]:
                self.assertEqual(part["runasusers"], [{"username": "root"}])
                self.assertIn({"authenticate": False}, part["Options"])
                commands += [c["command"] for c in part["Commands"]]
        self.assertEqual(len(commands), 9)
        self.assertEqual(len(set(commands)), 9)
        for command in commands:
            self.assertRegex(command, r"^/usr/local/lib/agent-ops/agent-ops [a-z-]+$")


class PolarisLogrotateTest(_ToolTest):
    """S11 support: the file rotate-logs runs is accepted by logrotate."""

    def test_logrotate_reads_it(self) -> None:
        tool = self.need(_find("logrotate"), "logrotate", root=True)
        root = self.tmp()
        logs = root / "log"
        logs.mkdir()
        (logs / "example.log").write_text("x\n", encoding="utf-8")
        text = (SYSTEM / "logrotate" / "polaris").read_text(encoding="utf-8")
        # The test host has no polaris user; the `su` line is checked statically.
        text = text.replace("su polaris polaris", "su root root")
        conf = root / "polaris.logrotate"
        conf.write_text(text.replace("/var/log/polaris/", f"{logs}/"), "utf-8")
        conf.chmod(0o644)
        result = _run([tool, "-d", "-s", str(root / "state"), str(conf)])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotRegex(result.stderr, r"(?m)^error:(?!.*state file)")


class PostgresqlParserTest(_ToolTest):
    def test_postgresql_loads_hba_ident_and_role_sql(self) -> None:
        initdb = self.need(_pg_bin("initdb"), "initdb", root=True)
        pg_ctl = self.need(_pg_bin("pg_ctl"), "pg_ctl")
        psql = self.need(_pg_bin("psql"), "psql")
        runuser = self.need(_find("runuser"), "runuser")
        try:
            pwd.getpwnam("postgres")
        except KeyError:
            self.need(None, "the 'postgres' OS user")
        root = self.tmp()
        shutil.chown(root, "postgres")
        data, sock = root / "data", root / "sock"
        sock.mkdir()
        shutil.chown(sock, "postgres")
        for name in ("pg_hba.conf", "pg_ident.conf", "polaris.conf"):
            shutil.copy(SYSTEM / "postgresql" / name, root / name)
            shutil.chown(root / name, "postgres")
        sql = root / "01-create-role.sql"
        shutil.copy(SYSTEM / "postgresql" / "01-create-role.sql", sql)
        shutil.chown(sql, "postgres")
        as_pg = [runuser, "-u", "postgres", "--"]
        port = "54329"
        self.assertEqual(
            _run(
                [*as_pg, initdb, "-D", str(data), "-A", "trust", "-U", "postgres"]
            ).returncode,
            0,
        )
        with open(data / "postgresql.conf", "a", encoding="utf-8") as handle:
            handle.write(f"\ninclude '{root}/polaris.conf'\n")
        # Command-line settings override only what a throwaway server needs: where the
        # files are, the socket location and port, and a group that exists everywhere.
        options = (
            f"-c hba_file={root}/pg_hba.conf -c ident_file={root}/pg_ident.conf "
            f"-c unix_socket_directories={sock} -c port={port} -c unix_socket_group=postgres"
        )
        start = _run(
            [
                *as_pg,
                pg_ctl,
                "-D",
                str(data),
                "-o",
                options,
                "-l",
                str(root / "log"),
                "-w",
                "start",
            ]
        )
        self.addCleanup(
            lambda: _run([*as_pg, pg_ctl, "-D", str(data), "-m", "immediate", "stop"])
        )
        self.assertEqual(
            start.returncode,
            0,
            start.stderr + (root / "log").read_text(encoding="utf-8", errors="replace"),
        )

        def query(text: str) -> str:
            result = _run(
                [
                    *as_pg,
                    psql,
                    "-h",
                    str(sock),
                    "-p",
                    port,
                    "-U",
                    "postgres",
                    "-d",
                    "postgres",
                    "-X",
                    "-Atc",
                    text,
                ]
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout.strip()

        self.assertEqual(
            query("select count(*) from pg_hba_file_rules where error is not null"), "0"
        )
        self.assertEqual(query("select count(*) from pg_hba_file_rules"), "3")
        self.assertEqual(
            query("select count(*) from pg_hba_file_rules where type <> 'local'"), "0"
        )
        self.assertEqual(
            query(
                "select count(*) from pg_ident_file_mappings where error is not null"
            ),
            "0",
        )
        self.assertEqual(
            query(
                "select map_name||':'||sys_name||':'||pg_username from pg_ident_file_mappings"
            ),
            "polaris_map:polaris:polaris_rw",
        )
        self.assertEqual(query("show listen_addresses"), "")
        applied = _run(
            [
                *as_pg,
                psql,
                "-h",
                str(sock),
                "-p",
                port,
                "-U",
                "postgres",
                "-d",
                "postgres",
                "-X",
                "-v",
                "ON_ERROR_STOP=1",
                "-f",
                "-",
            ],
            stdin=sql.read_text(encoding="utf-8"),
        )
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertEqual(
            query(
                "select rolname||'|'||rolsuper||'|'||rolcreatedb||'|'||rolcreaterole||'|'||rolreplication"
                "||'|'||rolbypassrls||'|'||rolcanlogin from pg_roles where rolname = 'polaris_rw'"
            ),
            "polaris_rw|false|false|false|false|false|true",
        )
        self.assertEqual(
            query(
                "select count(*) from pg_roles where rolname !~ '^pg_' and rolname not in ('postgres','polaris_rw')"
            ),
            "0",
        )
        self.assertEqual(
            query(
                "select string_agg(datname, ',') from pg_database where not datistemplate"
            ),
            "postgres",
        )


if __name__ == "__main__":
    unittest.main()
