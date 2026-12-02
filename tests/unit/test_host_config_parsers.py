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

import os
import pwd
import re
import shutil
import socket
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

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

        proc.terminate()
        proc.wait(timeout=20)  # shutdown flushes the access log
        log = (root / "access.log").read_text(encoding="utf-8")
        self.assertGreaterEqual(
            log.count("TCP_DENIED"), len(denied) + 1, "denied requests must be logged"
        )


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
