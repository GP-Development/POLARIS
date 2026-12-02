"""S12: the files this step adds hold no identifying data.

The pre-commit hook (scripts/hooks/pre-commit) checks staged lines locally and needs a
private denylist that cannot exist in CI. This test is the CI-side backstop for the
GENERIC patterns, scoped to the host-hardening files. It adds one thing the hook does
not check: SSH public keys and private-key blocks. Fictional placeholders are allowed
(example-host, owner@example.com, 192.0.2.x, <owner-public-key>).

Standard-library unittest; pytest collects it too.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

SCANNED_GLOBS = [
    "deploy/system/**/*",
    "docs/runbook.md",
    "docs/security/controls.md",
    "docs/adr/*.md",
    ".github/pull_request_template.md",
    ".github/workflows/host-config-check.yml",
]

# Same allowances as scripts/hooks/pre-commit: documentation, loopback and private ranges.
ALLOWED_IP = re.compile(
    r"^(127\.|10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[01])\.|0\.0\.0\.0|192\.0\.2\.|"
    r"198\.51\.100\.|203\.0\.113\.|169\.254\.)"
)
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ALLOWED_EMAIL = re.compile(
    r"@(example\.(com|org|net)|users\.noreply\.github\.com|anthropic\.com)$"
)
OCID = re.compile(r"ocid1\.[a-z0-9]+\.[a-z0-9-]*\.[a-z0-9-]*\.[a-z0-9]{20,}")
PHONE = re.compile(r"(\+[0-9]{1,3}[ .-]?)?\(?[0-9]{3}\)?[ .-][0-9]{3}[ .-][0-9]{4}\b")
ANTHROPIC_TOKEN = re.compile(r"sk-ant-[A-Za-z0-9_-]{8,}")
# A real public key is a key type followed by a long base64 blob. Placeholders have '<'.
SSH_PUBLIC_KEY = re.compile(
    r"\b(ssh-(?:ed25519|rsa|dss)|ecdsa-sha2-nistp\d+|sk-ssh-ed25519@openssh\.com)\s+[A-Za-z0-9+/]{20,}={0,3}"
)
PRIVATE_KEY_BLOCK = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
SSH_FINGERPRINT = re.compile(r"\bSHA256:[A-Za-z0-9+/]{43}\b")


def _scanned_files() -> list[Path]:
    found: set[Path] = set()
    for pattern in SCANNED_GLOBS:
        for path in REPO.glob(pattern):
            if path.is_file():
                found.add(path)
    return sorted(found)


class NoIdentifyingDataTest(unittest.TestCase):
    def test_something_is_scanned(self) -> None:
        names = {p.relative_to(REPO).as_posix() for p in _scanned_files()}
        self.assertIn("docs/runbook.md", names)
        self.assertTrue(any(n.startswith("deploy/system/") for n in names))

    def _each_line(self) -> list[tuple[str, int, str]]:
        out: list[tuple[str, int, str]] = []
        for path in _scanned_files():
            rel = path.relative_to(REPO).as_posix()
            for number, line in enumerate(
                path.read_text(encoding="utf-8").splitlines(), 1
            ):
                out.append((rel, number, line))
        return out

    def _assert_none(self, label: str, hits: list[str]) -> None:
        # Report file:line and the pattern label only, never the matched text itself.
        self.assertEqual(hits, [], f"{label} found at: {hits}")

    def test_no_real_ip_addresses(self) -> None:
        hits = [
            f"{rel}:{n}"
            for rel, n, line in self._each_line()
            for ip in IPV4.findall(line)
            if not ALLOWED_IP.match(ip)
        ]
        self._assert_none("non-fictional IPv4 address", hits)

    def test_no_real_emails(self) -> None:
        hits = [
            f"{rel}:{n}"
            for rel, n, line in self._each_line()
            for mail in EMAIL.findall(line)
            if not ALLOWED_EMAIL.search(mail)
        ]
        self._assert_none("non-fictional email address", hits)

    def test_no_cloud_ids_phones_or_tokens(self) -> None:
        for label, pattern in (
            ("cloud resource ID", OCID),
            ("phone number", PHONE),
            ("Anthropic token", ANTHROPIC_TOKEN),
        ):
            with self.subTest(pattern=label):
                hits = [
                    f"{rel}:{n}"
                    for rel, n, line in self._each_line()
                    if pattern.search(line)
                ]
                self._assert_none(label, hits)

    def test_no_ssh_keys_or_fingerprints(self) -> None:
        for label, pattern in (
            ("SSH public key", SSH_PUBLIC_KEY),
            ("private key block", PRIVATE_KEY_BLOCK),
            ("SSH key fingerprint", SSH_FINGERPRINT),
        ):
            with self.subTest(pattern=label):
                hits = [
                    f"{rel}:{n}"
                    for rel, n, line in self._each_line()
                    if pattern.search(line)
                ]
                self._assert_none(label, hits)

    def test_the_detectors_actually_detect(self) -> None:
        """A scanner that never fires proves nothing: feed it known-bad fixtures."""
        fake_key = "ssh-ed25519 " + "A" * 40
        self.assertTrue(SSH_PUBLIC_KEY.search(fake_key))
        self.assertIsNone(SSH_PUBLIC_KEY.search("restrict,pty <owner-public-key>"))
        self.assertTrue(
            PRIVATE_KEY_BLOCK.search("-----BEGIN OPENSSH " + "PRIVATE KEY-----")
        )
        # Built from fragments so this file itself holds no real-looking literal (S12 hook).
        public_ip = ".".join(map(str, (8, 8, 8, 8)))
        real_mail = "someone" + "@" + "real-company" + ".io"
        self.assertTrue(IPV4.search(public_ip) and not ALLOWED_IP.match(public_ip))
        self.assertTrue(
            ALLOWED_IP.match("192.0.2.10") and ALLOWED_IP.match("127.0.0.1")
        )
        self.assertTrue(EMAIL.search(real_mail) and not ALLOWED_EMAIL.search(real_mail))
        self.assertTrue(ALLOWED_EMAIL.search("owner@example.com"))
        self.assertTrue(OCID.search("ocid1.instance.oc1." + "." + "a" * 30))
        self.assertTrue(ANTHROPIC_TOKEN.search("sk-ant-" + "x" * 12))
        self.assertTrue(SSH_FINGERPRINT.search("SHA256:" + "a" * 43))


if __name__ == "__main__":
    unittest.main()
