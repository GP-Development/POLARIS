"""Tests for scripts/docsync.py (the documentation engine, Keystone Lite).

Every test builds a throwaway git repo in a temp directory. Fictional fixtures only
(S12). Secret-shaped strings are assembled at run time so this file itself never holds
one (the engine scans this repo too). Standard-library unittest; pytest collects it too.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import ModuleType
from typing import ClassVar
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "docsync.py"


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("docsync", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["docsync"] = module
    spec.loader.exec_module(module)
    return module


docsync = _load()


def fm(
    doc_id: str,
    *,
    status: str = "authoritative",
    depends: str = "[]",
    governs: str | None = None,
    extra: str = "",
) -> str:
    lines = [
        "---",
        f"doc_id: {doc_id}",
        f"title: Title of {doc_id}",
        f"status: {status}",
        "owns: Things only this doc owns",
        "update_when: The things change",
        f"depends_on: {depends}",
    ]
    if governs is not None:
        lines.append(f"governs: {governs}")
    if status == "generated":
        lines.append("generated_by: scripts/docsync.py")
    lines.append("---")
    return "\n".join(lines) + "\n" + extra


SECURITY_BODY = "\n".join(f"## {s}\n\nText.\n" for s in docsync.SECURITY_SECTIONS)

BASE: dict[str, str] = {
    ".docsync.toml": 'tier = "lite"\n',
    ".gitignore": ".env\n.env.*\n!.env.example\n",
    "CLAUDE.md": fm("claude-rules", extra="\nRules.\n\n")
    + "<!-- docsync:begin registry -->\n<!-- docsync:end registry -->\n",
    "README.md": fm("readme", extra="\nHello.\n\n")
    + "<!-- docsync:begin doc-map -->\n<!-- docsync:end doc-map -->\n",
    "docs/security.md": fm("security", extra="\n" + SECURITY_BODY),
    "docs/a.md": fm("alpha", extra="\nAlpha body.\n"),
}


def adr_text(adr_id: str, status: str = "proposed", body: str = "Because.") -> str:
    sections = "\n".join(f"## {s}\n\n{body}\n" for s in docsync.ADR_SECTIONS)
    return (
        f"# {adr_id} — Decision {adr_id}\n\n- Status: {status}\n"
        f"- Date: 2026-01-01\n- Roadmap step: none\n\n{sections}"
    )


def git(root: Path, *args: str) -> None:
    subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True, shell=False
    )


class RepoCase(unittest.TestCase):
    files: ClassVar[dict[str, str]] = BASE

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "owner@example.com")
        git(self.root, "config", "user.name", "Example Owner")
        for rel, text in self.files.items():
            self.put(rel, text)

    def put(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def sync(self) -> object:
        return docsync.run(write=True, root=self.root, today="2030-01-01")

    def check(self, staged: bool = False) -> object:
        return docsync.run(write=False, staged=staged, root=self.root)

    def snapshot(self) -> dict[str, str]:
        out: dict[str, str] = {}
        for p in sorted(self.root.rglob("*")):
            if p.is_file() and ".git" not in p.relative_to(self.root).parts:
                out[str(p.relative_to(self.root))] = p.read_text(encoding="utf-8")
        return out

    def assertClean(self, rep: object) -> None:
        self.assertEqual(rep.failures, [], "\n".join(rep.failures))  # type: ignore[attr-defined]

    def assertFails(self, rep: object, needle: str) -> None:
        joined = "\n".join(rep.failures)  # type: ignore[attr-defined]
        self.assertIn(needle, joined)

    def cli(self, *args: str) -> tuple[int, str]:
        """Run the CLI in-process against the temp repo; return (code, stderr)."""
        err = io.StringIO()
        with (
            mock.patch.object(docsync, "find_root", return_value=self.root),
            mock.patch.object(docsync, "_today", return_value="2030-01-02"),
            redirect_stdout(io.StringIO()),
            redirect_stderr(err),
        ):
            code = docsync.main(list(args))
        return code, err.getvalue()


class FrontMatterTest(unittest.TestCase):
    def parse(self, text: str) -> tuple[dict[str, object], str]:
        return docsync.parse_front_matter(text, docsync.DOC_KEYS)  # type: ignore[no-any-return]

    def test_values_are_strings_lists_bools_null(self) -> None:
        meta, body = self.parse(
            '---\ndoc_id: 007\ntitle: "Quoted: yes"\ndepends_on: [a, "b"]\n'
            "governs: []\ngenerated_by: ~\n---\nbody\n"
        )
        self.assertEqual(meta["doc_id"], "007")  # never coerced to a number
        self.assertEqual(meta["title"], "Quoted: yes")
        self.assertEqual(meta["depends_on"], ["a", "b"])
        self.assertEqual(meta["governs"], [])
        self.assertIsNone(meta["generated_by"])
        self.assertEqual(body, "body\n")

    def test_errors(self) -> None:
        bad = {
            "no front matter": "hello\n",
            "unclosed": "---\ndoc_id: x\n",
            "unknown key": "---\ndepend_on: []\n---\n",  # the typo that opts out
            "duplicate": "---\ndoc_id: a\ndoc_id: b\n---\n",
            "no colon": "---\ndoc_id\n---\n",
            "empty item": "---\ndepends_on: [a, ]\n---\n",
        }
        for name, text in bad.items():
            with self.subTest(name), self.assertRaises(docsync.FrontMatterError):
                self.parse(text)


class StructureTest(RepoCase):
    def test_clean_repo_passes_after_sync(self) -> None:
        self.assertClean(self.sync())
        self.assertClean(self.check())

    def test_missing_front_matter_fails(self) -> None:
        self.put("docs/b.md", "no front matter here\n")
        self.assertFails(self.sync(), "docs/b.md: front matter")

    def test_bad_values_fail(self) -> None:
        self.put("docs/b.md", fm("Bad_ID", status="shiny"))
        rep = self.sync()
        self.assertFails(rep, "doc_id 'Bad_ID' must match")
        self.assertFails(rep, "status 'shiny'")

    def test_duplicate_doc_id_and_unknown_dependency(self) -> None:
        self.put("docs/b.md", fm("alpha", depends="[ghost]"))
        rep = self.sync()
        self.assertFails(rep, "duplicate doc_id 'alpha'")
        self.assertFails(rep, "unknown doc_id 'ghost'")

    def test_cannot_depend_on_generated_doc(self) -> None:
        self.put("docs/b.md", fm("beta", depends="[docs-index]"))
        self.assertFails(self.sync(), "depends_on generated doc 'docs-index'")

    def test_broken_link_and_escaping_link(self) -> None:
        self.put("docs/b.md", fm("beta", extra="[x](missing.md) [y](../../etc/p)\n"))
        rep = self.sync()
        self.assertFails(rep, "broken link 'missing.md'")
        self.assertFails(rep, "leaves the repository")

    def test_links_in_code_are_ignored(self) -> None:
        self.put(
            "docs/b.md",
            fm("beta", extra="`[x](nope.md)`\n```\n[y](nope2.md)\n```\n"),
        )
        self.assertClean(self.sync())

    def test_excluded_file_may_lack_front_matter_but_glob_must_match(self) -> None:
        self.put("docs/tpl.md", "template\n")
        self.put(".docsync.toml", 'tier = "lite"\nexclude = ["docs/tpl.md"]\n')
        self.assertClean(self.sync())
        self.put(".docsync.toml", 'tier = "lite"\nexclude = ["docs/nope.md"]\n')
        self.assertFails(self.sync(), "matches no file")

    def test_full_tier_is_refused(self) -> None:
        self.put(".docsync.toml", 'tier = "full"\n')
        self.assertFails(self.sync(), 'tier must be "lite"')

    def test_security_doc_needs_its_sections(self) -> None:
        self.put("docs/security.md", fm("security", extra="\n## Threat model\n"))
        rep = self.sync()
        self.assertFails(rep, "missing section '## Trust boundaries'")


class GeneratedContentTest(RepoCase):
    def test_idempotent(self) -> None:
        self.sync()
        first = self.snapshot()
        rep = self.sync()
        self.assertEqual(rep.changed, [])  # type: ignore[attr-defined]
        self.assertEqual(self.snapshot(), first)

    def test_generated_files_exist_and_registry_lists_docs(self) -> None:
        self.sync()
        self.assertIn("docs/a.md", (self.root / "CLAUDE.md").read_text())
        self.assertIn("docs/a.md", (self.root / "docs/README.md").read_text())
        self.assertIn("alpha", (self.root / "README.md").read_text())

    def test_check_detects_out_of_date_and_never_writes(self) -> None:
        self.sync()
        self.put(
            "docs/a.md",
            fm("alpha", extra="\nAlpha body.\n").replace(
                "Things only this doc owns", "Different ownership text"
            ),
        )
        before = self.snapshot()
        rep = self.check()
        self.assertFails(rep, "out of date")
        self.assertEqual(self.snapshot(), before)  # check wrote nothing
        self.assertClean(self.sync())

    def test_marker_problems(self) -> None:
        self.put("docs/b.md", fm("beta", extra="<!-- docsync:begin zzz -->\n"))
        self.assertFails(self.sync(), "marker 'zzz' has no generator")
        self.put("docs/b.md", fm("beta"))
        self.put("README.md", fm("readme", extra="\nNo markers.\n"))
        self.assertFails(self.sync(), "missing '<!-- docsync:begin doc-map -->'")

    def test_markers_inside_code_fences_are_examples_not_markers(self) -> None:
        fenced = "```\n<!-- docsync:begin zzz -->\n<!-- docsync:end zzz -->\n```\n"
        self.put("docs/b.md", fm("beta", extra=fenced))
        self.assertClean(self.sync())

    def test_no_clock_dependence(self) -> None:
        self.sync()
        with mock.patch.object(
            docsync, "_today", side_effect=AssertionError("clock read")
        ):
            self.assertClean(self.check())
            self.assertClean(docsync.run(write=True, root=self.root))
        with mock.patch.object(docsync, "_today", return_value="2031-06-01"):
            self.assertClean(self.check())

    def test_whole_file_edit_is_reverted_by_sync(self) -> None:
        self.sync()
        index = self.root / "docs/README.md"
        index.write_text(index.read_text() + "\nsneaky hand edit\n")
        self.assertFails(self.check(), "docs/README.md")
        self.sync()
        self.assertNotIn("sneaky", index.read_text())


class StalenessTest(RepoCase):
    files: ClassVar[dict[str, str]] = {
        **BASE,
        "docs/b.md": fm("beta", depends="[alpha]", extra="\nBeta body.\n"),
        "src/code.py": "x = 1\n",
        "docs/g.md": fm("gamma", governs="[src/**]", extra="\nGamma body.\n"),
    }

    def test_sync_never_clears_stale_review_does(self) -> None:
        self.assertClean(self.sync())
        self.put("docs/a.md", fm("alpha", extra="\nAlpha CHANGED.\n"))
        rep = self.sync()
        self.assertFails(rep, "STALE: docs/b.md")
        self.assertEqual(rep.stale, {"beta": ["doc:alpha"]})  # type: ignore[attr-defined]
        self.assertFails(self.sync(), "STALE: docs/b.md")  # sync again: still stale
        code, err = self.cli("review", "beta", "--by", "tester", "--note", "x" * 40)
        self.assertEqual(code, 2)  # note does not name the stale edge
        self.assertIn("must name 'alpha'", err)
        code, _ = self.cli(
            "review",
            "beta",
            "--by",
            "tester",
            "--note",
            "Re-read beta against alpha after the body change; still accurate.",
        )
        self.assertEqual(code, 0)
        self.assertClean(self.check())
        ledger = json.loads((self.root / docsync.LEDGER_PATH).read_text())
        entry = ledger["docs"]["beta"]["last_review"]
        self.assertEqual((entry["by"], entry["date"]), ("tester", "2030-01-02"))

    def test_review_rules(self) -> None:
        self.sync()
        cases = [
            (["review", "beta", "--note", "n" * 40], "--by is required"),
            (["review", "beta", "--by", "me", "--note", "short"], "30 characters"),
            (
                ["review", "--all", "--by", "me", "--note", "n" * 40],
                "needs --yes",
            ),
            (
                ["review", "ghost", "--by", "me", "--note", "n" * 40],
                "unknown or untracked",
            ),
        ]
        for argv, needle in cases:
            with self.subTest(argv):
                code, err = self.cli(*argv)
                self.assertEqual(code, 2)
                self.assertIn(needle, err)

    def test_front_matter_edit_does_not_flag_dependents(self) -> None:
        self.sync()
        text = (
            (self.root / "docs/a.md")
            .read_text()
            .replace("status: authoritative", "status: authoritative\n# comment")
        )
        self.put("docs/a.md", text)
        self.assertClean(self.sync())

    def test_governs_edge(self) -> None:
        self.sync()
        self.put("src/code.py", "x = 2\n")
        rep = self.sync()
        self.assertFails(rep, "older 'path:src/**'")
        code, _ = self.cli(
            "review",
            "gamma",
            "--by",
            "tester",
            "--note",
            "Re-read gamma against src/** after the edit; nothing described changed.",
        )
        self.assertEqual(code, 0)
        self.assertClean(self.check())

    def test_governs_glob_matching_nothing_or_unsafe_fails(self) -> None:
        self.put("docs/g.md", fm("gamma", governs="[nothing/**]"))
        self.assertFails(self.sync(), "matches no file")
        self.put("docs/g.md", fm("gamma", governs="[../etc/*]"))
        self.assertFails(self.sync(), "unsafe governs glob")
        self.put("docs/g.md", fm("gamma", governs="[/etc/*]"))
        self.assertFails(self.sync(), "unsafe governs glob")

    def test_new_doc_without_ledger_row_fails_check(self) -> None:
        self.sync()
        self.put("docs/c.md", fm("charlie"))
        self.assertFails(self.check(), "no ledger row")

    def test_glob_star_does_not_cross_slash(self) -> None:
        regex = docsync.glob_to_regex("src/*.py")
        self.assertTrue(regex.fullmatch("src/a.py"))
        self.assertFalse(regex.fullmatch("src/sub/a.py"))
        self.assertTrue(docsync.glob_to_regex("src/**").fullmatch("src/sub/a.py"))

    def test_symlink_is_hashed_as_link_text_not_followed(self) -> None:
        outside = self.root.parent / "outside-target.txt"
        outside.write_text("one")
        self.addCleanup(lambda: outside.unlink(missing_ok=True))
        os.symlink(outside, self.root / "src" / "link")
        files = docsync.candidate_files(self.root, staged=False)
        first = docsync.glob_fingerprint(self.root, files, "src/link", {})
        outside.write_text("two")  # target changes; link text does not
        second = docsync.glob_fingerprint(self.root, files, "src/link", {})
        self.assertEqual(first, second)


class PathSafetyTest(RepoCase):
    def test_path_error(self) -> None:
        for bad in ("/etc/passwd", "a/../b", "..", "a\0b", "", "a\\b"):
            with self.subTest(bad):
                self.assertIsNotNone(docsync.path_error(bad))
        self.assertIsNone(docsync.path_error("docs/a.md"))

    def test_safe_join_rejects_escape_via_symlink(self) -> None:
        outside = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, outside, ignore_errors=True)
        os.symlink(outside, self.root / "escape")
        with self.assertRaises(docsync.DocsyncError):
            docsync.safe_join(self.root, "escape/file.md")
        with self.assertRaises(docsync.DocsyncError):
            docsync.safe_join(self.root, "../x")

    def test_markdown_symlink_out_of_repo_is_not_read(self) -> None:
        outside = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, outside, ignore_errors=True)
        (outside / "x.md").write_text(fm("stolen"))
        os.symlink(outside / "x.md", self.root / "docs" / "x.md")
        rep = self.sync()
        self.assertFails(rep, "docs/x.md: cannot read as UTF-8 inside the repo")
        self.assertNotIn("stolen", rep.docs)  # type: ignore[attr-defined]

    def test_bad_slugs_refused_by_new_adr(self) -> None:
        for slug in ("../evil", "Bad Slug", "UPPER", "a" * 61, "lead-", "a/b"):
            with self.subTest(slug):
                code, _ = self.cli("new-adr", slug, "--title", "t")
                self.assertEqual(code, 2)
        self.assertFalse(list((self.root / "docs").glob("adr/*")))

    def test_new_adr_scaffolds_next_id_and_passes_check(self) -> None:
        self.put("docs/adr/0006-first.md", adr_text("0006", "accepted"))
        self.sync()
        code, _ = self.cli("new-adr", "second-choice", "--title", "Second choice")
        self.assertEqual(code, 0)
        created = self.root / "docs/adr/0007-second-choice.md"
        self.assertTrue(created.is_file())
        self.assertIn("- Status: proposed", created.read_text())
        self.assertClean(self.check())

    def test_writes_are_atomic_and_leave_no_temp_files(self) -> None:
        self.sync()
        leftovers = [p for p in self.root.rglob(".docsync-*.tmp")]
        self.assertEqual(leftovers, [])


def secret(kind: str) -> str:
    """Assemble a fake credential at run time; never present in this file's text."""
    parts = {
        "private-key": "-----BEGIN RSA " + "PRIVATE KEY-----",
        "aws-access-key": "AKIA" + "ABCDEFGHIJKLMNOP",
        "github-token": "ghp" + "_" + "a" * 36,
        "anthropic-key": "sk-ant" + "-" + "x" * 30,
        "openai-key": "sk" + "-" + "y" * 30,
        "slack-token": "xoxb" + "-" + "1234567890" + "-abcdef",
        "stripe-live": "sk" + "_live_" + "z" * 20,
        "jwt": "eyJ"
        + "hbGciOiJIUzI1"
        + "."
        + "eyJ"
        + "zdWIiOiIxMjM0"
        + "."
        + "abcdefghij",
        "assigned-secret": "pass" + "word = " + "Abcdef0123456789xyz",
    }
    return parts[kind]


