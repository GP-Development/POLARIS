"""Static tests for the privileged host config files in deploy/system/ (M0 step 1).

These read the files as plain text. They do not run any daemon and need no root, so
they run everywhere, including the plain CI job. They prove the *shape* of each control
(invariants S1, S2, S9, S11, S12; see docs/security/controls.md). They do NOT prove the
control works on a real host; that is the M0 exit test (tests/invariants/m0.sh).

Fictional fixtures only (S12). Standard-library unittest; pytest collects it too.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from typing import ClassVar

REPO = Path(__file__).resolve().parents[2]
SYSTEM = REPO / "deploy" / "system"

ALLOWED_DOMAINS = ["api.anthropic.com", "claude.ai", "platform.claude.com"]


def _read(rel: str) -> str:
    path = SYSTEM / rel
    assert path.is_file(), f"missing privileged file: deploy/system/{rel}"
    return path.read_text(encoding="utf-8")


def _active(rel: str, comment: str = "#") -> list[str]:
    """Non-empty, non-comment lines, stripped."""
    out: list[str] = []
    for raw in _read(rel).splitlines():
        line = raw.strip()
        if line and not line.startswith(comment):
            out.append(line)
    return out


def _header_comment(rel: str, comment: str = "#") -> str:
    """The leading comment block (up to the first non-comment line)."""
    lines: list[str] = []
    for raw in _read(rel).splitlines():
        if raw.startswith(comment) or not raw.strip():
            lines.append(raw)
            continue
        break
    return "\n".join(lines)


class HeaderTest(unittest.TestCase):
    """Every config file says what it does and which invariant it serves."""

    FILES: ClassVar[list[tuple[str, str]]] = [
        ("ssh/00-polaris-hardening.conf", "#"),
        ("ssh/10-polaris-allowusers.conf.template", "#"),
        ("ssh/ops-agent-authorized_keys.template", "#"),
        ("nftables/polaris-egress.nft", "#"),
        ("nftables/polaris-egress.service", "#"),
        ("squid/squid.conf", "#"),
        ("squid/squid.service.d/10-polaris-proxy.conf", "#"),
        ("postgresql/polaris.conf", "#"),
        ("postgresql/pg_hba.conf", "#"),
        ("postgresql/pg_ident.conf", "#"),
        ("postgresql/01-create-role.sql", "--"),
        ("dnf-automatic/automatic.conf", "#"),
    ]

    def test_every_file_names_its_invariant_and_purpose(self) -> None:
        for rel, comment in self.FILES:
            with self.subTest(file=rel):
                header = _header_comment(rel, comment)
                self.assertRegex(
                    header, r"\bS(?:[1-9]|1[0-2])\b|supports S\d+|no numbered invariant"
                )
                self.assertGreaterEqual(
                    len(header.strip().splitlines()), 3, "header too short"
                )


class SquidTest(unittest.TestCase):
    """S2: only three exact domains, CONNECT to 443, everything else denied and logged."""

    def setUp(self) -> None:
        self.lines = _active("squid/squid.conf")

    def _acl_values(self, name: str) -> list[str]:
        for line in self.lines:
            parts = line.split()
            if parts[:2] == ["acl", name]:
                return parts[3:]
        self.fail(f"no acl named {name}")

    def test_allowlist_is_exactly_the_three_exact_domains(self) -> None:
        dst = [ln for ln in self.lines if re.match(r"acl\s+\S+\s+dstdomain\b", ln)]
        self.assertEqual(len(dst), 1, "exactly one dstdomain acl")
        values = dst[0].split()[3:]
        self.assertEqual(sorted(values), sorted(ALLOWED_DOMAINS))

    def test_no_wildcard_or_leading_dot_anywhere(self) -> None:
        for line in self.lines:
            if line.startswith("acl") and "dstdomain" in line:
                for token in line.split()[3:]:
                    self.assertNotIn("*", token)
                    self.assertFalse(token.startswith("."), token)
        for line in self.lines:
            self.assertNotRegex(line, r"dstdom_regex\s+.*\*", "no regex allowlist")

    def test_connect_to_443_only(self) -> None:
        self.assertEqual(self._acl_values("tls_port"), ["443"])
        allow = [ln for ln in self.lines if ln.startswith("http_access allow")]
        self.assertEqual(len(allow), 1, "exactly one allow rule")
        for needed in ("connect_method", "tls_port", "allowed_domains"):
            self.assertIn(needed, allow[0].split())
        self.assertNotIn("!", allow[0], "the allow rule has only positive terms")

    def test_everything_else_is_denied_last(self) -> None:
        rules = [ln for ln in self.lines if ln.startswith("http_access")]
        self.assertEqual(rules[-1], "http_access deny all")
        allow_index = next(
            i for i, r in enumerate(rules) if r.startswith("http_access allow")
        )
        self.assertEqual(rules.count("http_access deny all"), 1)
        # Denials of non-CONNECT, other ports and IP literals come before the allow.
        before = " | ".join(rules[:allow_index])
        for needed in ("!connect_method", "!tls_port", "ip_literal"):
            self.assertIn(needed, before)

    def test_ip_literal_targets_are_denied(self) -> None:
        values = self._acl_values("ip_literal")
        self.assertTrue(any("0-9" in v for v in values), "an IPv4 literal pattern")
        self.assertTrue(any("\\[" in v for v in values), "an IPv6 literal pattern")

    def test_listens_on_loopback_3128_only(self) -> None:
        ports = [ln for ln in self.lines if re.match(r"(http|https)_port\b", ln)]
        self.assertEqual(ports, ["http_port 127.0.0.1:3128"])

    def test_denied_requests_are_logged_and_nothing_is_cached(self) -> None:
        self.assertTrue(
            any(
                re.match(r"access_log\s+(stdio|daemon|syslog)", ln) for ln in self.lines
            )
        )
        self.assertFalse(any(re.match(r"access_log\s+none", ln) for ln in self.lines))
        self.assertFalse(
            any(ln.startswith("log_access") for ln in self.lines),
            "log_access could hide denials",
        )
        self.assertIn("cache deny all", self.lines)

    def test_no_other_listeners(self) -> None:
        for directive in ("icp_port", "htcp_port", "snmp_port"):
            values = [
                ln.split()[1] for ln in self.lines if ln.startswith(directive + " ")
            ]
            self.assertTrue(
                all(v == "0" for v in values), f"{directive} must be 0 if set"
            )
        self.assertIn("snmp_port 0", self.lines)

    def test_service_runs_as_polaris_proxy_without_privileges(self) -> None:
        lines = _active("squid/squid.service.d/10-polaris-proxy.conf")
        self.assertIn("User=polaris-proxy", lines)
        self.assertIn("Group=polaris-proxy", lines)
        self.assertIn("NoNewPrivileges=yes", lines)
        self.assertIn("RuntimeDirectory=squid", lines)
        self.assertEqual(lines[0], "[Service]")


class NftablesTest(unittest.TestCase):
    """S2: drop every outbound packet from claude-svc except to the proxy on loopback."""

    def setUp(self) -> None:
        self.text = _read("nftables/polaris-egress.nft")
        self.lines = _active("nftables/polaris-egress.nft")

    def test_never_flushes_the_whole_ruleset(self) -> None:
        for line in self.lines:
            self.assertNotRegex(line, r"flush\s+ruleset")
            self.assertNotRegex(line, r"delete\s+table\s+inet\s+(?!polaris_egress)")
        self.assertNotIn("destroy", self.text)

    def test_owns_exactly_one_table_named_polaris_egress(self) -> None:
        tables = re.findall(r"^table\s+(\S+)\s+(\S+)", self.text, flags=re.MULTILINE)
        self.assertTrue(tables)
        for family, name in tables:
            self.assertEqual((family, name), ("inet", "polaris_egress"))

    def test_hooks_output_and_matches_claude_svc_only(self) -> None:
        self.assertRegex(self.text, r"type\s+filter\s+hook\s+output\s+priority")
        rules = [ln for ln in self.lines if ln.startswith("meta skuid")]
        self.assertEqual(len(rules), 3, "accept proxy, rate-limited log, drop")
        for rule in rules:
            self.assertTrue(rule.startswith('meta skuid "claude-svc"'), rule)

    def test_accept_rule_is_loopback_proxy_only(self) -> None:
        accept = [ln for ln in self.lines if ln.endswith(" accept") and "skuid" in ln]
        self.assertEqual(
            accept,
            [
                'meta skuid "claude-svc" oifname "lo" ip daddr 127.0.0.1 tcp dport 3128 accept'
            ],
        )

    def test_final_rule_drops_the_rest(self) -> None:
        rules = [ln for ln in self.lines if ln.startswith("meta skuid")]
        self.assertTrue(rules[-1].endswith(" drop"), rules[-1])
        self.assertEqual(
            sum(
                1 for ln in self.lines if re.search(r"\baccept\b", ln) and "skuid" in ln
            ),
            1,
        )

    def test_unit_loads_the_file_and_removes_only_its_own_table(self) -> None:
        unit = _active("nftables/polaris-egress.service")
        joined = "\n".join(unit)
        self.assertIn("Type=oneshot", unit)
        self.assertIn("RemainAfterExit=yes", unit)
        self.assertIn(
            "ExecStart=/usr/sbin/nft -f /etc/nftables/polaris-egress.nft", unit
        )
        self.assertIn("ExecStop=/usr/sbin/nft delete table inet polaris_egress", unit)
        self.assertNotRegex(joined, r"flush\s+ruleset")
        self.assertIn(
            "Before=network-pre.target",
            unit,
            "rules must exist before the network is up",
        )


class SshdTest(unittest.TestCase):
    """S9 (support): key-only SSH. sshd keeps the FIRST value it reads, hence the 00- name."""

    REQUIRED: ClassVar[dict[str, str]] = {
        "PasswordAuthentication": "no",
        "KbdInteractiveAuthentication": "no",
        "PermitRootLogin": "no",
        "PubkeyAuthentication": "yes",
        "AuthenticationMethods": "publickey",
        "PermitEmptyPasswords": "no",
        "X11Forwarding": "no",
        "AllowAgentForwarding": "no",
        "AllowTcpForwarding": "no",
        "PermitTunnel": "no",
        "MaxAuthTries": "3",
        "LoginGraceTime": "30",
        "ClientAliveInterval": "300",
        "ClientAliveCountMax": "2",
    }

    def setUp(self) -> None:
        self.options: dict[str, list[str]] = {}
        for line in _active("ssh/00-polaris-hardening.conf"):
            key, _, value = line.partition(" ")
            self.options.setdefault(key, []).append(value.strip())

    def test_required_options_have_the_exact_values(self) -> None:
        for key, value in self.REQUIRED.items():
            with self.subTest(option=key):
                self.assertEqual(self.options.get(key), [value])

    def test_no_option_is_set_twice(self) -> None:
        for key, values in self.options.items():
            self.assertEqual(len(values), 1, f"{key} set more than once")

    def test_filename_sorts_before_cloud_image_defaults(self) -> None:
        self.assertTrue((SYSTEM / "ssh" / "00-polaris-hardening.conf").is_file())

    def test_repo_file_names_no_real_user(self) -> None:
        # AllowUsers is generated from the template so no real admin name enters the repo.
        self.assertNotIn("AllowUsers", self.options)
        template = _active("ssh/10-polaris-allowusers.conf.template")
        self.assertEqual(template, ["AllowUsers @ADMIN_USER@ ops-agent"])

    def test_ops_agent_key_line_is_restricted_and_a_placeholder(self) -> None:
        self.assertEqual(
            _active("ssh/ops-agent-authorized_keys.template"),
            ["restrict,pty <owner-public-key>"],
        )


class PostgresqlTest(unittest.TestCase):
    """Supports S1: Unix socket only, peer auth, one login role, nothing else yet."""

    def test_no_tcp_listener_and_tight_socket(self) -> None:
        text = "\n".join(_active("postgresql/polaris.conf"))
        self.assertRegex(text, r"(?m)^listen_addresses\s*=\s*''\s*$")
        self.assertRegex(text, r"(?m)^unix_socket_permissions\s*=\s*0770\s*$")
        self.assertRegex(text, r"(?m)^unix_socket_group\s*=\s*'polaris'\s*$")
        self.assertRegex(
            text, r"(?m)^unix_socket_directories\s*=\s*'/run/postgresql'\s*$"
        )

    def test_hba_has_no_network_lines_and_ends_in_reject(self) -> None:
        rules = _active("postgresql/pg_hba.conf")
        self.assertEqual(
            rules,
            [
                "local   all   postgres     peer",
                "local   all   polaris_rw   peer map=polaris_map",
                "local   all   all          reject",
            ],
        )
        for rule in rules:
            self.assertTrue(rule.startswith("local"), rule)
            self.assertNotRegex(rule, r"\b(trust|password|md5|scram-sha-256)\b")

    def test_ident_maps_exactly_polaris_to_polaris_rw(self) -> None:
        self.assertEqual(
            _active("postgresql/pg_ident.conf"), ["polaris_map   polaris   polaris_rw"]
        )

    def test_sql_creates_only_the_one_login_role(self) -> None:
        statements = [
            ln
            for ln in _active("postgresql/01-create-role.sql", "--")
            if not ln.startswith("\\")
        ]
        sql = " ".join(statements)
        sql_up = sql.upper()
        self.assertEqual(sql_up.count("CREATE ROLE"), 1)
        self.assertIn("CREATE ROLE POLARIS_RW", sql_up)
        for needed in (
            "LOGIN",
            "NOSUPERUSER",
            "NOCREATEDB",
            "NOCREATEROLE",
            "NOREPLICATION",
            "NOBYPASSRLS",
        ):
            self.assertIn(needed, sql_up)
        for forbidden in (
            "CREATE DATABASE",
            "CREATE SCHEMA",
            "CREATE TABLE",
            "PASSWORD",
            "GRANT",
        ):
            self.assertNotIn(
                forbidden, sql_up, "database/schema/grants belong to M1 0001_init.sql"
            )
        self.assertRegex(sql_up, r"POLARIS_RW\s+WITH\s+LOGIN\s+NOSUPERUSER[^;]*;")


class DnfAutomaticTest(unittest.TestCase):
    """ADR 0004: shipped dormant. It may only download; the timer is masked at M0."""

    def test_dormant_config_downloads_but_never_applies_or_reboots(self) -> None:
        lines = _active("dnf-automatic/automatic.conf")
        self.assertIn("apply_updates = no", lines)
        self.assertIn("reboot = never", lines)
        self.assertIn("upgrade_type = default", lines)
        self.assertNotIn("apply_updates = yes", lines)


if __name__ == "__main__":
    unittest.main()
