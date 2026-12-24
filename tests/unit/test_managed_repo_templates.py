"""S6 and S12: the files POLARIS hands to managed repos (templates/managed-repo/).

CODEOWNERS asks for the owner's review when a change touches a path that judges or steers
the agent (ADR 0024). It only asks: nothing is blocked until a ruleset in the managed repo
requires code owner review.

policy.yml is the frame the S6 rules plug into (ADR 0025). It runs on pull requests that
an agent or a stranger wrote, so it is held to an allow-list: any key, expression or
trigger not named here fails. Its scripts are also run for real, with bash and git, on a
fictional repository. A PR can still edit its own copy of the workflow; no test can stop
that.

The templates live in a public repo, so they name only a placeholder owner and are scanned
with the same generic identity patterns as the host files (S12). A real handle goes into
each managed repo's copy (T-067), never here.

Standard-library unittest; pytest collects it too.
"""

from __future__ import annotations

import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType

from test_no_identifying_data import (
    ALLOWED_EMAIL,
    ALLOWED_IP,
    ANTHROPIC_TOKEN,
    EMAIL,
    IPV4,
    OCID,
    PHONE,
    PRIVATE_KEY_BLOCK,
    SSH_FINGERPRINT,
    SSH_PUBLIC_KEY,
)

REPO = Path(__file__).resolve().parents[2]
TEMPLATES = REPO / "templates"
CODEOWNERS = TEMPLATES / "managed-repo" / "CODEOWNERS"
PLACEHOLDER_OWNER = "@example-owner"
MANAGED = TEMPLATES / "managed-repo"
POLICY_REL = ".github/workflows/policy.yml"
POLICY = MANAGED / POLICY_REL
FETCH_STEP = "Fetch the merge commit (read-only token, no working tree)"
LIST_STEP = "List changed files"

# Exact patterns, because a leading slash changes the meaning: `/.github/` is only the
# top-level folder, while `.claude/` and `CLAUDE.md` match at any depth.
REQUIRED_PATTERNS = (
    "/.github/",
    "/tests/acceptance/",
    "/benchmarks/",
    "CLAUDE.md",
    "/docs/polaris/",
    ".claude/",
    "/.mcp.json",
    "/.gitleaks.toml",
    "/.gitleaksignore",
)

# GitHub does not support these in CODEOWNERS, so a line using them protects nothing.
UNSUPPORTED = re.compile(r"^(!|\\#)|[\[\]]")


def _rules(text: str) -> list[list[str]]:
    """Each rule line split into [pattern, owner, ...]; comments and blanks dropped."""
    rules = [line.split("#", 1)[0].split() for line in text.splitlines()]
    return [rule for rule in rules if rule]


def _bad_owner_rules(text: str) -> list[str]:
    """Patterns not owned by exactly the placeholder.

    The last matching line wins, so a later line with another owner, or with none, would
    silently take the review away.
    """
    return [rule[0] for rule in _rules(text) if rule[1:] != [PLACEHOLDER_OWNER]]


def _identity_hits(line: str) -> list[str]:
    """Labels of the identifying patterns found in a line (never the matched text)."""
    hits = [
        label
        for label, pattern in (
            ("cloud resource ID", OCID),
            ("phone number", PHONE),
            ("Anthropic token", ANTHROPIC_TOKEN),
            ("SSH public key", SSH_PUBLIC_KEY),
            ("private key block", PRIVATE_KEY_BLOCK),
            ("SSH key fingerprint", SSH_FINGERPRINT),
        )
        if pattern.search(line)
    ]
    if any(not ALLOWED_IP.match(ip) for ip in IPV4.findall(line)):
        hits.append("IPv4 address")
    if any(not ALLOWED_EMAIL.search(mail) for mail in EMAIL.findall(line)):
        hits.append("email address")
    return hits


# Every key the workflow may hold, as a dotted path. An allow-list, so `uses`, `if`,
# `continue-on-error`, `secrets`, job-level `permissions`, path or branch filters and any
# other trigger (`pull_request_target` included) are refused without being named.
ALLOWED_KEYS = frozenset(
    (
        "name",
        "on",
        "on.pull_request",
        "on.pull_request.types",
        "permissions",
        "permissions.contents",
        "concurrency",
        "concurrency.group",
        "concurrency.cancel-in-progress",
        "jobs",
        "jobs.policy",
        "jobs.policy.runs-on",
        "jobs.policy.timeout-minutes",
        "jobs.policy.steps",
        "jobs.policy.steps.name",
        "jobs.policy.steps.env",
        "jobs.policy.steps.run",
        "jobs.policy.steps.env.REPO",
        "jobs.policy.steps.env.SHA",
        "jobs.policy.steps.env.HEAD_SHA",
        "jobs.policy.steps.env.GH_TOKEN",
    )
)
EXACT_VALUES = {
    "on.pull_request.types": "[opened, synchronize, reopened, edited]",
    "permissions": "",
    "permissions.contents": "read",
    "jobs.policy.runs-on": "ubuntu-24.04",
}
ALLOWED_EXPRESSIONS = frozenset(
    (
        "github.repository",
        "github.sha",
        "github.token",
        "github.event.pull_request.head.sha",
        "github.event.pull_request.number",
    )
)
EXPRESSION = re.compile(r"\$\{\{\s*(.*?)\s*\}\}")
KEY_LINE = re.compile(r"^( *)(- )?([A-Za-z_][A-Za-z0-9_-]*):(?: +(.*))?$")