class SecretScanTest(RepoCase):
    def test_each_builtin_pattern_is_detected_without_leaking(self) -> None:
        for name in docsync.__dict__["SECRET_PATTERNS"]:
            kind = name[0]
            with self.subTest(kind):
                value = secret(kind)
                self.put("src/leak.txt", f"line one\nthe value is {value}\n")
                rep = self.sync()
                joined = "\n".join(rep.failures)  # type: ignore[attr-defined]
                self.assertIn("src/leak.txt:2", joined)
                self.assertIn("possible secret", joined)
                self.assertNotIn(value, joined)  # never printed in full
                self.assertNotIn(value[4:], joined)
                (self.root / "src/leak.txt").unlink()

    def test_binary_files_are_skipped_and_listed(self) -> None:
        self.put("src/blob.bin", "\0" + secret("aws-access-key"))
        rep = self.sync()
        self.assertClean(rep)
        self.assertTrue(any("blob.bin" in s for s in rep.skipped))  # type: ignore[attr-defined]

    def test_zero_files_scanned_fails(self) -> None:
        cfg = docsync.Config(exclude=[], roadmap="x.md", extra_patterns=[])
        rep = docsync.Report()
        docsync.scan_secrets(self.root, [], cfg, False, rep)
        self.assertIn("zero files", "\n".join(rep.failures))

    def test_allowlist_is_value_and_path_scoped_and_stale_entries_fail(self) -> None:
        import hashlib

        value = secret("aws-access-key")
        digest = hashlib.sha256(value.encode()).hexdigest()
        self.put("src/one.txt", f"k = {value}\n")
        self.put("src/two.txt", f"k = {value}\n")
        self.put(
            docsync.ALLOWLIST_PATH,
            f"{digest}  src/one.txt  test fixture, not a real credential\n",
        )
        rep = self.sync()
        joined = "\n".join(rep.failures)  # type: ignore[attr-defined]
        self.assertNotIn("src/one.txt", joined)  # allowed
        self.assertIn("src/two.txt", joined)  # same value, other path: still caught
        self.put(
            docsync.ALLOWLIST_PATH,
            f"{digest}  src/one.txt  test fixture, not a real credential\n"
            f"{'0' * 64}  src/nothing.txt  matches nothing at all here\n",
        )
        (self.root / "src/two.txt").unlink()
        self.assertFails(self.sync(), "stale entry for src/nothing.txt")

    def test_malformed_allowlist_line_fails(self) -> None:
        self.put(docsync.ALLOWLIST_PATH, "not-a-hash  src/x  short\n")
        self.assertFails(self.sync(), "expected '<sha256>  <path>  <reason")

    def test_staged_scan_reads_the_index_not_the_working_tree(self) -> None:
        self.sync()
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "base")
        self.put("src/new.txt", "innocent\n")
        git(self.root, "add", "src/new.txt")
        self.put("src/new.txt", f"oops {secret('github-token')}\n")  # unstaged leak
        rep = self.check(staged=True)
        self.assertNotIn("src/new.txt:", "\n".join(rep.failures))  # type: ignore[attr-defined]
        git(self.root, "add", "src/new.txt")  # now the leak is staged
        self.assertFails(self.check(staged=True), "src/new.txt:1")

    def test_staged_check_fails_on_unstaged_doc_changes(self) -> None:
        self.sync()
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "base")
        self.put("docs/a.md", fm("alpha", extra="\nEdited but not staged.\n"))
        self.assertFails(self.check(staged=True), "docs/a.md: has unstaged changes")

    def test_allowlist_hash_helper_prints_hash_for_local_use(self) -> None:
        self.put("src/x.txt", f"k = {secret('aws-access-key')}\n")
        out = io.StringIO()
        with (
            mock.patch.object(docsync, "find_root", return_value=self.root),
            redirect_stdout(out),
            redirect_stderr(io.StringIO()),
        ):
            code = docsync.main(["allowlist-hash", "src/x.txt:1"])
        self.assertEqual(code, 0)
        self.assertRegex(out.getvalue(), r"^[0-9a-f]{64}  src/x.txt  ")
        self.assertNotIn(secret("aws-access-key"), out.getvalue())

    def test_tracked_env_file_fails_and_gitignore_lines_required(self) -> None:
        self.put("config/.env.production", "A=1\n")
        git(self.root, "add", "-f", "config/.env.production")  # forced past .gitignore
        self.assertFails(self.sync(), "env files must not be tracked")
        git(self.root, "rm", "-q", "-f", "config/.env.production")
        self.put("config/.env.example", "A=\n")
        self.assertClean(self.sync())
        self.put(".gitignore", "node_modules\n")
        self.assertFails(self.sync(), ".gitignore must contain the line '.env'")


