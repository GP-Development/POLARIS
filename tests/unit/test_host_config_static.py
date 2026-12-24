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
        ("selinux/polaris_squid_nnp.cil", ";"),
        ("tmpfiles.d/squid.conf", "#"),
        ("logrotate/squid", "#"),
        ("systemd/polaris-job@.service", "#"),
        ("polkit/50-polaris-jobs.rules", "//"),
        ("postgresql/polaris.conf", "#"),
        ("postgresql/pg_hba.conf", "#"),
        ("postgresql/pg_ident.conf", "#"),
        ("postgresql/01-create-role.sql", "--"),
        ("dnf-automatic/automatic.conf", "#"),
        ("agent-ops/agent-ops", "#"),
        ("sudoers/polaris-ops-agent", "#"),
        ("journald/10-polaris.conf", "#"),
        ("logrotate/polaris", "#"),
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


class SudoersTest(unittest.TestCase):
    """S11: ops-agent's sudo rights are nine exact command lines and two safe settings."""

    REL = "sudoers/polaris-ops-agent"

    def test_only_defaults_for_ops_agent_and_its_nine_lines(self) -> None:
        lines = _active(self.REL)
        defaults = [line for line in lines if line.startswith("Defaults")]
        self.assertEqual(
            defaults,
            [
                "Defaults:ops-agent env_reset, !setenv, use_pty",
                'Defaults:ops-agent secure_path="/usr/sbin:/usr/bin"',
            ],
        )
        grants = [line for line in lines if not line.startswith("Defaults")]
        self.assertEqual(len(grants), 9)
        for line in grants:
            with self.subTest(line=line):
                self.assertRegex(
                    line,
                    r"^ops-agent ALL=\(root\) NOPASSWD: "
                    r"/usr/local/lib/agent-ops/agent-ops [a-z-]+$",
                )

    def test_nothing_widens_the_grant(self) -> None:
        text = "\n".join(_active(self.REL))
        for bad in (r"\*", r"\?", r"\bSETENV\b", r"env_keep", r"#include", r"@include"):
            with self.subTest(pattern=bad):
                self.assertNotRegex(text, bad)


class OpsLogConfigTest(unittest.TestCase):
    """S11 support: the limits rotate-logs applies are the reviewed ones."""

    def test_journald_is_persistent_and_capped(self) -> None:
        self.assertEqual(
            _active("journald/10-polaris.conf"),
            ["[Journal]", "Storage=persistent", "SystemMaxUse=500M"],
        )

    def test_polaris_logs_rotate_as_polaris_never_as_root(self) -> None:
        lines = _active("logrotate/polaris")
        self.assertEqual(lines[0], "/var/log/polaris/*.log {")
        self.assertIn("su polaris polaris", lines)
        for script in ("postrotate", "prerotate", "firstaction", "lastaction"):
            self.assertNotIn(script, lines)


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


class SquidSelinuxTest(unittest.TestCase):
    """S2: one narrow rule lets Squid enter squid_t while it keeps NoNewPrivileges."""

    MODULE = "selinux/polaris_squid_nnp.cil"

    def test_the_module_is_exactly_one_nnp_transition_rule(self) -> None:
        self.assertEqual(
            _active(self.MODULE, ";"),
            ["(allow init_t squid_t (process2 (nnp_transition)))"],
        )

    def test_no_other_policy_module_is_shipped(self) -> None:
        found = sorted(
            path.relative_to(SYSTEM).as_posix()
            for pattern in ("*.cil", "*.te", "*.pp")
            for path in SYSTEM.rglob(pattern)
        )
        self.assertEqual(found, [self.MODULE])

    def test_nothing_makes_a_domain_permissive(self) -> None:
        for line in _active(self.MODULE, ";"):
            self.assertNotIn("permissive", line)

    def test_squid_keeps_no_new_privileges(self) -> None:
        lines = _active("squid/squid.service.d/10-polaris-proxy.conf")
        self.assertEqual(
            [ln for ln in lines if ln.startswith("NoNewPrivileges=")],
            ["NoNewPrivileges=yes"],
        )


