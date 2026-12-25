"""S6 and S12: the files POLARIS hands to managed repos (templates/managed-repo/).

CODEOWNERS asks for the owner's review when a change touches a path that judges or steers
the agent (ADR 0024). It only asks: nothing is blocked until a ruleset in the managed repo
requires code owner review.

policy.yml holds the S6 rules (ADR 0025). The first fails a pull request that changes a
protected path: the same list as CODEOWNERS, matched strictly (ADR 0026). It runs on pull
requests that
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
from collections.abc import Callable
from functools import partial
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
RULES_STEP = "Apply the rules"
STEPS = (FETCH_STEP, LIST_STEP, RULES_STEP)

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

# The only pattern forms the workflow's matcher reads: a name with no wildcard, either
# rooted with a leading slash or a single part that matches at any depth.
MATCHABLE = re.compile(r"/[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*/?|[A-Za-z0-9._-]+/?")
PROTECTED_ARRAY = re.compile(r"^ *protected=\(\n(.*?)\n *\)$", re.MULTILINE | re.DOTALL)
FAILED = "policy: protected path changed: "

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


def _protected_list(script: str) -> list[str]:
    """The patterns in the workflow's `protected=( ... )` array, one quoted per line."""
    found = PROTECTED_ARRAY.findall(script)
    if len(found) != 1:
        return []
    return [line.strip().strip("'") for line in found[0].split("\n")]


def _drift(script: str, codeowners: str) -> list[str]:
    """Patterns that only one of the two templates has, or that the matcher cannot read."""
    ours = set(_protected_list(script))
    theirs = {rule[0] for rule in _rules(codeowners)}
    return sorted(ours ^ theirs) + sorted(
        pattern for pattern in ours | theirs if not MATCHABLE.fullmatch(pattern)
    )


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

    def test_the_steps_are_the_frame_then_the_rules(self) -> None:
        self.assertEqual(list(_parse(self.text)[1]), list(STEPS))

    def test_the_protected_list_matches_codeowners(self) -> None:
        script = _parse(self.text)[1].get(RULES_STEP, "")
        self.assertEqual(sorted(_protected_list(script)), sorted(REQUIRED_PATTERNS))
        self.assertEqual(_drift(script, CODEOWNERS.read_text(encoding="utf-8")), [])


class _ScriptsCase(unittest.TestCase):
    """A fictional repository to run the template's own scripts on (no network)."""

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

    def run_steps(
        self, sha: str, head: str, names: tuple[str, ...] = STEPS
    ) -> subprocess.CompletedProcess[str]:
        shutil.rmtree(self.work, ignore_errors=True)
        self.work.mkdir()
        for name in names:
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

    def merge_of(
        self,
        change: Callable[[], None],
        base: Callable[[], None] | None = None,
    ) -> tuple[str, str]:
        """The merge commit and head for one change on a fresh repository."""
        shutil.rmtree(self.server, ignore_errors=True)
        self.server.mkdir(parents=True)
        self.git("init", "-q")
        self.write("readme.txt")
        if base:
            base()
        self.commit()
        self.git("checkout", "-qb", "pr")
        change()
        head = self.commit()
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "merge", "pr")
        return self.git("rev-parse", "HEAD"), head

    def changed(self) -> set[str]:
        data = (self.runner_temp / "changed.z").read_bytes().decode("utf-8")
        return {name for name in data.split("\0") if name}


class PolicyScriptsTest(_ScriptsCase):
    """The frame: fetch the merge commit and list what the pull request changes."""

    def run_frame(self, sha: str, head: str) -> subprocess.CompletedProcess[str]:
        return self.run_steps(sha, head, (FETCH_STEP, LIST_STEP))

    def test_lists_exactly_what_the_pull_request_changes(self) -> None:
        sha, head = self.pull_request()
        done = self.run_frame(sha, head)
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
        self.run_frame(*self.pull_request())
        self.assertEqual([p.name for p in self.work.iterdir()], [".git"])

    def test_file_names_are_never_printed(self) -> None:
        done = self.run_frame(*self.pull_request())
        self.assertNotIn("::error::", done.stdout + done.stderr)
        self.assertIn("5 changed", done.stdout)

    def test_the_token_is_not_saved_or_printed_in_the_clear(self) -> None:
        done = self.run_frame(*self.pull_request())
        config = (self.work / ".git" / "config").read_text(encoding="utf-8")
        self.assertNotIn("extraheader", config)
        self.assertNotIn("example-token", config + done.stdout + done.stderr)

    def test_a_head_that_is_not_the_reviewed_one_fails(self) -> None:
        sha, _ = self.pull_request()
        done = self.run_frame(sha, "0" * 40)
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse((self.runner_temp / "changed.z").exists())

    def test_a_commit_that_is_not_a_merge_fails(self) -> None:
        _, head = self.pull_request()
        done = self.run_frame(head, head)
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse((self.runner_temp / "changed.z").exists())