class AdrTest(RepoCase):
    files: ClassVar[dict[str, str]] = {
        **BASE,
        "docs/adr/0001-first.md": adr_text("0001", "accepted"),
    }

    def test_accepted_adr_body_is_immutable_but_status_may_change(self) -> None:
        self.assertClean(self.sync())
        path = self.root / "docs/adr/0001-first.md"
        path.write_text(path.read_text().replace("Because.", "Edited!", 1))
        self.assertFails(self.sync(), "accepted ADR body changed")
        path.write_text(adr_text("0001", "accepted"))
        self.put(
            "docs/adr/0002-newer.md",
            adr_text("0002", "accepted").replace(
                "- Roadmap step: none", "- Roadmap step: none\n- Supersedes: 0001"
            ),
        )
        path.write_text(
            adr_text("0001", "superseded by 0002")
        )  # only the Status line changed
        self.assertClean(self.sync())

    def test_deleting_an_adr_fails(self) -> None:
        self.sync()
        (self.root / "docs/adr/0001-first.md").unlink()
        self.assertFails(self.sync(), "ADR 0001 was deleted")

    def test_supersession_must_be_symmetric(self) -> None:
        self.sync()
        self.put(
            "docs/adr/0002-newer.md",
            adr_text("0002", "accepted").replace(
                "- Roadmap step: none", "- Roadmap step: none\n- Supersedes: 0001"
            ),
        )
        self.assertFails(self.sync(), "must say 'superseded by 0002'")

    def test_structure_errors(self) -> None:
        self.put("docs/adr/0002-bad.md", "# 0002 — Bad\n\n- Date: 2026-01-01\n")
        self.assertFails(self.sync(), "needs '- Status:")
        self.put(
            "docs/adr/0002-bad.md", adr_text("0002").replace("## Consequences", "## X")
        )
        self.assertFails(self.sync(), "missing section '## Consequences'")
        self.put("docs/adr/0002-bad.md", adr_text("0009"))
        self.assertFails(self.sync(), "first heading must be '# 0002")

    def test_accepted_adr_cannot_revert_to_proposed(self) -> None:
        self.sync()
        (self.root / "docs/adr/0001-first.md").write_text(adr_text("0001", "proposed"))
        self.assertFails(self.sync(), "cannot go back to 'proposed'")

    def test_index_lists_adrs(self) -> None:
        self.sync()
        self.assertIn("0001-first.md", (self.root / "docs/adr/README.md").read_text())


