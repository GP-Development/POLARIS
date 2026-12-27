"""S12: `scripts/scan_history.py` finds denylisted words anywhere in a repo's history.

The owner runs it on their own computer, because the denylist never leaves it. Two things
must hold. It must not miss a word silently (a false "clean" is worse than no scan), and it
must never print a matched word, a denylist entry or a line that holds one.

Every test builds a throwaway repo. Fictional fixtures only (S12). Standard-library
unittest; pytest collects it too.
"""

from __future__ import annotations

import ast
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "scan_history.py"
TERM = "zebrafish-host"
CLEAN, FOUND, BROKEN = 0, 1, 2


class ScanHistoryTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.work = self.tmp / "work"
        self.mirror = self.tmp / "mirror.git"
        self.denylist = self.tmp / "denylist.txt"
        self.denylist.write_text(f"# comment\n\n{TERM}\n", encoding="utf-8")
        self.work.mkdir()
        self.git("init", "-q", "-b", "main")
        self.commit("a.txt", b"nothing here\n")
        self.git("update-ref", "refs/pull/1/head", "HEAD")

    def git(self, *args: str, author: str = "Example Owner") -> str:
        env = {
            **os.environ,
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": author,
            "GIT_AUTHOR_EMAIL": "owner@example.com",
            "GIT_COMMITTER_NAME": "Example Owner",
            "GIT_COMMITTER_EMAIL": "owner@example.com",
        }
        return subprocess.run(
            ["git", *args],
            cwd=self.work,
            env=env,
            capture_output=True,
            text=True,
            check=True,
            timeout=60,
        ).stdout.strip()

    def commit(
        self, name: str, data: bytes, msg: str = "m", author: str = "Example Owner"
    ) -> None:
        path = self.work / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg, author=author)

    def scan(self, *extra: str) -> subprocess.CompletedProcess[str]:
        if not self.mirror.exists():
            self.git("clone", "-q", "--mirror", str(self.work), str(self.mirror))
        done = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--repo",
                str(self.mirror),
                "--denylist",
                str(self.denylist),
                *extra,
            ],
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )
        self.assertNotIn(TERM, (done.stdout + done.stderr).lower())
        return done

    def assert_found(self, kind: str, *extra: str) -> str:
        done = self.scan(*extra)
        self.assertEqual(done.returncode, FOUND, done.stdout + done.stderr)
        self.assertIn(kind, done.stdout)
        self.assertIn("denylist line 3", done.stdout)
        return done.stdout

    def assert_not_scanned(self, *extra: str) -> str:
        done = self.scan(*extra)
        self.assertEqual(done.returncode, BROKEN, done.stdout + done.stderr)
        self.assertIn("NOT scanned", done.stderr)  # not just "script missing"
        self.assertNotIn("no denylisted word", done.stdout)
        return done.stderr

    # What it must find.

    def test_clean_repo_passes_and_says_what_it_covered(self) -> None:
        done = self.scan()
        self.assertEqual(done.returncode, CLEAN, done.stdout + done.stderr)
        self.assertIn("self-test passed", done.stdout)
        self.assertIn("1 commit", done.stdout)

    def test_word_added_then_removed_is_found_with_its_path(self) -> None:
        self.commit("b.txt", f"ssh {TERM}\n".encode())
        self.commit("b.txt", b"ssh example-host\n")
        self.assertIn("b.txt", self.assert_found("file content"))

    def test_match_ignores_case(self) -> None:
        self.commit("b.txt", TERM.upper().encode())
        self.assert_found("file content")

    def test_word_in_a_binary_file_is_found(self) -> None:
        self.commit("c.bin", b"\0\1" + TERM.encode())
        self.assert_found("file content")

    def test_word_in_a_utf16_file_is_found(self) -> None:
        self.commit("c.txt", TERM.encode("utf-16"))
        self.assert_found("file content")

    def test_word_in_a_commit_message_is_found(self) -> None:
        self.commit("b.txt", b"x", msg=f"deploy to {TERM}")
        self.assert_found("commit or tag message")

    def test_word_in_an_author_name_is_found(self) -> None:
        self.commit("b.txt", b"x", author=TERM)
        self.assert_found("author or committer")

    def test_word_in_a_file_name_is_found_and_the_name_is_hidden(self) -> None:
        self.commit(f"{TERM}/b.txt", b"x")
        self.assert_found("file name")

    def test_path_that_holds_the_word_is_hidden_for_content_too(self) -> None:
        self.commit(f"{TERM}.txt", TERM.encode())
        self.assertIn("hidden", self.assert_found("file content"))

    def test_word_in_a_branch_name_is_found(self) -> None:
        self.git("branch", f"fix/{TERM}")
        self.assert_found("branch or tag name")

    def test_word_in_an_annotated_tag_is_found(self) -> None:
        self.git("tag", "-a", "v1", "-m", TERM)
        self.assert_found("commit or tag message")

    def test_word_only_on_a_closed_pull_request_is_found(self) -> None:
        self.git("checkout", "-q", "-b", "side")
        self.commit("b.txt", TERM.encode())
        self.git("update-ref", "refs/pull/2/head", "HEAD")
        self.git("checkout", "-q", "main")
        self.git("branch", "-q", "-D", "side")
        self.assert_found("file content")

    def test_word_that_only_a_merge_commit_adds_is_found(self) -> None:
        self.git("checkout", "-q", "-b", "side")
        self.commit("s.txt", b"s")
        self.git("checkout", "-q", "main")
        self.commit("m.txt", b"m")
        self.git("merge", "-q", "--no-ff", "--no-commit", "side")
        (self.work / "evil.txt").write_text(TERM, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "merge")
        self.assert_found("file content")

    def test_replace_refs_cannot_hide_an_object(self) -> None:
        self.commit("b.txt", TERM.encode())
        bad = self.git("rev-parse", "HEAD:b.txt")
        good = self.git("rev-parse", "HEAD:a.txt")
        self.git("replace", bad, good)
        self.assert_found("file content")

    # Pull request text saved from the GitHub API.

    def github_file(self, name: str, items: object) -> str:
        path = self.tmp / name
        path.write_text(json.dumps(items), encoding="utf-8")
        return str(path)

    def test_word_in_a_pull_request_title_or_body_is_found(self) -> None:
        for key in ("title", "body"):
            with self.subTest(key=key):
                item = {"number": 7, "title": "t", "body": None, key: f"on {TERM}"}
                page = self.github_file("issues.json", [item])
                self.assertIn("#7", self.assert_found("GitHub text", "--github", page))

    def test_other_github_fields_are_ignored(self) -> None:
        item = {"number": 7, "title": "t", "body": "b", "user": {"login": TERM}}
        page = self.github_file("issues.json", [item])
        self.assertEqual(self.scan("--github", page).returncode, CLEAN)

    def test_a_github_error_page_or_a_full_last_page_is_refused(self) -> None:
        full = [{"number": n, "title": "t", "body": "b"} for n in range(100)]
        for name, items in (("err.json", {"message": "rate limit"}), ("f.json", full)):
            with self.subTest(name=name):
                self.assert_not_scanned("--github", self.github_file(name, items))

    # When it cannot scan properly it must fail, not say "clean".

    def test_missing_or_empty_denylist_fails(self) -> None:
        self.denylist.write_text("# only a comment\n\n", encoding="utf-8")
        self.assert_not_scanned()
        self.denylist.unlink()
        self.assert_not_scanned()

    def test_denylist_saved_by_windows_editors_works(self) -> None:
        self.commit("b.txt", TERM.encode())
        text = f"# comment\r\n\r\n{TERM} \r\n"
        for encoding in ("utf-8-sig", "utf-16"):
            with self.subTest(encoding=encoding):
                self.denylist.write_bytes(text.encode(encoding))
                self.assert_found("file content")

    def test_clone_without_pull_requests_fails(self) -> None:
        self.git("update-ref", "-d", "refs/pull/1/head")
        self.assertIn("--mirror", self.assert_not_scanned())

    def test_shallow_clone_fails(self) -> None:
        self.commit("b.txt", b"x")
        self.git("update-ref", "refs/pull/1/head", "HEAD")
        url = self.work.as_uri()
        self.git("clone", "-q", "--mirror", "--depth", "1", url, str(self.mirror))
        self.assert_not_scanned()

    def test_a_folder_that_is_not_a_repo_fails(self) -> None:
        self.mirror.mkdir()
        self.assert_not_scanned()

    def test_a_search_that_finds_nothing_fails_the_self_test(self) -> None:
        spec = importlib.util.spec_from_file_location("scan_history", SCRIPT)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        with mock.patch.dict(sys.modules, {"scan_history": module}):
            spec.loader.exec_module(module)
            args = ["--repo", str(self.mirror), "--denylist", str(self.denylist)]
            with (
                mock.patch.object(module.Matcher, "hits", return_value=[]),
                contextlib.redirect_stderr(io.StringIO()) as err,
            ):
                self.assertEqual(module.main(args), BROKEN)
        self.assertIn("self-test failed", err.getvalue())

    def test_script_has_no_network_and_no_shell(self) -> None:
        allowed = {
            "__future__", "argparse", "collections", "dataclasses", "json", "os",
            "pathlib", "secrets", "subprocess", "sys", "tempfile",
        }  # fmt: skip
        tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                self.assertLessEqual(
                    {a.name.split(".")[0] for a in node.names}, allowed
                )
            elif isinstance(node, ast.ImportFrom):
                self.assertIn((node.module or "").split(".")[0], allowed)
            elif isinstance(node, ast.keyword):
                self.assertNotEqual(node.arg, "shell")


if __name__ == "__main__":
    unittest.main()