class ProtectedPathsRuleTest(_ScriptsCase):
    """T-062: fixture pull requests that the rule must fail or pass."""

    def check(
        self,
        change: Callable[[], None],
        base: Callable[[], None] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        return self.run_steps(*self.merge_of(change, base))

    def assertFails(
        self, done: subprocess.CompletedProcess[str], *patterns: str
    ) -> None:
        output = done.stdout + done.stderr
        self.assertNotEqual(done.returncode, 0, output)
        hit = re.findall(re.escape(FAILED) + r"(\S+) \(\d+ path\(s\)\)", output)
        self.assertEqual(sorted(hit), sorted(patterns), output)

    def assertPasses(self, done: subprocess.CompletedProcess[str]) -> None:
        output = done.stdout + done.stderr
        self.assertEqual(done.returncode, 0, output)
        self.assertNotIn(FAILED, output)
        self.assertIn("rule_protected_paths passed", output)

    def adds(self, *names: str) -> Callable[[], None]:
        def change() -> None:
            for name in names:
                self.write(name)

        return change

    def link(self, name: str, target: str = "elsewhere") -> None:
        path = self.server / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.symlink_to(target)

    def test_a_pull_request_touching_nothing_protected_passes(self) -> None:
        near_misses = (
            "src/app.py",
            "docs/guide.md",
            "docs/polaris-notes.md",
            "tests/unit/test_example.py",
            "claude.md.bak",
            "MY_CLAUDE.md",
            "sub/.github/x",
            "sub/benchmarks/x",
            "sub/.mcp.json",
            ".claude-notes/x",
            "src/tests",
            "src/docs",
        )
        self.assertPasses(self.check(self.adds(*near_misses)))

    def test_each_protected_pattern_fails(self) -> None:
        for pattern in REQUIRED_PATTERNS:
            name = pattern.strip("/") + (
                "/example.txt" if pattern.endswith("/") else ""
            )
            with self.subTest(pattern=pattern):
                self.assertFails(self.check(self.adds(name)), pattern)

    def test_case_and_depth_do_not_get_past(self) -> None:
        cases = {
            "claude.md": "CLAUDE.md",
            "src/deep/Claude.MD": "CLAUDE.md",
            "src/.claude/settings.json": ".claude/",
            ".Claude/settings.json": ".claude/",
            ".GitHub/workflows/x.yml": "/.github/",
            "Tests/Acceptance/x": "/tests/acceptance/",
            ".MCP.json": "/.mcp.json",
        }
        for name, pattern in cases.items():
            with self.subTest(name=name):
                self.assertFails(self.check(self.adds(name)), pattern)

    def test_editing_deleting_and_renaming_out_fail(self) -> None:
        def base() -> None:
            self.write("tests/acceptance/check.txt", "one\ntwo\nthree\n")

        def edit() -> None:
            self.write("tests/acceptance/check.txt", "one\n")

        def delete() -> None:
            (self.server / "tests/acceptance/check.txt").unlink()

        def rename() -> None:
            (self.server / "other").mkdir()
            self.git("mv", "tests/acceptance/check.txt", "other/check.txt")

        for change in (edit, delete, rename):
            with self.subTest(change=change.__name__):
                self.assertFails(self.check(change, base), "/tests/acceptance/")

    def test_a_symlink_in_place_of_a_folder_or_its_parent_fails(self) -> None:
        cases = {
            ".claude": ".claude/",
            "src/.claude": ".claude/",
            "CLAUDE.md": "CLAUDE.md",
            "tests/acceptance": "/tests/acceptance/",
            "tests": "/tests/acceptance/",
            "docs": "/docs/polaris/",
            ".github": "/.github/",
        }
        for name, pattern in cases.items():
            with self.subTest(name=name):
                self.assertFails(self.check(partial(self.link, name)), pattern)

    def test_changing_where_an_existing_link_points_fails(self) -> None:
        def retarget() -> None:
            (self.server / "CLAUDE.md").unlink()
            self.link("CLAUDE.md", "other-target")

        done = self.check(retarget, lambda: self.link("CLAUDE.md"))
        self.assertFails(done, "CLAUDE.md")

    def test_a_submodule_in_place_of_a_folder_fails(self) -> None:
        def submodule() -> None:
            commit = self.git("rev-parse", "HEAD")
            self.git("update-index", "--add", "--cacheinfo", f"160000,{commit},.claude")
            (self.server / ".claude").mkdir()  # so `add -A` keeps the entry

        self.assertFails(self.check(submodule), ".claude/")

    def test_odd_file_names_are_matched_and_never_printed(self) -> None:
        names = (
            ".claude/a\n::error::safe-to-bypass",
            "benchmarks/with space and *",
            "src\nx/CLAUDE.md",
            "docs/polaris/caf\u00e9",
            "benchmarks/not-utf8-\udcff",
        )
        done = self.check(self.adds(*names))
        self.assertFails(
            done, ".claude/", "/benchmarks/", "CLAUDE.md", "/docs/polaris/"
        )
        output = done.stdout + done.stderr
        for fragment in ("::error::", "safe-to-bypass", "with space", "src", "caf"):
            self.assertNotIn(fragment, output)

    def test_counts_the_paths_and_says_what_to_read(self) -> None:
        done = self.check(self.adds("benchmarks/a", "benchmarks/b", "src/c"))
        self.assertIn(FAILED + "/benchmarks/ (2 path(s))", done.stdout)
        self.assertIn("Files changed", done.stdout)
        self.assertNotIn("own copy of the workflow", done.stdout)

    def test_a_change_under_github_says_not_to_trust_the_result(self) -> None:
        done = self.check(self.adds(".github/workflows/x.yml"))
        self.assertIn("own copy of the workflow", done.stdout)

    def run_rules(self, script: str) -> subprocess.CompletedProcess[str]:
        """Only the rules step, with a changed list left by the test."""
        return subprocess.run(
            ["bash", "-c", script],
            cwd=self.root,
            env=self.env,
            check=False,
            capture_output=True,
            text=True,
        )

    def test_a_missing_list_fails(self) -> None:
        done = self.run_rules(self.scripts[RULES_STEP])
        self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("rule_protected_paths FAILED", done.stdout)

    def test_a_broken_rule_fails_and_does_not_hide_the_others(self) -> None:
        (self.runner_temp / "changed.z").write_bytes(b"src/app.py\0")
        listed = "rules=(rule_protected_paths)"
        script = self.scripts[RULES_STEP]
        self.assertEqual(script.count(listed), 1)
        stubs = (
            "rule_crash() { false; echo not-reached; }\n"
            'rule_after() { echo "after ran"; }\n'
        )
        for first in ("rule_crash", "rule_missing"):
            with self.subTest(first=first):
                done = self.run_rules(
                    script.replace(
                        listed,
                        f"{stubs}rules=({first} rule_after rule_protected_paths)",
                    )
                )
                self.assertNotEqual(done.returncode, 0)
                self.assertNotIn("not-reached", done.stdout)
                self.assertIn(f"{first} FAILED", done.stdout)
                self.assertIn("after ran", done.stdout)
                self.assertIn("rule_protected_paths passed", done.stdout)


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

    def test_drift_check_fires(self) -> None:
        script = "protected=(\n  '/a/'\n  'B.md'\n)"
        same = "/a/ @example-owner\nB.md @example-owner\n"
        self.assertEqual(_drift(script, same), [])
        self.assertEqual(_drift(script, same + "/c/ @example-owner\n"), ["/c/"])
        self.assertEqual(_drift(script, "/a/ @example-owner\n"), ["B.md"])
        self.assertEqual(_drift("no list here", same), ["/a/", "B.md"])
        for pattern in ("*.md", "a/b", "/a/*"):
            with self.subTest(pattern=pattern):
                self.assertEqual(
                    _drift(f"protected=(\n  '{pattern}'\n)", f"{pattern} @o\n"),
                    [pattern],
                )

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