ROADMAP_FIXTURE = fm(
    "roadmap",
    extra="\n## M0 — Hardening\n\n### Host and users\n\n### Exit test\n\n## Stage P\n",
)


def todo_text(
    todo_id: str = "T-001",
    *,
    status: str = "not_started",
    priority: str = "P2",
    produces: str = "[]",
    blocked_by: str = "[]",
    updated: str = "2026-12-01",
    roadmap: str = '"M0 — Hardening / Host and users"',
    body: str | None = None,
    extra_key: str = "",
) -> str:
    sections = (
        body
        if body is not None
        else (
            "## Goal\n\nSomething becomes possible.\n\n"
            "## Definition of done\n\n- [ ] A checkable condition.\n"
        )
    )
    return (
        "---\n"
        f"id: {todo_id}\n"
        f"title: Title of {todo_id}\n"
        f"status: {status}\n"
        f"priority: {priority}\n"
        f"produces: {produces}\n"
        f"blocked_by: {blocked_by}\n"
        f"updated: {updated}\n"
        f"roadmap: {roadmap}\n"
        f"{extra_key}"
        "---\n\n"
        f"# {todo_id}\n\n{sections}"
    )


class TodoTest(RepoCase):
    files: ClassVar[dict[str, str]] = {
        **BASE,
        "docs/plan/roadmap.md": ROADMAP_FIXTURE,
    }

    def test_empty_protocol_is_clean_and_rollup_exists(self) -> None:
        self.assertClean(self.sync())
        rollup = (self.root / "docs/todo/README.md").read_text()
        self.assertIn("No TODOs yet", rollup)
        self.assertIn("docs/todo/README.md", (self.root / "docs/README.md").read_text())

    def test_new_todo_scaffold_and_permanent_ids(self) -> None:
        self.sync()
        code, _ = self.cli(
            "new-todo", "first-thing", "--title", "First thing", "--priority", "P1"
        )
        self.assertEqual(code, 0)
        first = self.root / "docs/todo/T-001-first-thing.md"
        text = first.read_text()
        self.assertIn("status: not_started", text)
        self.assertIn("priority: P1", text)
        self.assertIn("## Definition of done", text)
        self.assertIn("roadmap: none", text)
        self.assertClean(self.check())
        self.put("docs/todo/T-007-seventh.md", todo_text("T-007"))
        self.sync()
        code, _ = self.cli(
            "new-todo", "next-one", "--title", "Next", "--priority", "P3"
        )
        self.assertEqual(code, 0)
        self.assertTrue((self.root / "docs/todo/T-008-next-one.md").is_file())

    def test_new_todo_rejects_bad_input(self) -> None:
        bad = [
            ("../evil", "t", "P1"),
            ("Bad Slug", "t", "P1"),
            ("ok-slug", "", "P1"),
            ("ok-slug", 'has "quote"', "P1"),
            ("ok-slug", "multi\nline", "P1"),
            ("ok-slug", "t", "P9"),
        ]
        for slug, title, priority in bad:
            with self.subTest(slug=slug, title=title, priority=priority):
                code, _ = self.cli(
                    "new-todo", slug, "--title", title, "--priority", priority
                )
                self.assertEqual(code, 2)
        self.assertEqual(list((self.root / "docs/todo").glob("T-*")), [])

    def test_ids_are_never_reused_and_deletion_fails(self) -> None:
        self.put("docs/todo/T-001-a.md", todo_text("T-001"))
        self.assertClean(self.sync())
        (self.root / "docs/todo/T-001-a.md").unlink()
        self.assertFails(self.sync(), "T-001 was deleted")
        # The tree is red (T-001 is gone), so the command exits 1, but the id is T-002.
        self.cli("new-todo", "later", "--title", "Later", "--priority", "P2")
        self.assertTrue((self.root / "docs/todo/T-002-later.md").is_file())  # not T-001

    def test_shape_errors(self) -> None:
        cases = {
            "docs/todo/T-001-a.md": (todo_text("T-002"), "must start with its id"),
            "docs/todo/not-a-todo.md": (
                todo_text("T-001"),
                "must be named T-NNN-slug.md",
            ),
            "docs/todo/T-001-b.md": (todo_text("T-001", status="wip"), "status 'wip'"),
            "docs/todo/T-001-c.md": (
                todo_text("T-001", priority="P7"),
                "priority 'P7'",
            ),
            "docs/todo/T-001-d.md": (
                todo_text("T-001", updated="yesterday"),
                "updated",
            ),
            "docs/todo/T-001-e.md": (
                todo_text("T-001", extra_key="colour: red\n"),
                "unknown key",
            ),
            "docs/todo/T-001-f.md": (
                todo_text("T-001", body="## Goal\n\nx\n"),
                "missing section '## Definition of done'",
            ),
            "docs/todo/T-001-g.md": (
                todo_text("T-001", produces="[../etc/passwd]"),
                "unsafe produces path",
            ),
            "docs/todo/T-001-h.md": (
                todo_text("T-001", produces="[/etc/passwd]"),
                "unsafe produces path",
            ),
        }
        for path, (text, needle) in cases.items():
            with self.subTest(path):
                self.put(path, text)
                self.assertFails(self.sync(), needle)
                (self.root / path).unlink()

    def test_duplicate_ids_fail(self) -> None:
        self.put("docs/todo/T-001-a.md", todo_text("T-001"))
        self.put("docs/todo/T-001-b.md", todo_text("T-001"))
        self.assertFails(self.sync(), "duplicate TODO id T-001")

    def test_done_requires_produces_to_exist_and_not_be_draft(self) -> None:
        self.put(
            "docs/todo/T-001-a.md",
            todo_text("T-001", status="done", produces="[docs/new.md]"),
        )
        self.assertFails(self.sync(), "done, but docs/new.md does not exist")
        self.put("docs/new.md", fm("newdoc", status="draft"))
        self.assertFails(self.sync(), "done, but docs/new.md is 'draft'")

    def test_dropped_needs_why_dropped(self) -> None:
        self.put("docs/todo/T-001-a.md", todo_text("T-001", status="dropped"))
        self.assertFails(self.sync(), "missing section '## Why dropped'")
        body = (
            "## Goal\n\nx\n\n## Definition of done\n\n- [ ] y\n\n"
            "## Why dropped\n\nNo longer needed.\n"
        )
        self.put(
            "docs/todo/T-001-a.md", todo_text("T-001", status="dropped", body=body)
        )
        self.assertClean(self.sync())

    def test_blocked_requires_resolvable_blockers(self) -> None:
        self.put("docs/todo/T-001-a.md", todo_text("T-001", status="blocked"))
        self.assertFails(self.sync(), "blocked but blocked_by is empty")
        self.put(
            "docs/todo/T-001-a.md",
            todo_text("T-001", status="blocked", blocked_by="[T-009]"),
        )
        self.assertFails(self.sync(), "blocked_by unknown TODO 'T-009'")
        self.put("docs/todo/T-002-b.md", todo_text("T-002"))
        self.put(
            "docs/todo/T-001-a.md",
            todo_text("T-001", status="blocked", blocked_by="[T-002]"),
        )
        self.assertClean(self.sync())

    def test_draft_and_stub_docs_must_be_produced_by_a_live_todo(self) -> None:
        self.put("docs/d.md", fm("drafty", status="draft"))
        self.assertFails(self.sync(), "no non-dropped TODO lists it in produces")
        self.put("docs/todo/T-001-a.md", todo_text("T-001", produces="[docs/d.md]"))
        self.assertClean(self.sync())
        body = (
            "## Goal\n\nx\n\n## Definition of done\n\n- [ ] y\n\n"
            "## Why dropped\n\nNo.\n"
        )
        self.put(
            "docs/todo/T-001-a.md",
            todo_text("T-001", status="dropped", produces="[docs/d.md]", body=body),
        )
        self.assertFails(self.sync(), "no non-dropped TODO lists it in produces")

    def test_roadmap_link_must_resolve(self) -> None:
        self.put(
            "docs/todo/T-001-a.md",
            todo_text("T-001", roadmap='"M0 — Hardening / No such part"'),
        )
        self.assertFails(
            self.sync(), "roadmap heading 'M0 — Hardening / No such part' not found"
        )
        for good in (
            '"M0 — Hardening"',
            '"Stage P"',
            '"M0 — Hardening / Exit test"',
            "none",
        ):
            with self.subTest(good):
                self.put("docs/todo/T-001-a.md", todo_text("T-001", roadmap=good))
                self.assertClean(self.sync())
        self.put(
            "docs/todo/T-001-a.md",
            todo_text("T-001", roadmap='"M0 — Hardening / Host and users"'),
        )
        self.sync()
        (self.root / "docs/plan/roadmap.md").write_text(
            ROADMAP_FIXTURE.replace("### Host and users", "### Renamed")
        )
        self.assertFails(
            self.sync(), "heading 'M0 — Hardening / Host and users' not found"
        )

    def test_missing_roadmap_file_fails_unless_todo_says_none(self) -> None:
        (self.root / "docs/plan/roadmap.md").unlink()
        self.put("docs/todo/T-001-a.md", todo_text("T-001", roadmap="none"))
        self.assertClean(self.sync())
        self.put("docs/todo/T-001-a.md", todo_text("T-001"))
        self.assertFails(self.sync(), "roadmap file docs/plan/roadmap.md is missing")

    def test_done_needs_a_review_of_every_produced_doc(self) -> None:
        self.put("docs/new.md", fm("newdoc", extra="\nNew doc body.\n"))
        self.put("src/tool.py", "x = 1\n")
        self.put(
            "docs/todo/T-001-a.md",
            todo_text("T-001", status="done", produces="[docs/new.md, src/tool.py]"),
        )
        self.assertFails(self.sync(), "has not been reviewed since it last changed")
        code, _ = self.cli(
            "review",
            "newdoc",
            "--by",
            "tester",
            "--note",
            "Re-read newdoc in full for the done gate; it matches the goal.",
        )
        self.assertEqual(code, 0)
        self.assertClean(self.check())  # the code file only has to exist
        self.put("docs/new.md", fm("newdoc", extra="\nEdited after review.\n"))
        self.assertFails(self.sync(), "has not been reviewed since it last changed")

    def test_rollup_sorts_by_priority_then_id_and_is_idempotent(self) -> None:
        self.put("docs/todo/T-001-low.md", todo_text("T-001", priority="P3"))
        self.put(
            "docs/todo/T-002-urgent.md",
            todo_text("T-002", priority="P0", status="in_progress"),
        )
        self.put("docs/todo/T-003-mid.md", todo_text("T-003", priority="P3"))
        self.sync()
        rollup = (self.root / "docs/todo/README.md").read_text()
        self.assertLess(rollup.index("T-002"), rollup.index("T-001"))
        self.assertLess(rollup.index("T-001"), rollup.index("T-003"))
        self.assertIn("in_progress: 1", rollup)
        first = self.snapshot()
        self.assertEqual(self.sync().changed, [])  # type: ignore[attr-defined]
        self.assertEqual(self.snapshot(), first)

    def test_rollup_edit_is_caught(self) -> None:
        self.put("docs/todo/T-001-a.md", todo_text("T-001"))
        self.sync()
        path = self.root / "docs/todo/README.md"
        path.write_text(path.read_text().replace("not_started: 1", "not_started: 0"))
        self.assertFails(self.check(), "docs/todo/README.md")

    def test_status_warns_about_old_in_flight_items_but_check_never_does(self) -> None:
        self.put(
            "docs/todo/T-001-old.md",
            todo_text("T-001", status="in_progress", updated="2026-01-01"),
        )
        self.put(
            "docs/todo/T-002-new.md",
            todo_text("T-002", status="in_progress", updated="2026-12-01"),
        )
        self.put("docs/todo/T-003-idle.md", todo_text("T-003", updated="2020-01-01"))
        self.sync()
        out = io.StringIO()
        with (
            mock.patch.object(docsync, "find_root", return_value=self.root),
            mock.patch.object(docsync, "_today", return_value="2026-12-02"),
            redirect_stdout(out),
        ):
            docsync.main(["status"])
        text = out.getvalue()
        self.assertIn("T-001", text.split("TODO warnings")[1])
        self.assertNotIn("T-002", text.split("TODO warnings")[1])  # fresh
        self.assertNotIn("T-003", text.split("TODO warnings")[1])  # not in flight
        with mock.patch.object(docsync, "_today", side_effect=AssertionError("clock")):
            self.assertClean(
                self.check()
            )  # check stays clock-free and never fails on age