class SquidOwnershipTest(unittest.TestCase):
    """S2: the package assumes the user `squid`; boot, upgrade and rotation must not."""

    def test_tmpfiles_override_is_exactly_the_reviewed_lines(self) -> None:
        self.assertEqual(
            [line.split() for line in _active("tmpfiles.d/squid.conf")],
            [
                ["d", "/var/log/squid", "0770", "polaris-proxy", "root", "-", "-"],
                [
                    "Z",
                    "/var/log/squid/*",
                    "-",
                    "polaris-proxy",
                    "polaris-proxy",
                    "-",
                    "-",
                ],
                [
                    "d",
                    "/var/spool/squid",
                    "0750",
                    "polaris-proxy",
                    "polaris-proxy",
                    "-",
                    "-",
                ],
                [
                    "Z",
                    "/var/spool/squid/*",
                    "-",
                    "polaris-proxy",
                    "polaris-proxy",
                    "-",
                    "-",
                ],
            ],
        )

    def test_rotation_signals_the_unit_and_never_runs_squid_itself(self) -> None:
        lines = _active("logrotate/squid")
        self.assertNotRegex("\n".join(lines), r"squid\s+-k")
        start, end = lines.index("postrotate"), lines.index("endscript")
        self.assertEqual(
            lines[start + 1 : end],
            ["/usr/bin/systemctl kill --kill-who=main -s USR1 squid.service"],
        )
        self.assertIn("/var/log/squid/*.log {", lines)

    def test_squid_does_not_rotate_on_its_own(self) -> None:
        self.assertIn("logfile_rotate 0", _active("squid/squid.conf"))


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


def _unit_settings(rel: str) -> list[tuple[str, str, str]]:
    """(section, key, value) for every setting in a systemd unit file, in file order.

    systemd treats a line that starts with `#` or `;` as a comment and does NOT support
    comments after a value, so only whole-line comments are skipped here. A trailing
    `# note` after a value would become part of the value, and this reads it that way.
    """
    out: list[tuple[str, str, str]] = []
    section = ""
    for raw in _read(rel).splitlines():
        line = raw.strip()
        if not line or line[0] in "#;":
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1]
            continue
        key, sep, value = line.partition("=")
        assert sep, f"not a setting in {rel}: {line!r}"
        out.append((section, key.strip(), value.strip()))
    return out