def _parse(text: str) -> tuple[list[tuple[str, str]], dict[str, str], list[str]]:
    """(key path, value) pairs, `run:` scripts by step name, and unreadable lines.

    Not a YAML parser. It reads only the plain block style the template uses and reports
    everything else (quoted keys, flow mappings, multi-line values), so nothing can hide
    from the checks in a form it does not understand.
    """
    pairs: list[tuple[str, str]] = []
    scripts: dict[str, str] = {}
    unreadable: list[str] = []
    parents: list[tuple[int, str]] = []
    step = ""
    lines = text.split("\n")
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = KEY_LINE.match(line)
        if not match:
            unreadable.append(line)
            continue
        indent = len(match[1]) + len(match[2] or "")
        key, value = match[3], (match[4] or "").strip()
        while parents and parents[-1][0] >= indent:
            parents.pop()
        path = ".".join([name for _, name in parents] + [key])
        parents.append((indent, key))
        pairs.append((path, value))
        if path == "jobs.policy.steps.name":
            step = value
        if key == "run" and value == "|":
            body: list[str] = []
            while index < len(lines) and (
                not lines[index].strip()
                or len(lines[index]) - len(lines[index].lstrip()) > indent
            ):
                body.append(lines[index][indent + 2 :])
                index += 1
            scripts[step] = "\n".join(body)
        elif value.startswith(("|", ">", "&", "*", "{", '"', "'")) or (
            value.startswith("[") and path != "on.pull_request.types"
        ):
            unreadable.append(line)
    return pairs, scripts, unreadable


def _violations(text: str) -> list[str]:
    """Everything about the workflow that breaks its least-privilege frame."""
    pairs, scripts, unreadable = _parse(text)
    found = [f"unreadable line: {line.strip()}" for line in unreadable]
    found += [
        f"key not allowed: {path}" for path, _ in pairs if path not in ALLOWED_KEYS
    ]
    for path, expected in EXACT_VALUES.items():
        values = [value for key, value in pairs if key == path]
        if values != [expected]:
            found.append(f"{path} must appear once, as '{expected}'")
    found += [
        f"expression not allowed: {expression}"
        for expression in EXPRESSION.findall(text)
        if expression not in ALLOWED_EXPRESSIONS
    ]
    if text.count("github.token") > 1:
        found.append("the token is handed to more than one place")
    if any("${{" in script for script in scripts.values()):
        found.append("expression inside a run script (script injection)")
    if sum(path == "jobs.policy.steps.run" for path, _ in pairs) != len(scripts):
        found.append("every run must be a named `run: |` block")
    return found


def _load_docsync() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "docsync_for_templates", REPO / "scripts" / "docsync.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _docsync_failures(root: Path) -> list[str]:
    """docsync's own workflow rules, run with the template folder as the repository."""
    docsync = _load_docsync()
    report = docsync.Report()
    docsync.check_workflows(root, [POLICY_REL], False, report)
    return list(report.failures)