class WorkflowTest(RepoCase):
    def wf(self, text: str) -> object:
        self.put(".github/workflows/ci.yml", text)
        return self.sync()

    GOOD = "name: x\non: push\npermissions:\n  contents: read\njobs:\n  a:\n    runs-on: x\n"

    def test_good_workflow_passes(self) -> None:
        self.assertClean(self.wf(self.GOOD))

    def test_unpinned_action(self) -> None:
        rep = self.wf(self.GOOD + "    steps:\n      - uses: actions/checkout@v4\n")
        self.assertFails(rep, "not pinned to a full commit SHA")

    def test_pinned_action_passes(self) -> None:
        sha = "a" * 40
        rep = self.wf(
            self.GOOD + f"    steps:\n      - uses: actions/checkout@{sha} # v4\n"
        )
        self.assertClean(rep)

    def test_missing_permissions(self) -> None:
        rep = self.wf("name: x\non: push\njobs:\n  a:\n    runs-on: x\n")
        self.assertFails(rep, "needs a top-level 'permissions:'")

    def test_pull_request_target(self) -> None:
        rep = self.wf(self.GOOD.replace("on: push", "on: pull_request_target"))
        self.assertFails(rep, "'pull_request_target' is forbidden")

    def test_comments_do_not_trigger(self) -> None:
        rep = self.wf("# uses: foo/bar@v1 and pull_request_target\n" + self.GOOD)
        self.assertClean(rep)