class JobUnitTest(unittest.TestCase):
    """S1 + S2: the sandbox every agent job runs in (polaris-job@.service).

    Static shape only: the file says what the roadmap says, once, with nothing added.
    It does NOT prove a job cannot read /etc/polaris/secrets or reach a blocked host;
    that is the M0 exit test on the real host (tests/invariants/m0.sh).
    """

    REL = "systemd/polaris-job@.service"
    JOB_DIR = "/srv/polaris/jobs/%i"
    CLAUDE_DIR = "/var/lib/claude-svc/.claude"

    # Every setting the unit may contain. Anything else is a review event: a new line
    # here (extra hardening, a new path, a new user) must be a deliberate change to
    # this table, in the same PR, with the owner's approval.
    EXPECTED_SERVICE: ClassVar[dict[str, str]] = {
        "ExecStart": "/usr/bin/true",  # placeholder until M1 step 5 (the job runner)
        "User": "claude-svc",
        "Environment": "HTTPS_PROXY=http://127.0.0.1:3128",
        "IPAddressDeny": "any",
        "IPAddressAllow": "localhost",
        "ProtectSystem": "strict",
        "PrivateTmp": "yes",
        "ReadWritePaths": f"{JOB_DIR} {CLAUDE_DIR}",
        "InaccessiblePaths": "/etc/polaris",
        "NoNewPrivileges": "yes",
        "CapabilityBoundingSet": "",
        "AmbientCapabilities": "",
        "MemoryMax": "1.5G",
        "RuntimeMaxSec": "3600",
    }

    def setUp(self) -> None:
        self.settings = _unit_settings(self.REL)
        self.service = [(k, v) for s, k, v in self.settings if s == "Service"]

    def _values(self, key: str) -> list[str]:
        return [v for k, v in self.service if k == key]

    def test_every_value_is_exactly_what_the_roadmap_says(self) -> None:
        # S1 and S2. One line per key: systemd lets a later line override an earlier
        # one, so a duplicate would silently win over the value checked here.
        for key, want in self.EXPECTED_SERVICE.items():
            with self.subTest(key=key):
                self.assertEqual(self._values(key), [want])

    def test_nothing_else_is_set_and_no_install_section(self) -> None:
        # Nothing is added unasked (no ProtectHome, SystemCallFilter, ... yet), and the
        # unit is never "enabled": polaris starts it by name, through polkit.
        self.assertEqual(
            sorted({k for k, _ in self.service}), sorted(self.EXPECTED_SERVICE)
        )
        self.assertEqual(
            [(s, k) for s, k, _ in self.settings if s != "Service"],
            [("Unit", "Description")],
        )
        self.assertNotIn("[Install]", _read(self.REL))

    def test_network_is_localhost_only_and_uses_the_proxy(self) -> None:
        # S2. The unit is the coarse layer: all of localhost. The narrow layer (only
        # 127.0.0.1:3128) is the nftables rule. "localhost" also covers the DNS stub,
        # so this setting alone does not close a DNS channel (ADR 0009, ADR 0003).
        self.assertEqual(self._values("IPAddressDeny"), ["any"])
        self.assertEqual(self._values("IPAddressAllow"), ["localhost"])
        self.assertEqual(
            self._values("Environment"), ["HTTPS_PROXY=http://127.0.0.1:3128"]
        )
        # The proxy address is the one Squid listens on (kept in step with SquidTest).
        self.assertIn("http_port 127.0.0.1:3128", _active("squid/squid.conf"))

    def test_filesystem_is_read_only_except_the_job_folder_and_claude_dir(self) -> None:
        # S1. Exactly two writable paths. No root, no parent folder, no '-' prefix:
        # a missing folder must stop the unit, not start it with less than expected.
        self.assertEqual(self._values("ProtectSystem"), ["strict"])
        self.assertEqual(self._values("PrivateTmp"), ["yes"])
        paths = self._values("ReadWritePaths")
        self.assertEqual(len(paths), 1)
        self.assertEqual(paths[0].split(), [self.JOB_DIR, self.CLAUDE_DIR])
        for path in paths[0].split():
            self.assertFalse(path.startswith(("-", "+", "!")), path)
        self.assertEqual(self._values("InaccessiblePaths"), ["/etc/polaris"])
        # %h would be /root in a system unit (the manager's home), not claude-svc's.
        for _, _, value in self.settings:
            self.assertNotIn("%h", value)
            self.assertNotIn("%u", value)

    def test_runs_as_claude_svc_with_no_extra_rights(self) -> None:
        # S1. No groups added (polaris, polaris-read), no dynamic user, no `+` prefix
        # on a command (it would run outside the sandbox with full privileges).
        self.assertEqual(self._values("User"), ["claude-svc"])
        self.assertEqual(self._values("NoNewPrivileges"), ["yes"])
        keys = {k for _, k, _ in self.settings}
        for forbidden in (
            "Group",
            "SupplementaryGroups",
            "DynamicUser",
            "PermissionsStartOnly",
            "ExecStartPre",
            "ExecStartPost",
            "ExecStop",
            "EnvironmentFile",
        ):
            self.assertNotIn(forbidden, keys)
        for command in self._values("ExecStart"):
            self.assertFalse(command.startswith(("+", "!", "@", "-", ":")), command)

    def test_capability_set_is_empty_and_nothing_adds_to_it(self) -> None:
        # S1. An empty assignment means "the empty set" in systemd. A later
        # `CapabilityBoundingSet=CAP_X` line would add power back, so each key must
        # appear exactly once, and empty.
        for key in ("CapabilityBoundingSet", "AmbientCapabilities"):
            with self.subTest(key=key):
                self.assertEqual(self._values(key), [""])

    def test_resource_limits(self) -> None:
        # S1 (containment). A runaway job is bounded in memory and in time.
        self.assertEqual(self._values("MemoryMax"), ["1.5G"])
        self.assertEqual(self._values("RuntimeMaxSec"), ["3600"])

    def test_execstart_is_a_flagged_placeholder(self) -> None:
        # The real job runner is M1 step 5. Until then the unit does nothing, and the
        # header says so, so replacing it is visible in review.
        self.assertEqual(self._values("ExecStart"), ["/usr/bin/true"])
        header = _header_comment(self.REL)
        self.assertRegex(header, r"(?i)placeholder")
        self.assertRegex(header, r"M1")

    def test_header_names_both_invariants(self) -> None:
        header = _header_comment(self.REL)
        self.assertRegex(header, r"\bS1\b")
        self.assertRegex(header, r"\bS2\b")
        self.assertIn("[privileged file]", header)

    def test_no_secret_path_or_credential_in_the_unit(self) -> None:
        # The job holds no secret (S1) and no secret is passed through the unit.
        for _, key, value in self.settings:
            self.assertNotIn("secrets", value, key)
            self.assertNotRegex(value, r"(?i)token|password|sk-ant-|ghp_", key)