class PolicyWorkflowTest(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(POLICY.is_file(), "the policy.yml template is missing")
        self.text = POLICY.read_text(encoding="utf-8")

    def test_passes_the_docsync_workflow_rules(self) -> None:
        self.assertEqual(_docsync_failures(MANAGED), [])

    def test_least_privilege_frame(self) -> None:
        self.assertEqual(_violations(self.text), [])

    def test_the_two_steps_the_rules_build_on_exist(self) -> None:
        self.assertEqual(list(_parse(self.text)[1]), [FETCH_STEP, LIST_STEP])


class PolicyScriptsTest(unittest.TestCase):
    """Run the template's own scripts on a fictional pull request (no network).

    The later S6 rules (T-062 to T-065) add their fixture PRs here.
    """

    def setUp(self) -> None:
        self.assertTrue(POLICY.is_file(), "the policy.yml template is missing")
        self.scripts = _parse(POLICY.read_text(encoding="utf-8"))[1]
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.server = self.root / "server" / "example-owner" / "example-repo"
        self.work = self.root / "work"
        self.runner_temp = self.root / "runner-temp"
        for folder in (self.server, self.work, self.runner_temp):
            folder.mkdir(parents=True)
        config = self.root / "gitconfig"
        # Redirects the script's GitHub URL to the local fixture repository.
        config.write_text(
            f'[url "file://{self.root}/server/"]\n'
            "\tinsteadOf = https://github.com/\n"
            "[user]\n\tname = Example\n\temail = owner@example.com\n"
            "[init]\n\tdefaultBranch = main\n"
            "[uploadpack]\n\tallowAnySHA1InWant = true\n",
            encoding="utf-8",
        )
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": str(self.root),
            "GIT_CONFIG_GLOBAL": str(config),
            "GIT_CONFIG_NOSYSTEM": "1",
            "RUNNER_TEMP": str(self.runner_temp),
            "REPO": "example-owner/example-repo",
            "GH_TOKEN": "example-token",
        }

    def git(self, *args: str) -> str:
        done = subprocess.run(
            ["git", *args],
            cwd=self.server,
            env=self.env,
            check=True,
            capture_output=True,
            text=True,
        )
        return done.stdout.strip()

    def write(self, name: str, text: str = "example\n") -> None:
        path = self.server / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self) -> str:
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def pull_request(self) -> tuple[str, str]:
        """A base, a PR branch and the merge commit GitHub would test."""
        self.git("init", "-q")
        self.write("tests/acceptance/check.txt", "one\ntwo\nthree\n")
        self.write("gone.txt")
        self.commit()
        self.git("checkout", "-qb", "pr")
        (self.server / "gone.txt").unlink()
        (self.server / "other").mkdir()
        self.git("mv", "tests/acceptance/check.txt", "other/check.txt")
        self.write("added.txt")
        self.write("odd name\n::error::x")
        head = self.commit()
        self.git("checkout", "-q", "main")
        self.write("base-only.txt")  # moved on after the PR branched: not part of it
        self.commit()
        self.git("merge", "-q", "--no-ff", "-m", "merge", "pr")
        return self.git("rev-parse", "HEAD"), head

    def run_steps(self, sha: str, head: str) -> subprocess.CompletedProcess[str]:
        shutil.rmtree(self.work)
        self.work.mkdir()
        for name in (FETCH_STEP, LIST_STEP):
            done = subprocess.run(
                ["bash", "-c", self.scripts[name]],
                cwd=self.work,
                env={**self.env, "SHA": sha, "HEAD_SHA": head},
                check=False,
                capture_output=True,
                text=True,
            )
            if done.returncode != 0:
                break
        return done

    def changed(self) -> set[str]:
        data = (self.runner_temp / "changed.z").read_bytes().decode("utf-8")
        return {name for name in data.split("\0") if name}

    def test_lists_exactly_what_the_pull_request_changes(self) -> None:
        sha, head = self.pull_request()
        done = self.run_steps(sha, head)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(
            self.changed(),
            {
                "added.txt",
                "gone.txt",
                "odd name\n::error::x",
                "other/check.txt",
                # A rename shows both ends, so moving a file out of a folder is seen.
                "tests/acceptance/check.txt",
            },
        )

    def test_nothing_from_the_pull_request_is_written_to_disk(self) -> None:
        self.run_steps(*self.pull_request())
        self.assertEqual([p.name for p in self.work.iterdir()], [".git"])

    def test_file_names_are_never_printed(self) -> None:
        done = self.run_steps(*self.pull_request())
        self.assertNotIn("::error::", done.stdout + done.stderr)
        self.assertIn("5 changed", done.stdout)
        self.assertIn("No rules", done.stdout)

    def test_the_token_is_not_saved_or_printed_in_the_clear(self) -> None:
        done = self.run_steps(*self.pull_request())
        config = (self.work / ".git" / "config").read_text(encoding="utf-8")
        self.assertNotIn("extraheader", config)
        self.assertNotIn("example-token", config + done.stdout + done.stderr)

    def test_a_head_that_is_not_the_reviewed_one_fails(self) -> None:
        sha, _ = self.pull_request()
        done = self.run_steps(sha, "0" * 40)
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse((self.runner_temp / "changed.z").exists())

    def test_a_commit_that_is_not_a_merge_fails(self) -> None:
        _, head = self.pull_request()
        done = self.run_steps(head, head)
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse((self.runner_temp / "changed.z").exists())


