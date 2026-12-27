"""Repo hygiene: the files our rules and controls register point at must exist.

Three things have to stay true, because a document that claims a control or a file that
is not there is worse than no document (it gives false comfort):

1. `.gitignore` keeps secrets-shaped files out of git (supports S12 and secrets handling).
2. `.claude/settings.json` exists, parses, and denies the reads and commands that
   `docs/security/controls.md` says it denies (defence in depth for S1 and S12; it is
   not the security boundary, see the note in controls.md).
3. Every repo path that `CLAUDE.md` or `docs/security/controls.md` cites in backticks
   exists. This is the check that would have caught the two gaps above.

The test reads text and JSON only. It never imports or runs what the docs point at.
Fictional fixtures only (S12). Standard-library unittest; pytest collects it too.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import tomllib

REPO = Path(__file__).resolve().parents[2]

# Backticked tokens that look like repo paths. Placeholders (<x>, NNNN, *) are skipped
# because they name a pattern, not a file.
CITED_ROOTS = (
    "docs/",
    "scripts/",
    "tests/",
    "deploy/",
    "templates/",
    ".claude/",
    ".github/",
)
CITED_FILES = ("CLAUDE.md", "config.example.toml")

# Paths the docs cite on purpose before they exist. Each needs a reason. An entry whose
# file now exists must be removed (test_planned_paths_are_still_planned), so this list
# cannot quietly become a place to hide missing files.
PLANNED: dict[str, str] = {}
CHECKED_DOCS = ("CLAUDE.md", "docs/security/controls.md")
BACKTICKED = re.compile(r"`([^`\n]+)`")

# Deny rules the controls register relies on. Matched as exact strings so a typo or an
# accidental weakening shows up as a failure instead of a silent gap.
REQUIRED_DENY = (
    "Read(~/.ssh/**)",
    "Read(//etc/polaris/secrets/**)",  # `//` = absolute path; a single `/` is project-relative
    "Read(./.env)",
    "Read(./.env.*)",
    "Edit(/docs/.docsync-state.json)",  # the review ledger changes only via docsync
    "Write(/docs/.docsync-state.json)",
    "Bash(git push --force:*)",
    "Bash(git push -f:*)",
    "Bash(git commit --no-verify:*)",
    "Bash(git commit -n:*)",
)


def _tracked_files() -> list[str]:
    out = subprocess.run(
        ["git", "-c", "core.fsmonitor=false", "ls-files", "-z"],
        cwd=REPO,
        capture_output=True,
        check=True,
        shell=False,
        timeout=30,
    ).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


class GitignoreTest(unittest.TestCase):
    def test_gitignore_blocks_env_files(self) -> None:
        path = REPO / ".gitignore"
        self.assertTrue(path.is_file(), ".gitignore is missing")
        lines = {ln.strip() for ln in path.read_text(encoding="utf-8").splitlines()}
        for required in (".env", ".env.*", "!.env.example"):
            self.assertIn(required, lines, f".gitignore must contain {required!r}")

    def test_no_tracked_env_file_except_the_example(self) -> None:
        bad = [
            p
            for p in _tracked_files()
            if re.fullmatch(r"(?:.*/)?\.env(\..*)?", p)
            and not p.endswith(".env.example")
        ]
        self.assertEqual(bad, [], "tracked env files must be named .env.example")


class HookExecutableTest(unittest.TestCase):
    """S12: git skips a hook that is not executable. It prints a hint and commits anyway.

    The index is checked, not the file on disk: the tracked mode is what a new clone gets.
    """

    def test_pre_commit_hook_is_tracked_as_executable(self) -> None:
        out = subprocess.run(
            [
                "git",
                "-c",
                "core.fsmonitor=false",
                "ls-files",
                "-s",
                "--",
                "scripts/hooks/pre-commit",
            ],
            cwd=REPO,
            capture_output=True,
            check=True,
            shell=False,
            timeout=30,
        ).stdout.decode("utf-8")
        self.assertTrue(out, "scripts/hooks/pre-commit is not tracked")
        self.assertEqual(
            out.split()[0],
            "100755",
            "git would skip the S12 hook; run: git update-index --chmod=+x scripts/hooks/pre-commit",
        )


class PrivatePlanTemplateTest(unittest.TestCase):
    """T-384 / S12: the template is tracked; a filled-in copy can never be committed."""

    TEMPLATE = REPO / "docs" / "templates" / "private-plan.example.md"

    def _ignored(self, rel: str) -> bool:
        result = subprocess.run(
            ["git", "check-ignore", "-q", rel],
            cwd=REPO,
            check=False,
        )
        return result.returncode == 0

    def test_gitignore_blocks_filled_in_copies(self) -> None:
        lines = {
            ln.strip()
            for ln in (REPO / ".gitignore").read_text(encoding="utf-8").splitlines()
        }
        for required in ("private-plan.*", "!private-plan.example.md"):
            self.assertIn(required, lines, f".gitignore must contain {required!r}")

    def test_filled_in_copy_is_ignored_wherever_it_lands(self) -> None:
        for rel in (
            "private-plan.md",
            "docs/private-plan.md",
            "docs/templates/private-plan.md",
        ):
            self.assertTrue(self._ignored(rel), f"{rel} must be ignored")

    def test_template_itself_is_not_ignored(self) -> None:
        self.assertFalse(self._ignored("docs/templates/private-plan.example.md"))

    def test_template_exists_and_says_copy_it_outside_the_repo(self) -> None:
        self.assertTrue(self.TEMPLATE.is_file(), "the template is missing")
        text = self.TEMPLATE.read_text(encoding="utf-8")
        self.assertIn("outside the repository", text)
        self.assertIn("config.example.toml", text)
        self.assertIn("example-host", text)

    def test_template_holds_no_identifying_values(self) -> None:
        text = self.TEMPLATE.read_text(encoding="utf-8")
        # Only the fictional fixtures may appear as addresses (S12).
        for email in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text):
            self.assertEqual(email, "owner@example.com", f"non-fixture email {email!r}")
        for ip in re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", text):
            self.assertTrue(
                ip.startswith("192.0.2."), f"non-documentation address {ip!r}"
            )


class ExampleConfigMergeModeTest(unittest.TestCase):
    """The example config shows a valid `merge_mode` for each managed repo (T-069, ADR 0031).

    This checks the example file only. No code reads the key yet: the loader that refuses
    a bad value on the host is M1 step 2.
    """

    ALLOWED = frozenset({"api", "github-auto-merge"})
    # Names are fictional by pattern, so a real repo cannot be pasted in (S12).
    FICTIONAL = re.compile(r"\Aexample-owner/example-[a-z0-9-]+\Z")

    def setUp(self) -> None:
        text = (REPO / "config.example.toml").read_text(encoding="utf-8")
        self.repos = tomllib.loads(text).get("repos", {})
        self.assertTrue(self.repos, "config.example.toml has no [repos.*] table")

    def test_every_repo_has_an_allowed_merge_mode(self) -> None:
        for name, settings in self.repos.items():
            with self.subTest(repo=name):
                self.assertIn(settings.get("merge_mode"), self.ALLOWED)

    def test_both_modes_are_shown(self) -> None:
        shown = {settings.get("merge_mode") for settings in self.repos.values()}
        self.assertEqual(shown, self.ALLOWED)

    def test_repo_names_are_fictional(self) -> None:
        for name in self.repos:
            with self.subTest(repo=name):
                self.assertRegex(name, self.FICTIONAL)


class ClaudeSettingsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.path = REPO / ".claude" / "settings.json"
        self.assertTrue(self.path.is_file(), ".claude/settings.json is missing")
        self.data = json.loads(self.path.read_text(encoding="utf-8"))

    def test_deny_rules_present(self) -> None:
        deny = self.data.get("permissions", {}).get("deny", [])
        self.assertIsInstance(deny, list)
        for rule in REQUIRED_DENY:
            self.assertIn(rule, deny, f"missing deny rule {rule}")

    def test_only_known_top_level_keys(self) -> None:
        # Any other key (env, allow-list, more hooks) is a new control and needs its own
        # row in docs/security/controls.md and its own test.
        self.assertEqual(set(self.data), {"permissions", "hooks"})
        self.assertEqual(set(self.data["permissions"]), {"deny"})
        self.assertEqual(
            set(self.data["hooks"]), {"SessionStart", "PostToolUse", "Stop"}
        )

    def test_docsync_hooks(self) -> None:
        post = self.data["hooks"]["PostToolUse"][0]
        self.assertEqual(post["matcher"], "Write|Edit|MultiEdit|NotebookEdit")
        cmd = post["hooks"][0]["command"]
        self.assertIn("docsync.py", cmd)
        self.assertIn(" sync ", cmd)
        self.assertIn("exit 2", cmd)  # exit 2 is how a PostToolUse hook shows stderr
        stop = self.data["hooks"]["Stop"][0]["hooks"][0]["command"]
        self.assertIn("docsync.py", stop)
        self.assertIn(" check ", stop)
        self.assertIn(
            "exit 2", stop
        )  # exit 2 stops Claude from finishing on a red tree

    def test_no_secrets_or_identifying_values(self) -> None:
        text = self.path.read_text(encoding="utf-8")
        self.assertNotRegex(text, r"sk-ant-[A-Za-z0-9_-]{8,}")
        self.assertNotRegex(text, r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


# The whole command, pinned: it runs by itself at the start of a session.
SESSION_START = (
    '[ "$CLAUDE_CODE_REMOTE" != true ] || '
    'git -C "$CLAUDE_PROJECT_DIR" config core.hooksPath scripts/hooks || '
    'echo "WARNING: pre-commit hook NOT enabled"'
)


def _git(repo: Path, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
    """git in `repo`, blind to this machine's own git settings and denylist."""
    full = {
        "PATH": os.environ["PATH"],
        "HOME": str(repo.parent),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "owner",
        "GIT_AUTHOR_EMAIL": "owner@example.com",
        "GIT_COMMITTER_NAME": "owner",
        "GIT_COMMITTER_EMAIL": "owner@example.com",
        **env,
    }
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        env=full,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )


def _session_start(repo: Path, remote: str | None) -> None:
    env = {"PATH": os.environ["PATH"], "CLAUDE_PROJECT_DIR": str(repo)}
    env["HOME"] = str(repo.parent)
    if remote is not None:
        env["CLAUDE_CODE_REMOTE"] = remote
    subprocess.run(["sh", "-c", SESSION_START], env=env, timeout=60, check=True)


class CloudCommitHookTest(unittest.TestCase):
    """S12: a fresh cloud clone must run the pre-commit hook (T-395)."""

    def _tracked(self) -> list[tuple[str, str]]:
        listing = subprocess.run(
            ["git", "-C", str(REPO), "ls-files", "-s", "-z"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        out = []
        for entry in filter(None, listing.split("\0")):
            meta, name = entry.split("\t", 1)
            out.append((meta.split()[0], name))
        return out

    def _clone(self) -> Path:
        """What a fresh clone holds: tracked files, with the modes git records."""
        tmp = tempfile.TemporaryDirectory(prefix="polaris-hook-")
        self.addCleanup(tmp.cleanup)
        repo = Path(tmp.name) / "repo"
        for mode, name in self._tracked():
            target = repo / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / name, target)
            target.chmod(0o755 if mode == "100755" else 0o644)
        for args in (("init", "-q"), ("add", "-A", "-f"), ("commit", "-qm", "start")):
            done = _git(repo, *args)
            self.assertEqual(done.returncode, 0, done.stderr)
        return repo

    def test_the_session_start_command_is_exactly_this_one(self) -> None:
        text = (REPO / ".claude" / "settings.json").read_text(encoding="utf-8")
        entries = json.loads(text)["hooks"].get("SessionStart", [])
        self.assertEqual(
            entries, [{"hooks": [{"type": "command", "command": SESSION_START}]}]
        )

    def test_it_changes_git_settings_in_cloud_sessions_only(self) -> None:
        for remote, want in (("true", "scripts/hooks"), ("false", ""), (None, "")):
            with self.subTest(remote=remote):
                repo = self._clone()
                _session_start(repo, remote)
                got = _git(repo, "config", "--local", "core.hooksPath")
                self.assertEqual(got.stdout.strip(), want)

    def test_a_cloud_clone_refuses_to_commit_an_email_address(self) -> None:
        repo = self._clone()
        _session_start(repo, "true")
        (repo / "note.txt").write_text("nothing here\n", encoding="utf-8")
        _git(repo, "add", "note.txt")
        clean = _git(repo, "commit", "-m", "clean")
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        # Built at run time, so this file holds no address for the hook to refuse.
        address = "someone" + "@" + "mail.test"
        (repo / "note.txt").write_text(f"{address}\n", encoding="utf-8")
        _git(repo, "add", "note.txt")
        refused = _git(repo, "commit", "-m", "planted")
        self.assertNotEqual(refused.returncode, 0, refused.stdout + refused.stderr)
        self.assertIn("S12", refused.stderr)


class CitedPathsExistTest(unittest.TestCase):
    def _cited(self, doc: str) -> list[tuple[int, str]]:
        found: list[tuple[int, str]] = []
        text = (REPO / doc).read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), start=1):
            for token in BACKTICKED.findall(line):
                token = token.split("::", 1)[0].rstrip(".,;:)")
                if any(ch in token for ch in "<>* ") or "NNNN" in token:
                    continue
                if token.startswith(CITED_ROOTS) or token in CITED_FILES:
                    found.append((lineno, token))
        return found

    def test_something_is_checked(self) -> None:
        # A check with nothing to check looks the same as a clean one.
        for doc in CHECKED_DOCS:
            self.assertTrue(self._cited(doc), f"no paths found in {doc}")

    def test_cited_paths_exist(self) -> None:
        missing: list[str] = []
        for doc in CHECKED_DOCS:
            for lineno, token in self._cited(doc):
                rel = Path(token)
                if rel.is_absolute() or ".." in rel.parts:
                    missing.append(f"{doc}:{lineno}: unsafe path {token}")
                    continue
                target = (REPO / rel).resolve()
                try:
                    target.relative_to(REPO)
                except ValueError:
                    missing.append(f"{doc}:{lineno}: escapes the repo: {token}")
                    continue
                if token in PLANNED:
                    continue
                if not target.exists():
                    missing.append(f"{doc}:{lineno}: {token} does not exist")
        self.assertEqual(missing, [], "\n" + "\n".join(missing))


class PlannedPathsTest(unittest.TestCase):
    def test_planned_paths_are_still_planned(self) -> None:
        built = [p for p in PLANNED if (REPO / p).exists()]
        self.assertEqual(built, [], f"now built; remove from PLANNED: {built}")

    def test_planned_paths_have_reasons(self) -> None:
        for path, reason in PLANNED.items():
            self.assertGreaterEqual(len(reason), 10, f"give {path} a real reason")


class DataFlowDocTest(unittest.TestCase):
    def test_data_flow_doc_exists_and_says_what_is_built(self) -> None:
        path = REPO / "docs" / "architecture" / "data-flow.md"
        self.assertTrue(path.is_file(), "docs/architecture/data-flow.md is missing")
        text = path.read_text(encoding="utf-8")
        body = text.split("\n---\n", 1)[-1]  # skip front matter
        self.assertRegex(body, r"(?m)^# ", "needs a top-level heading")
        self.assertIn("## Flows built so far", text)
        self.assertIn("## How to update this file", text)


if __name__ == "__main__":
    unittest.main()
