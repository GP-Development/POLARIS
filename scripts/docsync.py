#!/usr/bin/env python3
"""docsync: the documentation engine (Keystone Lite, see docs/documentation-system.md).

A change is finished when every document it touched is true again. This tool makes
documentation drift fail a check: generated files and blocks must be current, every
Markdown file needs front matter, relative links must resolve, and a doc that depends on
another doc or on code is flagged STALE until someone re-reads it and records a review.

Security properties (each is checked by `self-test` or by tests/unit/test_docsync.py):

* Standard library only. No network, no serialization or FFI modules, no eval/exec.
* The only program ever run is `git`, as a list with shell=False, with
  `-c core.fsmonitor=false`, a timeout, and no terminal prompt.
* Every path from front matter, links, config or the command line is untrusted: absolute
  paths, `..`, NUL and symlinks that leave the repo are rejected.
* Files are written atomically (temp file in the same directory, then os.replace) and
  only to generated targets, scaffolded files and the review ledger.
* Secret findings are reported as path:line plus a redaction, never the secret itself.
"""

from __future__ import annotations

import sys

if sys.version_info < (3, 11):  # tomllib arrived in 3.11
    sys.exit("docsync: Python 3.11 or newer is required.")

import argparse
import ast
import datetime
import hashlib
import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import tomllib

# --------------------------------------------------------------------------- constants

LEDGER_PATH = "docs/.docsync-state.json"
ALLOWLIST_PATH = "docs/.secret-allowlist"
CONFIG_PATH = ".docsync.toml"
DEFAULT_ROADMAP = "docs/plan/roadmap.md"
GIT_TIMEOUT_SECONDS = 30
MAX_SCAN_BYTES = 5 * 1024 * 1024

SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_SLUG = 60
GENERATED_BLOCK_RE = re.compile(
    r"<!-- docsync:begin ([a-z0-9._-]+) -->\n.*?<!-- docsync:end \1 -->", re.DOTALL
)
MARKER_RE = re.compile(r"^<!-- docsync:(begin|end) ([a-z0-9._-]+) -->$")
ADR_FILE_RE = re.compile(r"^docs/adr/(\d{4})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
ADR_STATUS_RE = re.compile(
    r"^- Status: (proposed|accepted|superseded by (\d{4}))\s*$", re.MULTILINE
)
ADR_DATE_RE = re.compile(r"^- Date: (\d{4}-\d{2}-\d{2})\s*$", re.MULTILINE)
ADR_SUPERSEDES_RE = re.compile(r"^- Supersedes: (\d{4}(?:, \d{4})*)\s*$", re.MULTILINE)
ADR_SECTIONS = (
    "Context",
    "Decision",
    "Alternatives considered",
    "Security impact",
    "Consequences",
)
TODO_FILE_RE = re.compile(r"^docs/todo/(T-\d{3,})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
TODO_INDEX = "docs/todo/README.md"
TODO_KEYS = frozenset(
    {
        "id",
        "title",
        "status",
        "priority",
        "produces",
        "blocked_by",
        "updated",
        "roadmap",
    }
)
TODO_STATUSES = (
    "not_started",
    "in_progress",
    "blocked",
    "in_review",
    "done",
    "dropped",
)
IN_FLIGHT = ("in_progress", "blocked", "in_review")
PRIORITIES = ("P0", "P1", "P2", "P3")
STALE_TODO_DAYS = 30
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SECURITY_DOC = "docs/security.md"
SECURITY_SECTIONS = (
    "Threat model",
    "Trust boundaries",
    "Secrets handling",
    "Security controls log",
)
DOC_KEYS = frozenset(
    {
        "doc_id",
        "title",
        "status",
        "owns",
        "update_when",
        "depends_on",
        "governs",
        "generated_by",
    }
)
GENERATED_IDS = frozenset({"docs-index", "adr-index", "todo-index"})
STATUSES = ("authoritative", "draft", "stub", "generated")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")

SECRET_PATTERNS: tuple[tuple[str, str], ...] = (
    ("private-key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("aws-access-key", r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    (
        "github-token",
        r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{50,}\b",
    ),
    ("anthropic-key", r"\bsk-ant-[A-Za-z0-9_-]{20,}"),
    ("openai-key", r"\bsk-(proj-)?[A-Za-z0-9_-]{20,}"),
    ("slack-token", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("stripe-live", r"\b(sk|rk)_live_[A-Za-z0-9]{16,}"),
    ("jwt", r"\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"),
    (
        "assigned-secret",
        (
            r"(?i)\b(secret|token|passw(or)?d|api[_-]?key|client[_-]?secret)\b"
            r"\s*[:=]\s*[\"']?([A-Za-z0-9/+_.=-]{16,})"
        ),
    ),
)

ALLOWED_IMPORTS = frozenset(
    {
        "argparse",
        "ast",
        "dataclasses",
        "datetime",
        "hashlib",
        "json",
        "os",
        "pathlib",
        "re",
        "subprocess",
        "sys",
        "tempfile",
        "textwrap",
        "tomllib",
        "typing",
        "__future__",
    }
)
FORBIDDEN_IMPORTS = frozenset(
    {
        "socket",
        "ssl",
        "urllib",
        "http",
        "pickle",
        "marshal",
        "shelve",
        "ctypes",
        "importlib",
    }
)
BANNED_CALLS = frozenset({"eval", "exec", "compile", "__import__"})
SUBPROCESS_NAMES = frozenset({"run", "Popen", "call", "check_call", "check_output"})
OS_EXEC_NAMES = frozenset({"system", "popen"})

FMValue = str | list[str] | bool | None


# --------------------------------------------------------------------------- data


class DocsyncError(Exception):
    """A usage or safety error that should stop the command (exit code 2)."""


@dataclass
class Doc:
    path: str
    meta: dict[str, FMValue]
    body: str

    @property
    def doc_id(self) -> str:
        return str(self.meta.get("doc_id", ""))

    @property
    def status(self) -> str:
        return str(self.meta.get("status", ""))

    def listing(self, key: str) -> list[str]:
        value = self.meta.get(key)
        return [str(x) for x in value] if isinstance(value, list) else []

    @property
    def fp(self) -> str:
        return fingerprint(self.body)


@dataclass
class Adr:
    path: str
    adr_id: str
    title: str
    status: str
    date: str
    superseded_by: str
    supersedes: list[str]
    text: str


@dataclass
class Todo:
    path: str
    todo_id: str
    meta: dict[str, FMValue]
    body: str

    @property
    def status(self) -> str:
        return str(self.meta.get("status", ""))

    @property
    def priority(self) -> str:
        return str(self.meta.get("priority", ""))

    def listing(self, key: str) -> list[str]:
        value = self.meta.get(key)
        return [str(x) for x in value] if isinstance(value, list) else []


@dataclass
class Report:
    failures: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    scanned: int = 0
    stale: dict[str, list[str]] = field(default_factory=dict)
    edges: dict[str, dict[str, str]] = field(default_factory=dict)
    docs: dict[str, Doc] = field(default_factory=dict)
    todos: dict[str, Todo] = field(default_factory=dict)
    changed: list[str] = field(default_factory=list)

    def fail(self, message: str) -> None:
        self.failures.append(message)


# --------------------------------------------------------------------------- clock


def _today() -> str:
    """The only clock read. Called by review, new-adr and first-time registration."""
    return datetime.datetime.now().astimezone().date().isoformat()


# --------------------------------------------------------------------------- git


def git(root: Path, *args: str) -> bytes:
    """Run git in `root`. Only git is ever executed; never through a shell."""
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        result = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", *args],
            cwd=root,
            env=env,
            shell=False,
            check=False,
            capture_output=True,
            timeout=GIT_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise DocsyncError(f"git failed to run: {type(exc).__name__}") from exc
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", "replace").strip().splitlines()
        raise DocsyncError(f"git {args[0]} failed: {detail[0] if detail else '?'}")
    return result.stdout


def find_root(start: Path | None = None) -> Path:
    here = start or Path(__file__).resolve().parent
    out = git(here, "rev-parse", "--show-toplevel").decode("utf-8").strip()
    return Path(out).resolve()


def path_error(rel: str) -> str | None:
    """Why `rel` is not an acceptable repo-relative path, or None if it is."""
    if not rel or "\0" in rel:
        return "empty or contains NUL"
    if rel.startswith("/") or (len(rel) > 1 and rel[1] == ":"):
        return "absolute path"
    if ".." in rel.split("/") or "\\" in rel:
        return "contains '..' or a backslash"
    return None


def safe_join(root: Path, rel: str) -> Path:
    problem = path_error(rel)
    if problem:
        raise DocsyncError(f"unsafe path {rel!r}: {problem}")
    target = (root / rel).resolve()
    try:
        target.relative_to(root.resolve())
    except ValueError as exc:
        raise DocsyncError(f"path escapes the repository: {rel!r}") from exc
    return target


def candidate_files(root: Path, staged: bool) -> list[str]:
    """Tracked files, plus new files that are not ignored. Ignored files (.env) never."""
    if staged:
        raw = git(root, "ls-files", "-z", "--cached")
    else:
        raw = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    found: set[str] = set()
    for item in raw.decode("utf-8", "surrogateescape").split("\0"):
        if not item or item.startswith(".git/") or path_error(item):
            continue
        if os.path.lexists(root / item):
            found.add(item)
    return sorted(found)


def read_for_scan(root: Path, rel: str, staged: bool) -> bytes:
    """File bytes for the secret scan. With `staged`, the index blob, not the disk."""
    if staged:
        return git(root, "show", f":{rel}")
    full = root / rel
    if full.is_symlink():
        return os.readlink(full).encode("utf-8", "surrogateescape")
    return full.read_bytes()


def atomic_write(root: Path, rel: str, text: str) -> None:
    """Write via a temp file in the same directory, then os.replace (never half-written)."""
    target = safe_join(root, rel)
    target.parent.mkdir(parents=True, exist_ok=True)
    temp_name = ""
    try:
        with tempfile.NamedTemporaryFile(
            "wb", dir=target.parent, delete=False, prefix=".docsync-", suffix=".tmp"
        ) as handle:
            temp_name = handle.name
            handle.write(text.encode("utf-8"))
        os.replace(temp_name, target)
    except BaseException:
        if temp_name and os.path.exists(temp_name):
            os.unlink(temp_name)
        raise


# --------------------------------------------------------------------------- front matter


class FrontMatterError(Exception):
    pass


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _parse_value(raw: str) -> FMValue:
    if raw in ("", "null", "~"):
        return None
    if raw == "true":
        return True
    if raw == "false":
        return False
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        if not inner:
            return []
        items = [_strip_quotes(part.strip()) for part in inner.split(",")]
        if any(not item for item in items):
            raise FrontMatterError("empty item in list")
        return items
    return _strip_quotes(raw)


def parse_front_matter(
    text: str, allowed: frozenset[str]
) -> tuple[dict[str, FMValue], str]:
    """A deliberate YAML subset. Unknown keys are an error: a typo must not opt a doc out."""
    if not text.startswith("---\n"):
        raise FrontMatterError("file must start with front matter ('---')")
    lines = text.split("\n")
    end = next((i for i in range(1, len(lines)) if lines[i] == "---"), None)
    if end is None:
        raise FrontMatterError("front matter is not closed with '---'")
    meta: dict[str, FMValue] = {}
    for number in range(1, end):
        line = lines[number]
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise FrontMatterError(f"line {number + 1}: no colon")
        key, _, raw = line.partition(":")
        key = key.strip()
        if key not in allowed:
            raise FrontMatterError(f"line {number + 1}: unknown key '{key}'")
        if key in meta:
            raise FrontMatterError(f"line {number + 1}: duplicate key '{key}'")
        try:
            meta[key] = _parse_value(raw.strip())
        except FrontMatterError as exc:
            raise FrontMatterError(f"line {number + 1}: {exc}") from exc
    return meta, "\n".join(lines[end + 1 :])


# --------------------------------------------------------------------------- fingerprints


def fingerprint(body: str) -> str:
    """SHA-256 over the authored body only: front matter and generated blocks excluded."""
    stripped = GENERATED_BLOCK_RE.sub("", body)
    norm = "\n".join(line.rstrip() for line in stripped.strip().splitlines())
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]


def glob_to_regex(pattern: str) -> re.Pattern[str]:
    """`*` never crosses `/`. `**` does. Use .fullmatch()."""
    if pattern.startswith("/") or ".." in pattern.split("/") or "\0" in pattern:
        raise ValueError(f"unsafe glob: {pattern!r}")
    i, out = 0, []
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:[^/]+/)*")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("".join(out))


def _file_hash(root: Path, rel: str, cache: dict[str, str]) -> str:
    if rel not in cache:
        full = root / rel
        if full.is_symlink():  # never follow: hash the link text
            data = os.readlink(full).encode("utf-8", "surrogateescape")
        else:
            data = full.read_bytes()
        cache[rel] = hashlib.sha256(data).hexdigest()
    return cache[rel]


def glob_fingerprint(
    root: Path, files: list[str], pattern: str, cache: dict[str, str]
) -> str | None:
    regex = glob_to_regex(pattern)
    matched = sorted(f for f in files if regex.fullmatch(f))
    if not matched:
        return None
    digest = hashlib.sha256()
    for rel in matched:
        digest.update(rel.encode() + b"\0" + _file_hash(root, rel, cache).encode())
        digest.update(b"\n")
    return digest.hexdigest()[:16]


# --------------------------------------------------------------------------- config


@dataclass
class Config:
    exclude: list[str]
    roadmap: str
    extra_patterns: list[tuple[str, re.Pattern[str]]]


def load_config(root: Path, rep: Report) -> Config | None:
    path = root / CONFIG_PATH
    if not path.is_file():
        rep.fail(f"{CONFIG_PATH} is missing")
        return None
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
        rep.fail(f"{CONFIG_PATH}: cannot parse ({type(exc).__name__})")
        return None
    unknown = set(data) - {"tier", "exclude", "roadmap", "secrets"}
    if unknown:
        rep.fail(f"{CONFIG_PATH}: unknown keys {sorted(unknown)}")
    if data.get("tier") != "lite":
        rep.fail(
            f'{CONFIG_PATH}: tier must be "lite" (this engine implements Lite only)'
        )
        return None
    exclude = data.get("exclude", [])
    roadmap = data.get("roadmap", DEFAULT_ROADMAP)
    if not isinstance(exclude, list) or not all(isinstance(x, str) for x in exclude):
        rep.fail(f"{CONFIG_PATH}: exclude must be a list of strings")
        return None
    if not isinstance(roadmap, str) or path_error(roadmap):
        rep.fail(f"{CONFIG_PATH}: roadmap must be a safe relative path")
        return None
    extras: list[tuple[str, re.Pattern[str]]] = []
    secrets = data.get("secrets", {})
    for entry in secrets.get("extra_patterns", []) if isinstance(secrets, dict) else []:
        try:
            extras.append((str(entry["name"]), re.compile(str(entry["regex"]))))
        except (KeyError, TypeError, re.error):
            rep.fail(f"{CONFIG_PATH}: a secrets.extra_patterns entry is invalid")
    return Config(exclude=list(exclude), roadmap=roadmap, extra_patterns=extras)


# --------------------------------------------------------------------------- loading docs


def _read_text(root: Path, rel: str, rep: Report) -> str | None:
    try:
        target = safe_join(root, rel)
        return target.read_text(encoding="utf-8").replace("\r\n", "\n")
    except (DocsyncError, OSError, UnicodeDecodeError) as exc:
        rep.fail(f"{rel}: cannot read as UTF-8 inside the repo ({exc})")
        return None


def load_docs(
    root: Path, files: list[str], excluded: set[str], rep: Report
) -> dict[str, Doc]:
    docs: dict[str, Doc] = {}
    for rel in files:
        if not rel.endswith(".md") or rel in excluded or ADR_FILE_RE.match(rel):
            continue
        if rel.startswith("docs/todo/") and rel != TODO_INDEX:
            continue  # TODO files have their own shape (load_todos)
        text = _read_text(root, rel, rep)
        if text is None:
            continue
        try:
            meta, body = parse_front_matter(text, DOC_KEYS)
        except FrontMatterError as exc:
            rep.fail(f"{rel}: front matter: {exc}")
            continue
        docs[rel] = Doc(rel, meta, body)
    return docs


def validate_docs(
    root: Path, docs: dict[str, Doc], files: list[str], rep: Report
) -> None:
    by_id: dict[str, str] = {}
    for rel, doc in sorted(docs.items()):
        meta = doc.meta
        for key in ("doc_id", "title", "status", "owns", "update_when"):
            value = meta.get(key)
            if not isinstance(value, str) or not value.strip():
                rep.fail(f"{rel}: '{key}' is required and must be non-empty text")
        if "depends_on" not in meta or not isinstance(meta["depends_on"], list):
            rep.fail(f"{rel}: 'depends_on' is required (use [] if none)")
        if "governs" in meta and not isinstance(meta["governs"], list):
            rep.fail(f"{rel}: 'governs' must be a list")
        doc_id = doc.doc_id
        if doc_id and not SLUG_RE.match(doc_id):
            rep.fail(f"{rel}: doc_id '{doc_id}' must match ^[a-z0-9]+(-[a-z0-9]+)*$")
        if doc_id in by_id:
            rep.fail(f"{rel}: duplicate doc_id '{doc_id}' (also {by_id[doc_id]})")
        by_id[doc_id] = rel
        if doc.status and doc.status not in STATUSES:
            rep.fail(f"{rel}: status '{doc.status}' is not one of {STATUSES}")
        generated_by = meta.get("generated_by")
        if (doc.status == "generated") != (generated_by is not None):
            rep.fail(f"{rel}: generated_by is required iff status is 'generated'")
        if isinstance(generated_by, str) and path_error(generated_by):
            rep.fail(f"{rel}: unsafe generated_by path")
        for pattern in doc.listing("governs"):
            try:
                regex = glob_to_regex(pattern)
            except ValueError:
                rep.fail(f"{rel}: unsafe governs glob {pattern!r}")
                continue
            if not any(regex.fullmatch(f) for f in files):
                rep.fail(f"{rel}: governs glob {pattern!r} matches no file")
    for rel, doc in sorted(docs.items()):
        for dep in doc.listing("depends_on"):
            target = by_id.get(dep)
            if target is None and dep in GENERATED_IDS:
                rep.fail(
                    f"{rel}: depends_on generated doc '{dep}' "
                    "(depend on its source instead)"
                )
            elif target is None:
                rep.fail(f"{rel}: depends_on unknown doc_id '{dep}'")
            elif docs[target].status == "generated":
                rep.fail(
                    f"{rel}: depends_on generated doc '{dep}' "
                    "(depend on its source instead)"
                )


# --------------------------------------------------------------------------- ADRs


def load_todos(
    root: Path, files: list[str], excluded: set[str], rep: Report
) -> dict[str, Todo]:
    todos: dict[str, Todo] = {}
    for rel in files:
        if not rel.startswith("docs/todo/") or not rel.endswith(".md"):
            continue
        if rel == TODO_INDEX or rel in excluded:
            continue
        match = TODO_FILE_RE.match(rel)
        if not match:
            rep.fail(f"{rel}: must be named T-NNN-slug.md (lowercase slug)")
            continue
        text = _read_text(root, rel, rep)
        if text is None:
            continue
        try:
            meta, body = parse_front_matter(text, TODO_KEYS)
        except FrontMatterError as exc:
            rep.fail(f"{rel}: front matter: {exc}")
            continue
        todo_id = match.group(1)
        if meta.get("id") != todo_id:
            rep.fail(
                f"{rel}: filename must start with its id ({meta.get('id')!r} vs {todo_id})"
            )
            continue
        for key in ("title", "roadmap"):
            value = meta.get(key)
            if not isinstance(value, str) or not value.strip():
                rep.fail(f"{rel}: '{key}' is required and must be non-empty text")
        for key in ("produces", "blocked_by"):
            if not isinstance(meta.get(key), list):
                rep.fail(f"{rel}: '{key}' is required (use [] if none)")
        if meta.get("status") not in TODO_STATUSES:
            rep.fail(
                f"{rel}: status '{meta.get('status')}' is not one of {TODO_STATUSES}"
            )
        if meta.get("priority") not in PRIORITIES:
            rep.fail(
                f"{rel}: priority '{meta.get('priority')}' is not one of {PRIORITIES}"
            )
        updated = meta.get("updated")
        if not isinstance(updated, str) or not ISO_DATE_RE.match(updated):
            rep.fail(f"{rel}: 'updated' must be YYYY-MM-DD")
        required = ["Goal", "Definition of done"]
        if meta.get("status") == "dropped":
            required.append("Why dropped")
        for section in required:
            if not re.search(rf"^## {re.escape(section)}\s*$", body, re.MULTILINE):
                rep.fail(f"{rel}: missing section '## {section}'")
        if todo_id in todos:
            rep.fail(f"{rel}: duplicate TODO id {todo_id} (also {todos[todo_id].path})")
            continue
        todos[todo_id] = Todo(rel, todo_id, meta, body)
    return todos


def roadmap_headings(root: Path, cfg_roadmap: str) -> set[str] | None:
    """`## A`, `## A / ### B`, ... as 'A', 'A / B'. None if the file is missing."""
    path = root / cfg_roadmap
    if not path.is_file():
        return None
    found: set[str] = set()
    trail: list[str] = []
    in_fence = False
    for line in path.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n"):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        match = None if in_fence else re.match(r"^(#{2,4}) (.+?)\s*$", line)
        if not match:
            continue
        depth = len(match.group(1)) - 2
        trail = [*trail[:depth], match.group(2)]
        found.add(" / ".join(trail))
    return found


def validate_todos(
    root: Path,
    todos: dict[str, Todo],
    docs: dict[str, Doc],
    cfg: Config,
    rep: Report,
) -> None:
    headings: set[str] | None = None
    if any(t.meta.get("roadmap") not in ("none", None) for t in todos.values()):
        headings = roadmap_headings(root, cfg.roadmap)
    for todo in sorted(todos.values(), key=lambda t: t.todo_id):
        where = todo.path
        for blocker in todo.listing("blocked_by"):
            if blocker not in todos:
                rep.fail(f"{where}: blocked_by unknown TODO '{blocker}'")
        if todo.status == "blocked" and not todo.listing("blocked_by"):
            rep.fail(f"{where}: blocked but blocked_by is empty")
        for produced in todo.listing("produces"):
            problem = path_error(produced)
            if problem:
                rep.fail(f"{where}: unsafe produces path {produced!r}: {problem}")
                continue
            if todo.status != "done":
                continue
            if not os.path.exists(root / produced):
                rep.fail(f"{where}: done, but {produced} does not exist")
            doc = docs.get(produced)
            if doc is not None and doc.status in ("draft", "stub"):
                rep.fail(f"{where}: done, but {produced} is '{doc.status}'")
        wanted = todo.meta.get("roadmap")
        if isinstance(wanted, str) and wanted != "none":
            if headings is None:
                rep.fail(f"{where}: roadmap file {cfg.roadmap} is missing")
            elif wanted not in headings:
                rep.fail(
                    f"{where}: roadmap heading '{wanted}' not found in {cfg.roadmap} "
                    "(use 'Section' or 'Section / Sub-section', or 'none')"
                )


def load_adrs(
    root: Path, files: list[str], excluded: set[str], rep: Report
) -> dict[str, Adr]:
    adrs: dict[str, Adr] = {}
    for rel in files:
        match = ADR_FILE_RE.match(rel)
        if not match or rel in excluded:
            continue
        text = _read_text(root, rel, rep)
        if text is None:
            continue
        adr_id = match.group(1)
        heading = re.search(r"^# (\d{4}) — (.+?)\s*$", text, re.MULTILINE)
        if not heading or heading.group(1) != adr_id:
            rep.fail(f"{rel}: first heading must be '# {adr_id} — <title>'")
            continue
        status = ADR_STATUS_RE.search(text)
        date = ADR_DATE_RE.search(text)
        if not status:
            rep.fail(f"{rel}: needs '- Status: proposed|accepted|superseded by NNNN'")
            continue
        if not date:
            rep.fail(f"{rel}: needs '- Date: YYYY-MM-DD'")
            continue
        for section in ADR_SECTIONS:
            if not re.search(rf"^## {re.escape(section)}\s*$", text, re.MULTILINE):
                rep.fail(f"{rel}: missing section '## {section}'")
        sup = ADR_SUPERSEDES_RE.search(text)
        if adr_id in adrs:
            rep.fail(f"{rel}: duplicate ADR id {adr_id}")
        adrs[adr_id] = Adr(
            path=rel,
            adr_id=adr_id,
            title=heading.group(2),
            status="superseded" if status.group(2) else status.group(1),
            date=date.group(1),
            superseded_by=status.group(2) or "",
            supersedes=sup.group(1).split(", ") if sup else [],
            text=text,
        )
    return adrs


def adr_fingerprint(adr: Adr) -> str:
    """Body fingerprint. Only the Status line may change on an accepted ADR."""
    body = ADR_STATUS_RE.sub("- Status: *", adr.text, count=1)
    return fingerprint(body)


def check_supersession(adrs: dict[str, Adr], rep: Report) -> None:
    for adr in adrs.values():
        if adr.superseded_by:
            newer = adrs.get(adr.superseded_by)
            if newer is None:
                rep.fail(f"{adr.path}: superseded by unknown ADR {adr.superseded_by}")
            elif adr.adr_id not in newer.supersedes:
                rep.fail(
                    f"{adr.path}: ADR {adr.superseded_by} must list "
                    f"'- Supersedes: {adr.adr_id}' (links must be symmetric)"
                )
        for old_id in adr.supersedes:
            old = adrs.get(old_id)
            if old is None or old.superseded_by != adr.adr_id:
                rep.fail(
                    f"{adr.path}: supersedes {old_id}, which must say "
                    f"'superseded by {adr.adr_id}'"
                )


# --------------------------------------------------------------------------- generators


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def _rel_link(from_path: str, to_path: str) -> str:
    start = os.path.dirname(from_path) or "."
    return os.path.relpath(to_path, start).replace(os.sep, "/")


def whole_file(
    doc_id: str,
    title: str,
    owns: str,
    update_when: str,
    source: str,
    body: str,
) -> str:
    return (
        "---\n"
        f"doc_id: {doc_id}\n"
        f"title: {title}\n"
        "status: generated\n"
        f"owns: {owns}\n"
        f"update_when: {update_when}\n"
        "depends_on: []\n"
        "generated_by: scripts/docsync.py\n"
        "---\n\n"
        "<!-- GENERATED FILE — DO NOT EDIT. Regenerate: python3 scripts/docsync.py sync\n"
        f"     Source of truth: {source} -->\n\n"
        f"{body.strip()}\n"
    )


def gen_docs_index(meta: dict[str, dict[str, FMValue]]) -> str:
    rows = ["| Doc | doc_id | Status | Owns |", "| --- | --- | --- | --- |"]
    for path in sorted(meta):
        m = meta[path]
        link = _rel_link("docs/README.md", path)
        rows.append(
            f"| [{_cell(path)}]({link}) | `{m.get('doc_id')}` | {m.get('status')} "
            f"| {_cell(str(m.get('owns')))} |"
        )
    body = (
        "# Documentation index\n\n"
        "Every document in the repository, built from each file's front matter. "
        "To add a document, give it front matter and run the sync command above. "
        "Decision records are listed in [adr/README.md](adr/README.md).\n\n"
        + "\n".join(rows)
    )
    return whole_file(
        "docs-index",
        "Documentation index",
        "The list of every document in the repository",
        "Never by hand: regenerate after any document is added, renamed or retitled",
        "front matter of every document",
        body,
    )


def gen_adr_index(adrs: dict[str, Adr]) -> str:
    rows = ["| ADR | Title | Status | Date |", "| --- | --- | --- | --- |"]
    for adr_id in sorted(adrs):
        adr = adrs[adr_id]
        status = (
            f"superseded by {adr.superseded_by}" if adr.superseded_by else adr.status
        )
        link = _rel_link("docs/adr/README.md", adr.path)
        rows.append(
            f"| [{adr_id}]({link}) | {_cell(adr.title)} | {status} | {adr.date} |"
        )
    body = (
        "# Architecture decision records\n\n"
        "One file per decision. An accepted record is never edited: to reverse it, "
        "write a new record that supersedes it. Copy `TEMPLATE.md` or run "
        '`python3 scripts/docsync.py new-adr <slug> --title "..."`.\n\n'
        + "\n".join(rows)
    )
    return whole_file(
        "adr-index",
        "Decision record index",
        "The list of every decision record and its status",
        "Never by hand: regenerate after any decision record changes",
        "docs/adr/NNNN-*.md",
        body,
    )


def gen_todo_index(todos: dict[str, Todo]) -> str:
    counts = {status: 0 for status in TODO_STATUSES}
    for todo in todos.values():
        if todo.status in counts:
            counts[todo.status] += 1
    summary = " · ".join(f"{status}: {n}" for status, n in counts.items())
    updates = sorted(str(t.meta.get("updated", "")) for t in todos.values())
    newest = updates[-1] if updates else "-"
    if todos:
        ordered = sorted(
            todos.values(),
            key=lambda t: (
                PRIORITIES.index(t.priority) if t.priority in PRIORITIES else 99,
                t.todo_id,
            ),
        )
        rows = [
            "| ID | Title | Status | Priority | Updated | Roadmap |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for t in ordered:
            link = _rel_link(TODO_INDEX, t.path)
            rows.append(
                f"| [{t.todo_id}]({link}) | {_cell(str(t.meta.get('title')))} "
                f"| {t.status} | {t.priority} | {t.meta.get('updated')} "
                f"| {_cell(str(t.meta.get('roadmap')))} |"
            )
        table = "\n".join(rows)
    else:
        table = "No TODOs yet."
    body = (
        "# TODO index\n\n"
        "The work tracker. One file per item under `docs/todo/`; edit the item, never "
        "this page. Create items with "
        '`python3 scripts/docsync.py new-todo <slug> --title "..." --priority P2`. '
        "Ids are permanent: a bad idea becomes `dropped` with a `## Why dropped`, "
        "never a deletion. Each item points at a section of the reference plan "
        "(`docs/plan/roadmap.md`) or says `none`.\n\n"
        f"{summary}\n\nLast update: {newest}\n\n{table}"
    )
    return whole_file(
        "todo-index",
        "TODO index",
        "The list and status counts of every TODO",
        "Never by hand: regenerate after any TODO changes",
        "docs/todo/T-*.md",
        body,
    )


def gen_registry(meta: dict[str, dict[str, FMValue]]) -> str:
    rows = [
        "| Path | doc_id | Status | Owns | Update when | Governs |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for path in sorted(meta):
        m = meta[path]
        governs = m.get("governs")
        gov = ", ".join(f"`{g}`" for g in governs) if isinstance(governs, list) else ""
        rows.append(
            f"| `{path}` | `{m.get('doc_id')}` | {m.get('status')} "
            f"| {_cell(str(m.get('owns')))} | {_cell(str(m.get('update_when')))} "
            f"| {gov} |"
        )
    return "\n".join(rows)


def gen_doc_map(meta: dict[str, dict[str, FMValue]], host: str) -> str:
    entries = sorted(
        (str(m.get("doc_id")), path, m)
        for path, m in meta.items()
        if m.get("status") == "authoritative" and path != host
    )
    return "\n".join(
        f"- [{m.get('title')}]({_rel_link(host, path)}): {m.get('owns')}"
        for _, path, m in entries
    )


BLOCK_TARGETS = {"CLAUDE.md": "registry", "README.md": "doc-map"}


def apply_block(text: str, block_id: str, content: str) -> str | None:
    """Replace the block body, or None if the markers are missing."""
    pattern = re.compile(
        rf"(<!-- docsync:begin {re.escape(block_id)} -->\n).*?"
        rf"(<!-- docsync:end {re.escape(block_id)} -->)",
        re.DOTALL,
    )
    if not pattern.search(text):
        return None
    inner = content.strip() + "\n" if content.strip() else ""
    return pattern.sub(lambda m: m.group(1) + inner + m.group(2), text, count=1)


def check_markers(path: str, text: str, allowed: set[str], rep: Report) -> None:
    open_id: str | None = None
    seen: set[str] = set()
    in_fence = False
    for number, line in enumerate(text.split("\n"), start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        match = None if in_fence else MARKER_RE.match(line)
        if not match:
            continue
        kind, block_id = match.groups()
        if kind == "begin":
            if open_id is not None:
                rep.fail(f"{path}:{number}: nested docsync marker '{block_id}'")
            open_id = block_id
            if block_id not in allowed:
                rep.fail(f"{path}:{number}: marker '{block_id}' has no generator")
        else:
            if open_id != block_id:
                rep.fail(f"{path}:{number}: unmatched end marker '{block_id}'")
            else:
                seen.add(block_id)
            open_id = None
    if open_id is not None:
        rep.fail(f"{path}: unclosed docsync marker '{open_id}'")
    for missing in sorted(allowed - seen):
        rep.fail(f"{path}: generator '{missing}' has no begin/end markers")


# --------------------------------------------------------------------------- source checks


def redact(value: str) -> str:
    return f"{value[:4]}…[{len(value)} chars]"


def parse_allowlist(root: Path, rep: Report) -> dict[tuple[str, str], str]:
    path = root / ALLOWLIST_PATH
    entries: dict[tuple[str, str], str] = {}
    if not path.is_file():
        return entries
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 2)
        ok = (
            len(parts) == 3
            and re.fullmatch(r"[0-9a-f]{64}", parts[0]) is not None
            and path_error(parts[1]) is None
            and len(parts[2].strip()) >= 10
        )
        if not ok:
            rep.fail(
                f"{ALLOWLIST_PATH}:{number}: expected "
                "'<sha256>  <path>  <reason of 10+ chars>'"
            )
            continue
        entries[(parts[0], parts[1])] = parts[2]
    return entries


def scan_secrets(
    root: Path, files: list[str], cfg: Config, staged: bool, rep: Report
) -> None:
    patterns = [(n, re.compile(rx)) for n, rx in SECRET_PATTERNS] + cfg.extra_patterns
    allow = parse_allowlist(root, rep)
    used: set[tuple[str, str]] = set()
    for rel in files:
        try:
            data = read_for_scan(root, rel, staged)
        except (OSError, DocsyncError):
            rep.skipped.append(f"{rel} (unreadable)")
            continue
        if b"\0" in data[:8192] or len(data) > MAX_SCAN_BYTES:
            rep.skipped.append(f"{rel} (binary or too large)")
            continue
        rep.scanned += 1
        text = data.decode("utf-8", "replace")
        for number, line in enumerate(text.split("\n"), start=1):
            seen: set[int] = set()
            for name, regex in patterns:
                for match in regex.finditer(line):
                    if match.start() in seen:
                        continue
                    seen.add(match.start())
                    value = match.group(0)
                    key = (hashlib.sha256(value.encode()).hexdigest(), rel)
                    if key in allow:
                        used.add(key)
                        continue
                    rep.fail(
                        f"{rel}:{number}: possible secret ({name}): {redact(value)}"
                    )
    if rep.scanned == 0:
        rep.fail("secret scan examined zero files (an empty check is a failure)")
    for key in sorted(set(allow) - used):
        rep.fail(f"{ALLOWLIST_PATH}: stale entry for {key[1]} ({key[0][:12]}…)")


def check_env_files(root: Path, files: list[str], rep: Report) -> None:
    for rel in files:
        name = rel.rsplit("/", 1)[-1]
        if (name == ".env" or name.startswith(".env.")) and not name.endswith(
            ".example"
        ):
            rep.fail(f"{rel}: env files must not be tracked (use .env.example)")
    gitignore = root / ".gitignore"
    have = (
        {ln.strip() for ln in gitignore.read_text(encoding="utf-8").splitlines()}
        if gitignore.is_file()
        else set()
    )
    for required in (".env", ".env.*", "!.env.example"):
        if required not in have:
            rep.fail(f".gitignore must contain the line {required!r}")


def check_workflows(root: Path, files: list[str], staged: bool, rep: Report) -> None:
    uses_re = re.compile(r"^\s*(?:-\s+)?uses:\s*([^\s#]+)")
    for rel in files:
        if not re.match(r"^\.github/workflows/[^/]+\.ya?ml$", rel):
            continue
        try:
            text = read_for_scan(root, rel, staged).decode("utf-8", "replace")
        except (OSError, DocsyncError):
            rep.fail(f"{rel}: cannot read workflow")
            continue
        lines = [ln for ln in text.split("\n") if not ln.lstrip().startswith("#")]
        if not any(re.match(r"^permissions:", ln) for ln in lines):
            rep.fail(f"{rel}: needs a top-level 'permissions:' block")
        for ln in lines:
            if "pull_request_target" in ln:
                rep.fail(f"{rel}: 'pull_request_target' is forbidden")
            match = uses_re.match(ln)
            if not match:
                continue
            ref = match.group(1).strip("\"'")
            if ref.startswith("./"):
                continue
            pinned = (
                re.search(r"@sha256:[0-9a-f]{64}$", ref)
                if ref.startswith("docker://")
                else re.search(r"@[0-9a-f]{40}$", ref)
            )
            if not pinned:
                rep.fail(f"{rel}: action '{ref}' is not pinned to a full commit SHA")


def check_security_doc(root: Path, rep: Report) -> None:
    path = root / SECURITY_DOC
    if not path.is_file():
        rep.fail(f"{SECURITY_DOC} is missing")
        return
    text = path.read_text(encoding="utf-8")
    for section in SECURITY_SECTIONS:
        if not re.search(rf"^## {re.escape(section)}\s*$", text, re.MULTILINE):
            rep.fail(f"{SECURITY_DOC}: missing section '## {section}'")


def check_unstaged(root: Path, rep: Report) -> None:
    """For --staged: what was checked must be what gets committed."""
    changed = git(root, "diff", "--name-only", "-z").decode("utf-8", "replace")
    fresh = git(root, "ls-files", "-z", "--others", "--exclude-standard").decode(
        "utf-8", "replace"
    )
    for rel in sorted(set(changed.split("\0") + fresh.split("\0"))):
        if rel and (
            rel in ("CLAUDE.md", "README.md", LEDGER_PATH) or rel.startswith("docs/")
        ):
            rep.fail(
                f"{rel}: has unstaged changes; stage it so what was checked is committed"
            )


# --------------------------------------------------------------------------- links, tracking


def check_links(root: Path, path: str, text: str, rep: Report) -> None:
    in_fence = False
    for number, line in enumerate(text.split("\n"), start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        cleaned = re.sub(r"`[^`\n]*`", "", line)
        for match in LINK_RE.finditer(cleaned):
            target = match.group(1)
            if target.startswith(("#", "//")) or SCHEME_RE.match(target):
                continue
            target = target.split("#", 1)[0].split("?", 1)[0]
            if not target:
                continue
            if target.startswith("/"):
                rep.fail(f"{path}:{number}: absolute link '{target}'")
                continue
            joined = os.path.normpath(os.path.join(os.path.dirname(path), target))
            joined = joined.replace(os.sep, "/")
            if joined.startswith("..") or path_error(joined):
                rep.fail(f"{path}:{number}: link '{target}' leaves the repository")
            elif not os.path.exists(root / joined):
                rep.fail(f"{path}:{number}: broken link '{target}'")


def check_draft_tracking(
    docs: dict[str, Doc], todos: dict[str, Todo], rep: Report
) -> None:
    """A draft or stub doc is an honest gap, so some live TODO must own closing it."""
    produced = {
        path
        for todo in todos.values()
        if todo.status != "dropped"
        for path in todo.listing("produces")
    }
    for doc in sorted(docs.values(), key=lambda d: d.path):
        if doc.status in ("draft", "stub") and doc.path not in produced:
            rep.fail(
                f"{doc.path}: is '{doc.status}' but no non-dropped TODO lists it in "
                "produces (an honest gap needs a tracked item)"
            )


# --------------------------------------------------------------------------- ledger


def load_ledger(root: Path, rep: Report) -> dict[str, Any]:
    empty: dict[str, Any] = {
        "version": 2,
        "updated": "",
        "adr_ids": [],
        "adrs": {},
        "docs": {},
        "todo_ids": [],
    }
    path = root / LEDGER_PATH
    if not path.is_file():
        return empty
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        rep.fail(f"{LEDGER_PATH}: not valid JSON (take one side of a merge, run sync)")
        return empty
    if not isinstance(data, dict) or data.get("version") != 2:
        rep.fail(f"{LEDGER_PATH}: unsupported or malformed ledger")
        return empty
    for key, default in empty.items():
        data.setdefault(key, default)
    return data


def dump_json(data: dict[str, Any]) -> str:
    return json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def current_edges(
    root: Path,
    doc: Doc,
    by_id: dict[str, Doc],
    files: list[str],
    cache: dict[str, str],
) -> dict[str, str]:
    edges: dict[str, str] = {}
    for dep in doc.listing("depends_on"):
        target = by_id.get(dep)
        if target is not None and target.status != "generated":
            edges[f"doc:{dep}"] = target.fp
    for pattern in doc.listing("governs"):
        try:
            fp = glob_fingerprint(root, files, pattern, cache)
        except ValueError:
            continue
        if fp is not None:
            edges[f"path:{pattern}"] = fp
    return edges


def stale_message(doc: Doc, edge: str) -> str:
    name = edge.partition(":")[2]
    return (
        f"STALE: {doc.path} was last reviewed against an older '{edge}'.\n"
        "  Re-read it against the current files, fix it if it disagrees, then run:\n"
        f"    python3 scripts/docsync.py review {doc.doc_id} --by <who> "
        f'--note "<what you checked, naming {name}>"\n'
        "  If you cannot tell whether it is still true: set status: draft, write the\n"
        "  uncertainty into the doc, and add an unchecked roadmap item. Do NOT review."
    )


def reconcile_ledger(
    root: Path,
    docs: dict[str, Doc],
    adrs: dict[str, Adr],
    todos: dict[str, Todo],
    files: list[str],
    write: bool,
    rep: Report,
    today: str | None,
) -> None:
    ledger = load_ledger(root, rep)
    cache: dict[str, str] = {}
    by_id = {d.doc_id: d for d in docs.values()}
    tracked = {d.doc_id: d for d in docs.values() if d.status != "generated"}
    old_rows: dict[str, Any] = ledger["docs"]
    new_rows: dict[str, Any] = {}
    registered = False
    for doc_id, doc in sorted(tracked.items()):
        edges = current_edges(root, doc, by_id, files, cache)
        rep.edges[doc_id] = edges
        row = old_rows.get(doc_id)
        if row is None:
            if write:
                stamp = today or _today()
                new_rows[doc_id] = {
                    "path": doc.path,
                    "fingerprint": doc.fp,
                    "verified_against": dict(edges),
                    "reviewed_fingerprint": None,
                    "last_review": {
                        "date": stamp,
                        "by": "bootstrap",
                        "note": "registered on creation",
                    },
                }
                registered = True
            else:
                rep.fail(
                    f"{doc.path}: no ledger row (run: python3 scripts/docsync.py sync)"
                )
            continue
        recorded: dict[str, str] = row.get("verified_against", {})
        stale = [e for e in sorted(edges) if e in recorded and recorded[e] != edges[e]]
        if stale:
            rep.stale[doc_id] = stale
            for edge in stale:
                rep.fail(stale_message(doc, edge))
        new_rows[doc_id] = {
            "path": doc.path,
            "fingerprint": doc.fp,
            "verified_against": {e: recorded.get(e, edges[e]) for e in edges},
            "reviewed_fingerprint": row.get("reviewed_fingerprint"),
            "last_review": row.get("last_review", {}),
        }
    for doc_id, row in sorted(old_rows.items()):
        if doc_id not in tracked and not write:
            rep.fail(f"{LEDGER_PATH}: row '{doc_id}' has no matching doc (run sync)")

    # Done TODOs: every produced doc must have been reviewed at its current content.
    by_path = {d.path: d for d in tracked.values()}
    for todo in sorted(todos.values(), key=lambda t: t.todo_id):
        if todo.status != "done":
            continue
        for produced in todo.listing("produces"):
            made = by_path.get(produced)
            if made is None:
                continue
            doc = made
            if new_rows.get(doc.doc_id, {}).get("reviewed_fingerprint") != doc.fp:
                rep.fail(
                    f"{todo.path}: done, but {produced} has not been reviewed since it "
                    f"last changed. Re-read it, then run: python3 scripts/docsync.py "
                    f'review {doc.doc_id} --by <who> --note "<what you checked>"'
                )

    # TODOs: ids are permanent; a deleted file is a failure.
    old_tids: list[str] = list(ledger["todo_ids"])
    for tid in sorted(set(old_tids) - set(todos)):
        rep.fail(
            f"TODO {tid} was deleted; mark it dropped (with '## Why dropped') instead"
        )
    new_tids = sorted(set(old_tids) | set(todos))
    if write and set(new_tids) - set(old_tids):
        registered = True
    if not write and set(todos) - set(old_tids):
        rep.fail(f"{LEDGER_PATH}: TODO ids out of date (run sync)")

    # ADRs: ids are permanent, accepted bodies are immutable.
    old_ids: list[str] = list(ledger["adr_ids"])
    for adr_id in sorted(set(old_ids) - set(adrs)):
        rep.fail(f"ADR {adr_id} was deleted; supersede it instead of deleting it")
    new_ids = sorted(set(old_ids) | set(adrs))
    old_adrs: dict[str, str] = ledger["adrs"]
    new_adrs: dict[str, str] = dict(old_adrs)
    for adr_id, adr in sorted(adrs.items()):
        fp = adr_fingerprint(adr)
        if adr_id in old_adrs:
            if old_adrs[adr_id] != fp:
                rep.fail(
                    f"{adr.path}: accepted ADR body changed (write a new ADR instead)"
                )
            if adr.status == "proposed":
                rep.fail(f"{adr.path}: an accepted ADR cannot go back to 'proposed'")
        elif adr.status in ("accepted", "superseded"):
            if write:
                new_adrs[adr_id] = fp
            else:
                rep.fail(f"{adr.path}: accepted but not in the ledger (run sync)")
    if write and set(new_ids) - set(old_ids):
        registered = True
    if not write and set(new_ids) != set(old_ids) and set(adrs) - set(old_ids):
        rep.fail(f"{LEDGER_PATH}: ADR ids out of date (run sync)")

    desired: dict[str, Any] = {
        "version": 2,
        "updated": ledger.get("updated", ""),
        "adr_ids": new_ids,
        "adrs": new_adrs,
        "docs": new_rows,
        "todo_ids": new_tids,
    }
    if registered:
        desired["updated"] = today or _today()
    current_text = dump_json(ledger)
    desired_text = dump_json(desired)
    if write:
        if desired_text != current_text or not (root / LEDGER_PATH).is_file():
            atomic_write(root, LEDGER_PATH, desired_text)
            rep.changed.append(LEDGER_PATH)
    elif desired_text != current_text and not rep.stale:
        rep.fail(f"{LEDGER_PATH} is out of date (run: python3 scripts/docsync.py sync)")


# --------------------------------------------------------------------------- run


def _meta_of(docs: dict[str, Doc]) -> dict[str, dict[str, FMValue]]:
    return {path: doc.meta for path, doc in docs.items()}


def _sync_file(
    root: Path, rel: str, expected: str, write: bool, rep: Report, label: str
) -> None:
    path = root / rel
    actual = (
        path.read_text(encoding="utf-8").replace("\r\n", "\n")
        if path.is_file()
        else None
    )
    if actual == expected:
        return
    if write:
        atomic_write(root, rel, expected)
        rep.changed.append(rel)
    else:
        rep.fail(
            f"{rel}: {label} is out of date (run: python3 scripts/docsync.py sync)"
        )


def run(
    write: bool,
    staged: bool = False,
    root: Path | None = None,
    today: str | None = None,
) -> Report:
    """Load, check and (if `write`) regenerate. Importable so tests skip the CLI."""
    rep = Report()
    root = (root or find_root()).resolve()
    cfg = load_config(root, rep)
    if cfg is None:
        return rep
    files = candidate_files(root, staged=False)
    index_files = candidate_files(root, staged=True) if staged else files

    excluded: set[str] = set()
    for pattern in cfg.exclude:
        try:
            regex = glob_to_regex(pattern)
        except ValueError:
            rep.fail(f"{CONFIG_PATH}: unsafe exclude glob {pattern!r}")
            continue
        hits = {f for f in files if regex.fullmatch(f)}
        if not hits:
            rep.fail(f"{CONFIG_PATH}: exclude glob {pattern!r} matches no file")
        excluded |= hits

    # Source checks (3): secrets, env files, workflows, security doc.
    scan_files = index_files
    scan_secrets(root, scan_files, cfg, staged, rep)
    check_env_files(root, files, rep)
    check_workflows(root, index_files, staged, rep)
    if staged:
        check_unstaged(root, rep)

    # Load (1) and validate.
    docs = load_docs(root, files, excluded, rep)
    adrs = load_adrs(root, files, excluded, rep)
    todos = load_todos(root, files, excluded, rep)
    rep.todos = todos
    validate_docs(root, docs, files, rep)
    validate_todos(root, todos, docs, cfg, rep)
    check_supersession(adrs, rep)
    check_security_doc(root, rep)

    # Generate (4). Generated files' own front matter is constant, so the registry can
    # be built before they exist on disk.
    gen_files: dict[str, str] = {}
    gen_files["docs/adr/README.md"] = gen_adr_index(adrs)
    gen_files[TODO_INDEX] = gen_todo_index(todos)
    effective = {p: d for p, d in docs.items() if p not in gen_files}
    meta = _meta_of(effective)
    for rel, text in gen_files.items():
        meta[rel] = parse_front_matter(text, DOC_KEYS)[0]
    # docs/README.md lists itself, so seed its (constant) metadata first.
    meta["docs/README.md"] = {
        "doc_id": "docs-index",
        "status": "generated",
        "owns": "The list of every document in the repository",
    }
    gen_files["docs/README.md"] = gen_docs_index(meta)
    meta["docs/README.md"] = parse_front_matter(gen_files["docs/README.md"], DOC_KEYS)[
        0
    ]

    for rel, text in sorted(gen_files.items()):
        _sync_file(root, rel, text, write, rep, "generated file")
    for host, block_id in sorted(BLOCK_TARGETS.items()):
        path = root / host
        if not path.is_file():
            rep.fail(f"{host}: is missing (it hosts the generated '{block_id}' block)")
            continue
        text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        content = (
            gen_registry(meta) if block_id == "registry" else gen_doc_map(meta, host)
        )
        updated = apply_block(text, block_id, content)
        if updated is None:
            rep.fail(f"{host}: missing '<!-- docsync:begin {block_id} -->' markers")
        elif updated != text:
            if write:
                atomic_write(root, host, updated)
                rep.changed.append(host)
            else:
                rep.fail(f"{host}: block '{block_id}' is out of date (run sync)")

    # Re-read (5), then link, tracking and marker checks (6).
    if write and rep.changed:
        files = candidate_files(root, staged=False)
        docs = load_docs(root, files, excluded, Report())
    for rel, doc in docs.items():
        if doc.status == "generated" and rel not in gen_files:
            rep.fail(f"{rel}: status 'generated' but no generator produces it")
    for rel in files:
        if not rel.endswith(".md") or rel in excluded:
            continue
        text_or_none = _read_text(root, rel, Report())
        if text_or_none is None:
            continue
        check_links(root, rel, text_or_none, rep)
        check_markers(
            rel,
            text_or_none,
            {BLOCK_TARGETS[rel]} if rel in BLOCK_TARGETS else set(),
            rep,
        )
    check_draft_tracking(docs, todos, rep)

    # Staleness and ledger (7).
    rep.docs = {d.doc_id: d for d in docs.values()}
    reconcile_ledger(root, docs, adrs, todos, files, write, rep, today)
    return rep


# --------------------------------------------------------------------------- self-test


def lineno_of(node: ast.AST) -> int:
    return int(getattr(node, "lineno", 0))


def audit_source(source: str) -> list[str]:
    """Static safety checks on the engine's own source (stdlib only, no shell, no eval)."""
    findings: list[str] = []
    tree = ast.parse(source)
    sub_names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "subprocess":
            sub_names |= {a.asname or a.name for a in node.names}
    for node in ast.walk(tree):
        names: list[str] = []
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or ""] if node.level == 0 else ["<relative>"]
        for name in names:
            top = name.split(".")[0]
            if top in FORBIDDEN_IMPORTS:
                findings.append(f"line {lineno_of(node)}: forbidden import '{name}'")
            elif top not in ALLOWED_IMPORTS:
                findings.append(
                    f"line {lineno_of(node)}: import '{name}' is not allowed"
                )
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Name) and func.id in BANNED_CALLS:
            findings.append(f"line {lineno_of(node)}: call to {func.id}()")
        is_sub = (
            isinstance(func, ast.Attribute)
            and isinstance(func.value, ast.Name)
            and func.value.id == "subprocess"
        ) or (
            isinstance(func, ast.Name)
            and func.id in sub_names
            and func.id in SUBPROCESS_NAMES
        )
        if is_sub:
            shell = next((k for k in node.keywords if k.arg == "shell"), None)
            if not (
                shell is not None
                and isinstance(shell.value, ast.Constant)
                and shell.value.value is False
            ):
                findings.append(
                    f"line {lineno_of(node)}: subprocess call without shell=False"
                )
            first = node.args[0] if node.args else None
            if not (
                isinstance(first, ast.List)
                and first.elts
                and isinstance(first.elts[0], ast.Constant)
                and first.elts[0].value == "git"
            ):
                findings.append(
                    f"line {lineno_of(node)}: subprocess argument must be a list starting with 'git'"
                )
        if (
            isinstance(func, ast.Attribute)
            and isinstance(func.value, ast.Name)
            and func.value.id == "os"
            and (func.attr in OS_EXEC_NAMES or func.attr.startswith(("exec", "spawn")))
        ):
            findings.append(f"line {lineno_of(node)}: os.{func.attr}() is not allowed")
    return findings


# --------------------------------------------------------------------------- commands


def _emit(rep: Report, quiet: bool = False) -> int:
    for failure in rep.failures:
        print(failure, file=sys.stderr)
    if rep.failures:
        print(f"docsync: {len(rep.failures)} problem(s)", file=sys.stderr)
        return 1
    if not quiet:
        print(f"docsync: ok ({len(rep.docs)} docs, {rep.scanned} files scanned)")
    return 0


def cmd_status(root: Path) -> int:
    rep = run(write=False, root=root)
    ledger = load_ledger(root, Report())
    print("Docs:")
    for doc_id, doc in sorted(rep.docs.items()):
        row = ledger["docs"].get(doc_id, {})
        review = row.get("last_review", {})
        print(
            f"  {doc_id:<24} {doc.status:<13} "
            f"reviewed {review.get('date', '-')} by {review.get('by', '-')}"
        )
    print(f"Open STALE flags: {sum(len(v) for v in rep.stale.values())}")
    for doc_id, edges in sorted(rep.stale.items()):
        print(f"  {doc_id}: {', '.join(edges)}")
    counts = {s: 0 for s in TODO_STATUSES}
    for todo in rep.todos.values():
        counts[todo.status] = counts.get(todo.status, 0) + 1
    print("TODOs: " + ", ".join(f"{s} {n}" for s, n in counts.items()))
    today = datetime.date.fromisoformat(_today())
    print(f"TODO warnings (in flight, not updated for {STALE_TODO_DAYS}+ days):")
    warned = False
    for todo in sorted(rep.todos.values(), key=lambda t: t.todo_id):
        updated = str(todo.meta.get("updated", ""))
        if todo.status in IN_FLIGHT and ISO_DATE_RE.match(updated):
            age = (today - datetime.date.fromisoformat(updated)).days
            if age > STALE_TODO_DAYS:
                warned = True
                print(
                    f"  {todo.todo_id} {todo.status}, last updated {updated} ({age} days ago)"
                )
    if not warned:
        print("  none")
    print(f"Files scanned for secrets: {rep.scanned}; skipped: {len(rep.skipped)}")
    for item in rep.skipped:
        print(f"  skipped {item}")
    return 0


def cmd_review(
    root: Path, ids: list[str], all_docs: bool, yes: bool, by: str, note: str
) -> int:
    if all_docs and not yes:
        print("docsync: review --all needs --yes", file=sys.stderr)
        return 2
    if not by.strip():
        print("docsync: --by is required", file=sys.stderr)
        return 2
    if len(note.strip()) < 30:
        print("docsync: --note must be at least 30 characters", file=sys.stderr)
        return 2
    rep = run(write=True, root=root)
    targets = sorted(rep.edges) if all_docs else ids
    if not targets:
        print("docsync: name at least one doc_id", file=sys.stderr)
        return 2
    for doc_id in targets:
        if doc_id not in rep.edges:
            print(f"docsync: unknown or untracked doc_id '{doc_id}'", file=sys.stderr)
            return 2
        for edge in rep.stale.get(doc_id, []):
            name = edge.partition(":")[2]
            if name not in note:
                print(
                    f"docsync: {doc_id} is STALE against '{edge}'; the note must name "
                    f"'{name}' to show it was re-read",
                    file=sys.stderr,
                )
                return 2
    ledger = load_ledger(root, Report())
    stamp = _today()
    for doc_id in targets:
        row = ledger["docs"][doc_id]
        row["verified_against"] = dict(rep.edges[doc_id])
        row["reviewed_fingerprint"] = rep.docs[doc_id].fp
        row["last_review"] = {"date": stamp, "by": by.strip(), "note": note.strip()}
    ledger["updated"] = stamp
    atomic_write(root, LEDGER_PATH, dump_json(ledger))
    print(f"docsync: reviewed {', '.join(targets)}")
    return 0


def cmd_new_adr(root: Path, slug: str, title: str) -> int:
    if not SLUG_RE.match(slug) or len(slug) > MAX_SLUG:
        print(
            "docsync: slug must match ^[a-z0-9]+(-[a-z0-9]+)*$ (max 60)",
            file=sys.stderr,
        )
        return 2
    if not title.strip() or "\n" in title:
        print("docsync: --title must be one non-empty line", file=sys.stderr)
        return 2
    rep = Report()
    files = candidate_files(root, staged=False)
    ledger = load_ledger(root, rep)
    present = {m.group(1) for f in files if (m := ADR_FILE_RE.match(f))}
    numbers = [int(x) for x in set(ledger["adr_ids"]) | present] or [0]
    adr_id = f"{max(numbers) + 1:04d}"
    rel = f"docs/adr/{adr_id}-{slug}.md"
    scaffold = (
        f"# {adr_id} — {title.strip()}\n\n"
        "- Status: proposed\n"
        f"- Date: {_today()}\n"
        "- Roadmap step: none\n\n"
        "## Context\n\n_What problem forced a choice, and what constraints apply._\n\n"
        "## Decision\n\n_The choice, stated so a test or a reviewer can hold the code to it._\n\n"
        "## Alternatives considered\n\n| Option | Why not |\n| --- | --- |\n|  |  |\n\n"
        "## Security impact\n\n_Who can reach what, and which of S1 to S12 this touches._\n\n"
        "## Consequences\n\n_What gets easier, what gets harder (costs included), and what "
        "would make us revisit this._\n"
    )
    atomic_write(root, rel, scaffold)
    print(f"docsync: created {rel}")
    return _emit(run(write=True, root=root), quiet=True)


def cmd_new_todo(root: Path, slug: str, title: str, priority: str, roadmap: str) -> int:
    if not SLUG_RE.match(slug) or len(slug) > MAX_SLUG:
        print(
            "docsync: slug must match ^[a-z0-9]+(-[a-z0-9]+)*$ (max 60)",
            file=sys.stderr,
        )
        return 2
    for label, value in (("--title", title), ("--roadmap", roadmap)):
        if not value.strip() or "\n" in value or '"' in value:
            print(
                f"docsync: {label} must be one non-empty line without double quotes",
                file=sys.stderr,
            )
            return 2
    if priority not in PRIORITIES:
        print(f"docsync: --priority must be one of {PRIORITIES}", file=sys.stderr)
        return 2
    rep = Report()
    files = candidate_files(root, staged=False)
    ledger = load_ledger(root, rep)
    present = {m.group(1) for f in files if (m := TODO_FILE_RE.match(f))}
    numbers = [int(x[2:]) for x in set(ledger["todo_ids"]) | present] or [0]
    todo_id = f"T-{max(numbers) + 1:03d}"
    rel = f"docs/todo/{todo_id}-{slug}.md"
    road = "none" if roadmap.strip() == "none" else f'"{roadmap.strip()}"'
    scaffold = (
        "---\n"
        f"id: {todo_id}\n"
        f'title: "{title.strip()}"\n'
        "status: not_started\n"
        f"priority: {priority}\n"
        "produces: []\n"
        "blocked_by: []\n"
        f"updated: {_today()}\n"
        f"roadmap: {road}\n"
        "---\n\n"
        f"# {todo_id} — {title.strip()}\n\n"
        "## Goal\n\n_What becomes possible when this is done._\n\n"
        "## Definition of done\n\n"
        "- [ ] _A checkable condition._\n"
        "- [ ] Every path in `produces` exists and none is a `stub` or `draft`.\n"
        "- [ ] Every doc in `produces` has been re-read and reviewed.\n"
        "- [ ] `python3 scripts/docsync.py check` passes.\n\n"
        "## Notes\n"
    )
    atomic_write(root, rel, scaffold)
    print(f"docsync: created {rel}")
    return _emit(run(write=True, root=root), quiet=True)


def cmd_allowlist_hash(root: Path, target: str) -> int:
    """Local helper: print the allowlist hash for a finding, never in CI logs."""
    rel, _, line_no = target.rpartition(":")
    if not rel or not line_no.isdigit():
        print("docsync: use PATH:LINE", file=sys.stderr)
        return 2
    safe_join(root, rel)
    lines = (root / rel).read_text(encoding="utf-8", errors="replace").split("\n")
    index = int(line_no) - 1
    if not 0 <= index < len(lines):
        print("docsync: line out of range", file=sys.stderr)
        return 2
    found = False
    for name, rx in SECRET_PATTERNS:
        for match in re.finditer(rx, lines[index]):
            value = match.group(0)
            digest = hashlib.sha256(value.encode()).hexdigest()
            print(
                f"{digest}  {rel}  <reason of at least 10 chars>   # {name} {redact(value)}"
            )
            found = True
    if not found:
        print("docsync: no pattern matches that line", file=sys.stderr)
        return 2
    print("Only allowlist values that are NOT real credentials.", file=sys.stderr)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="docsync", description=__doc__.splitlines()[0]
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_sync = sub.add_parser("sync", help="regenerate files, register docs, then check")
    p_sync.add_argument("--quiet", action="store_true")
    p_check = sub.add_parser("check", help="verify without writing")
    p_check.add_argument("--staged", action="store_true")
    sub.add_parser("status", help="list docs, STALE flags and skipped files")
    p_review = sub.add_parser(
        "review", help="record a re-read (the only way to clear STALE)"
    )
    p_review.add_argument("doc_ids", nargs="*")
    p_review.add_argument("--all", action="store_true", dest="all_docs")
    p_review.add_argument("--yes", action="store_true")
    p_review.add_argument("--by", default="")
    p_review.add_argument("--note", default="")
    p_adr = sub.add_parser("new-adr", help="scaffold a proposed decision record")
    p_adr.add_argument("slug")
    p_adr.add_argument("--title", required=True)
    p_todo = sub.add_parser(
        "new-todo", help="scaffold a TODO with the next permanent id"
    )
    p_todo.add_argument("slug")
    p_todo.add_argument("--title", required=True)
    p_todo.add_argument("--priority", default="P2")
    p_todo.add_argument("--roadmap", default="none")
    sub.add_parser("self-test", help="audit this file's own source")
    p_hash = sub.add_parser(
        "allowlist-hash", help="print the allowlist hash for PATH:LINE"
    )
    p_hash.add_argument("target")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "self-test":
            findings = audit_source(Path(__file__).read_text(encoding="utf-8"))
            for item in findings:
                print(f"self-test: {item}", file=sys.stderr)
            print("docsync self-test: " + ("FAILED" if findings else "ok"))
            return 1 if findings else 0
        root = find_root()
        if args.command == "sync":
            return _emit(run(write=True, root=root), quiet=args.quiet)
        if args.command == "check":
            return _emit(run(write=False, staged=args.staged, root=root))
        if args.command == "status":
            return cmd_status(root)
        if args.command == "review":
            return cmd_review(
                root, args.doc_ids, args.all_docs, args.yes, args.by, args.note
            )
        if args.command == "new-adr":
            return cmd_new_adr(root, args.slug, args.title)
        if args.command == "new-todo":
            return cmd_new_todo(
                root, args.slug, args.title, args.priority, args.roadmap
            )
        if args.command == "allowlist-hash":
            return cmd_allowlist_hash(root, args.target)
    except DocsyncError as exc:
        print(f"docsync: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