class SelfTestTest(unittest.TestCase):
    def test_real_engine_is_clean(self) -> None:
        self.assertEqual(docsync.audit_source(SCRIPT.read_text(encoding="utf-8")), [])

    def test_catches_injected_violations(self) -> None:
        cases = {
            "import socket\n": "forbidden import 'socket'",
            "import requests\n": "not allowed",
            "from urllib import request\n": "forbidden import",
            "import pickle\n": "forbidden import",
            "eval('1')\n": "call to eval()",
            "exec('x=1')\n": "call to exec()",
            "compile('x','f','exec')\n": "call to compile()",
            "__import__('os')\n": "call to __import__()",
            "import subprocess\nsubprocess.run(['git'], shell=True)\n": "without shell=False",
            "import subprocess\nsubprocess.run(['git'])\n": "without shell=False",
            "import subprocess\nsubprocess.run(['ls'], shell=False)\n": "starting with 'git'",
            "import subprocess\nsubprocess.run('git x', shell=False)\n": "starting with 'git'",
            "from subprocess import run\nrun(['git'], shell=True)\n": "without shell=False",
            "import os\nos.system('x')\n": "os.system() is not allowed",
        }
        for source, needle in cases.items():
            with self.subTest(source):
                findings = docsync.audit_source(source)
                self.assertTrue(
                    any(needle in f for f in findings), f"{needle!r} not in {findings}"
                )

    def test_re_compile_is_not_a_banned_call(self) -> None:
        self.assertEqual(docsync.audit_source("import re\nre.compile('x')\n"), [])

    def test_safe_subprocess_passes(self) -> None:
        src = "import subprocess\nsubprocess.run(['git', 'x'], shell=False)\n"
        self.assertEqual(docsync.audit_source(src), [])


if __name__ == "__main__":
    unittest.main()