class PolkitRuleStaticTest(unittest.TestCase):
    """S1 + S11: the polkit rule that lets `polaris` start and stop job units, and nothing else.

    Static shape only: these read the rule as text and pin every literal in it. The
    allow/refuse logic itself is run by PolkitRuleExecTest in test_host_config_parsers.py.
    Neither proves polkitd on the real host loads or applies the rule; that is T-057 and
    the M0 exit test (tests/invariants/m0.sh).
    """

    REL = "polkit/50-polaris-jobs.rules"
    INSTALL_PATH = "/etc/polkit-1/rules.d/50-polaris-jobs.rules"
    ACTION = "org.freedesktop.systemd1.manage-units"
    # The one pattern a unit name must match (ADR 0010). Anchored, no flags.
    PATTERN = r"/^polaris-job@[a-z0-9][a-z0-9-]{0,63}\.service$/"

    def setUp(self) -> None:
        self.text = _read(self.REL)
        self.code = "\n".join(_active(self.REL, "//"))

    def test_header_names_both_invariants_and_the_install_path(self) -> None:
        header = _header_comment(self.REL, "//")
        self.assertRegex(header, r"\bS1\b")
        self.assertRegex(header, r"\bS11\b")
        self.assertIn("[privileged file]", header)
        self.assertIn(self.INSTALL_PATH, header)
        self.assertRegex(header, r"(?i)runbook")

    def test_only_whole_line_comments(self) -> None:
        # A `//` after code could hide a changed line from the checks below.
        self.assertNotIn("//", self.code)
        self.assertNotIn("/*", self.text)

    def test_exactly_one_rule_and_exactly_one_yes(self) -> None:
        self.assertEqual(self.code.count("polkit.addRule("), 1)
        self.assertEqual(self.code.count("polkit.Result.YES"), 1)
        for forbidden in ("AUTH_", "Result.NO", "NOT_HANDLED"):
            self.assertNotIn(forbidden, self.code)

    def test_every_return_is_yes_or_no_decision(self) -> None:
        # Fall-through, never an explicit NO and never an authentication prompt: every
        # refusal is `return null;` (ADR 0010), so no other rule is overridden.
        returns = re.findall(r"\breturn\b[^;]*;", self.code)
        self.assertGreaterEqual(len(returns), 2)
        for statement in returns:
            self.assertIn(statement, ("return null;", "return polkit.Result.YES;"))

    def test_the_literals_are_exact(self) -> None:
        self.assertIn(f'action.id !== "{self.ACTION}"', self.code)
        self.assertEqual(self.code.count('"polaris"'), 1)
        self.assertIn('subject.user !== "polaris"', self.code)
        self.assertIn('action.lookup("unit")', self.code)
        self.assertIn('action.lookup("verb")', self.code)
        self.assertEqual(self.code.count('"start"'), 1)
        self.assertEqual(self.code.count('"stop"'), 1)
        verbs = re.findall(r'(?<!typeof )\bverb\s*(?:!==|===)\s*"([^"]*)"', self.code)
        self.assertEqual(sorted(verbs), ["start", "stop"])
        # Strict comparison only: `==` would coerce types.
        self.assertNotRegex(self.code, r"(?<![!=<>])==(?!=)")
        self.assertNotRegex(self.code, r"!=(?!=)")

    def test_the_unit_pattern_is_the_one_in_the_adr_and_has_no_flags(self) -> None:
        literals = re.findall(r"/\^[^/\n]*\$/[a-z]*", self.code)
        self.assertEqual(literals, [self.PATTERN])
        self.assertIn(f"{self.PATTERN}.test(unit)", self.code)
        self.assertNotIn("*", self.PATTERN)  # nothing in the pattern is open-ended
        for regex_call in ("new RegExp", "RegExp(", ".match(", ".search(", ".replace("):
            self.assertNotIn(regex_call, self.code)

    def test_both_details_must_be_strings_before_they_are_used(self) -> None:
        self.assertIn('typeof unit !== "string"', self.code)
        self.assertIn('typeof verb !== "string"', self.code)

    def test_the_lookup_is_guarded_by_try_and_catch(self) -> None:
        # A lookup that throws must end in `return null;`, never in an uncaught error.
        self.assertEqual(self.code.count("try {"), 1)
        self.assertEqual(self.code.count("catch ("), 1)

    def test_nothing_that_runs_code_or_a_command(self) -> None:
        for forbidden in (
            "eval",
            "Function(",
            "polkit.spawn",
            "require",
            "import",
            "process",
            "setTimeout",
            "polkit.log",
        ):
            with self.subTest(word=forbidden):
                self.assertNotIn(forbidden, self.code)

    def test_plain_es5_only(self) -> None:
        # polkit's own JavaScript engine on the host may differ from the one the tests
        # use, so only syntax every engine accepts is allowed.
        for pattern in (
            r"\blet\b",
            r"\bconst\b",
            r"=>",
            r"`",
            r"\bclass\b",
            r"\basync\b",
            r"\bawait\b",
            r"\.\.\.",
            r"\bSymbol\b",
            r"\.(?:startsWith|endsWith|includes|padStart|padEnd|repeat|trimStart|trimEnd)\(",
        ):
            with self.subTest(pattern=pattern):
                self.assertNotRegex(self.code, pattern)

    def test_no_secret_or_identifying_value(self) -> None:
        # S12 and S1: a rule is public config; no secret path, token or real name.
        self.assertNotRegex(self.text, r"(?i)secrets|token|password|sk-ant-|ghp_")
        self.assertNotRegex(
            self.text, r"[\w.+-]+@(?!example\.com)[\w-]+\.(?:com|org|net|io|dev)\b"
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