class CodeownersTemplateTest(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(CODEOWNERS.is_file(), "the CODEOWNERS template is missing")
        self.text = CODEOWNERS.read_text(encoding="utf-8")

    def test_every_protected_path_is_listed(self) -> None:
        listed = {rule[0] for rule in _rules(self.text)}
        for pattern in REQUIRED_PATTERNS:
            with self.subTest(pattern=pattern):
                self.assertIn(pattern, listed)

    def test_every_rule_is_owned_by_the_placeholder_only(self) -> None:
        self.assertEqual(_bad_owner_rules(self.text), [])

    def test_no_unsupported_syntax(self) -> None:
        bad = [rule[0] for rule in _rules(self.text) if UNSUPPORTED.search(rule[0])]
        self.assertEqual(bad, [])


class TemplatesHoldNoIdentifyingDataTest(unittest.TestCase):
    def test_no_identifying_values(self) -> None:
        files = sorted(p for p in TEMPLATES.rglob("*") if p.is_file())
        self.assertIn(CODEOWNERS, files, "nothing to scan looks like a clean scan")
        self.assertIn(POLICY, files, "the workflow must be scanned too")
        hits = [
            f"{path.relative_to(REPO).as_posix()}:{number}: {label}"
            for path in files
            for number, line in enumerate(
                path.read_text(encoding="utf-8").splitlines(), 1
            )
            for label in _identity_hits(line)
        ]
        self.assertEqual(hits, [])


GOOD_WORKFLOW = """\
name: policy
on:
  pull_request:
    types: [opened, synchronize, reopened, edited]
permissions:
  contents: read
jobs:
  policy:
    runs-on: ubuntu-24.04
    steps:
      - name: example
        run: |
          echo example
"""


class DetectorTest(unittest.TestCase):
    """A check that never fires proves nothing: feed it known-bad fixtures."""

    def test_frame_check_accepts_the_good_fixture(self) -> None:
        self.assertEqual(_violations(GOOD_WORKFLOW), [])

    def test_frame_check_fires(self) -> None:
        step = "      - name: example\n"
        job = "    runs-on: ubuntu-24.04\n"
        sha = "@" + "0" * 40
        cases = {
            "pull_request_target": ("  pull_request:\n", "  pull_request_target:\n"),
            "second trigger": ("permissions:", "  push:\npermissions:"),
            "path filter": ("    types:", "    paths: [src]\n    types:"),
            "fewer types": ("reopened, edited]", "reopened]"),
            "write token": ("contents: read", "contents: write"),
            "extra scope": ("contents: read", "contents: read\n  checks: write"),
            "write-all": ("permissions:\n  contents: read", "permissions: write-all"),
            "job permissions": (job, job + "    permissions: write-all\n"),
            "pinned action": (step, f"      - uses: a/b{sha}\n" + step),
            "quoted key": (step, '      - "uses": a/b@v1\n' + step),
            "flow mapping": (step, "      - {uses: a/b@v1}\n" + step),
            "skipped job": (job, job + "    if: false\n"),
            "ignored failure": (job, job + "    continue-on-error: true\n"),
            "self-hosted": ("ubuntu-24.04", "self-hosted"),
            "secret": (step, step + "        env:\n          SHA: ${{ secrets.X }}\n"),
            "injection": ("echo example", "echo ${{ github.sha }}"),
            "one-line run": ("run: |\n          echo example", "run: echo example"),
        }
        for name, (old, new) in cases.items():
            with self.subTest(case=name):
                self.assertIn(old, GOOD_WORKFLOW)
                self.assertNotEqual(_violations(GOOD_WORKFLOW.replace(old, new)), [])

    def test_docsync_rules_fire_on_a_template_folder(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / POLICY_REL
            path.parent.mkdir(parents=True)
            path.write_text(
                "on: pull_request_target\njobs:\n  a:\n    steps:\n"
                "      - uses: a/b@v1\n",
                encoding="utf-8",
            )
            self.assertEqual(len(_docsync_failures(Path(temp))), 3)

    def test_owner_check_fires(self) -> None:
        self.assertEqual(_bad_owner_rules("/a/ @someone-else"), ["/a/"])
        self.assertEqual(_bad_owner_rules("/a/ @example-owner\n/a/b"), ["/a/b"])
        self.assertEqual(_bad_owner_rules("/a/ @example-owner  # why"), [])

    def test_syntax_check_fires(self) -> None:
        for pattern in ("!/a/", "\\#a", "/[ab]/"):
            self.assertTrue(UNSUPPORTED.search(pattern), pattern)

    def test_identity_scan_fires(self) -> None:
        # Built from fragments so this file holds no real-looking literal (S12 hook).
        real_mail = "someone" + "@" + "real-company" + ".io"
        self.assertEqual(_identity_hits(real_mail), ["email address"])
        self.assertEqual(_identity_hits("sk-ant-" + "x" * 12), ["Anthropic token"])
        self.assertEqual(_identity_hits("owner@example.com 192.0.2.1"), [])


if __name__ == "__main__":
    unittest.main()
