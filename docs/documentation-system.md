---
doc_id: documentation-system
title: "Keystone: documentation system specification"
status: authoritative
owns: The rules, file formats, checks and automation of the documentation engine
update_when: Any change to scripts/docsync.py, its hooks, its CI job, or its checks
depends_on: []
governs: [scripts/docsync.py, tests/unit/test_docsync.py, scripts/hooks/**, .github/workflows/**, .claude/settings.json]
---

# Keystone: documentation system specification

**Keystone**, spec version 1.0.0, adapted for POLARIS (see **Local amendments**
below, which win over the text that follows). Drop this file into a repository at
`docs/documentation-system.md` and tell Claude Code: **"Implement
docs/documentation-system.md (Keystone v1.0.0) at tier `lite`"** (or `full`).
This file is written so Claude Code can build the whole system from it.

**Precedence: security first.** Where any rule here conflicts with convenience,
the security rule wins. Every security control built from this spec must be
announced to the user when it is implemented and logged in `docs/security.md`
(§11.6).

---

## Local amendments (POLARIS)

POLARIS adopts the **Lite** tier. These amendments resolve conflicts between the
original spec and this repository's rules (`CLAUDE.md`, ADRs 0001 to 0005). Where an
amendment and the original text disagree, the amendment wins. The reasons are in
[ADR 0006](adr/0006-adopt-docsync.md), [ADR 0007](adr/0007-docsync-security-baseline.md) and
[ADR 0008](adr/0008-adopt-todo-tracking.md) (which replaces one decision in 0006).

1. **ADR numbers.** The spec's `0001-adopt-docsync` and `0002-security-baseline` are
   ADRs 0006 and 0007 here, because 0001 to 0005 already exist.
2. **One hooks path.** There is no `.githooks/` and no `install_hooks.py`. The docsync
   check runs from `scripts/hooks/pre-commit`, next to the S12 identity check and the
   roadmap check. The install step stays `git config core.hooksPath scripts/hooks`
   (`docs/process/session-loop.md`). The hook is committed as executable, and in cloud
   sessions a `SessionStart` hook in `.claude/settings.json` runs the install step (amendment
   15).
3. **No third-party actions.** CI fetches the commit with the built-in read-only token,
   as the other workflows do, instead of `actions/checkout` and `setup-python`. The
   `documentation` job is `.github/workflows/docs-check.yml`. The `code` job (section
   10.3) is not added: the repository has no installable dependencies yet, and the
   existing workflows already run the unit tests.
4. **Front-matter exclusions.** `.docsync.toml` may list `exclude` globs for files that
   must not carry front matter (the pull request template, the ADR template). Each
   glob must match a file, or the check fails.
5. **ADR format.** ADRs keep POLARIS's bullet format (`- Status:`, `- Date:`) and its
   five sections (Context, Decision, Alternatives considered, Security impact,
   Consequences), not YAML front matter. `- Supersedes: NNNN` lists what a record
   replaces. The generated index shows id, title, status and date; there is no
   `summary`. Only the `- Status:` line of an accepted ADR may change.
6. **One home for the controls log.** `docs/security/controls.md` is the controls log.
   `docs/security.md` holds the threat model, trust boundaries and secrets handling,
   links to `controls.md` under "Security controls log", and does not restate it.
7. **TODO protocol adopted** (ADR 0008), as section 7 describes, with these additions.
   The TODO front matter has one more required key, `roadmap`: `none`, or a heading of
   the reference plan (`docs/plan/roadmap.md`, set in `.docsync.toml`) written
   `Section` or `Section / Sub-section`. The check fails if the heading no longer
   exists. `docs/plan/roadmap.md` is reference only: its boxes are frozen.
   **Review gate:** a `done` TODO fails unless every produced Markdown doc has been
   reviewed at its current content (`reviewed_fingerprint` in the ledger equals the
   doc's fingerprint). `docsync status` prints a warning for any `in_progress`,
   `blocked` or `in_review` TODO not updated for 30 days; it is a report, never a
   failure, and `check` never reads the clock.
   `new-todo` also takes `--roadmap` (default `none`) and ids are `T-NNN` from the
   ledger's `todo_ids`, not from `next_ids`.
8. **Tests live in `tests/unit/test_docsync.py`**, so the existing CI test discovery
   runs them.
9. **Ledger shape.** `docs/.docsync-state.json` has `adr_ids` and `todo_ids` (every id
   ever seen, so ids are never reused and deletion is detected), `adrs` (accepted ADR to
   body fingerprint), and per doc a `reviewed_fingerprint` (the body fingerprint at the
   last real `review`, null until then) in place of `next_ids` and `todos`. `updated`
   changes only when a doc, ADR or TODO is registered or reviewed.
10. **`run` takes a repository root** (`run(write, staged, root, today)`), so tests can
    point it at a temporary repository.
11. **`allowlist-hash PATH:LINE`** prints the hash an allowlist entry needs. It is a
    local helper: `check` never prints a hash, because a hash of a weak secret can be
    brute-forced from a CI log.
12. **Unstaged check.** `check --staged` also fails on unstaged or untracked files
    under `docs/`, `CLAUDE.md`, `README.md` and the ledger.
13. **Claude Code hook exit codes** (verified against the current Claude Code docs).
    The `PostToolUse` sync hook ends in `|| exit 2`, not `|| echo ...`: a `PostToolUse`
    hook shows stderr to Claude only on exit 2, and exit 2 there cannot block the tool,
    which has already run. Absolute paths in permission rules need `//`
    (`Read(//etc/polaris/secrets/**)`); a single `/` means project-relative.
14. **Not implemented (Full tier):** anchor checks, `data/` schemas, `docs/workflows/`,
    branch-protection records. A `.docsync.toml` with `tier = "full"` is refused.
15. **Cloud sessions enable the Git hook** ([ADR 0020](adr/0020-cloud-commit-hook.md)). A
    cloud session starts from a fresh clone with `core.hooksPath` unset, so the pre-commit
    hook did not run. A `SessionStart` hook now sets it when `CLAUDE_CODE_REMOTE` is `true`,
    and only there. It cannot block a session: if it fails it prints a warning. Repository
    hooks do not run in sessions with several repositories, and there the install step is
    still needed by hand. Tested by `test_repo_hygiene.py::CloudCommitHookTest`.

---

## 0. Principles

> Documentation rots because nothing fails when it does. This system makes it fail.

1. **A change is finished when every document it touched is true again.** The
   code edit, the doc edit, the regenerated files and the ledger land in one commit.
2. **Every fact has exactly one home.** Elsewhere you link to it; you never
   restate it. The copy is what rots.
3. **An honest gap beats a confident lie.** If a doc cannot be made true now,
   mark it `draft`/`stub`, write down what is unknown, and open a TODO.
4. **A check with nothing to check is a failure.** Zero files scanned, a glob
   matching nothing, or a marker with no generator are all errors, because
   an empty check looks the same as a clean one.

Three ways docs rot, three defences:

| Failure | Example | Defence |
|---|---|---|
| Structural drift | index lists a deleted file | generate every index from the files themselves |
| Derived drift | a table disagrees with the data | one source of truth, generate the view |
| Semantic drift | code or a rule changed; docs still describe the old one | fingerprinted doc→doc and doc→code edges, cleared only by a recorded review |

The first two are fixed mechanically. The third cannot be automated, so the
engine makes the obligation impossible to miss and records who discharged it.

---

## 1. Tiers

The tier is set in `.docsync.toml` at the repo root:

```toml
tier = "lite"   # "lite" | "full"
```

**Lite** is for small projects. It is not "insecure mode": every security
check in §11 runs in both tiers.

**Full** is for anything long-lived, multi-component, handling user data or
credentials, or deployed. Upgrade by changing the value and running `sync`; the
new failures are the upgrade to-do list.

| Feature | Lite | Full |
|---|---|---|
| Front matter on every Markdown file, strict keys | ✓ | ✓ |
| Generated indexes and registry blocks | ✓ | ✓ |
| Relative link check (file exists) | ✓ | ✓ |
| Anchor check (`file.md#heading` resolves) | | ✓ |
| Staleness: doc→doc (`depends_on`) | ✓ | ✓ |
| Staleness: doc→code (`governs`) | optional | ✓, required on `security.md` |
| Review ledger with required notes | ✓ | ✓ |
| TODO protocol (Goal + Definition of done) | ✓ | ✓ |
| ADRs: one per file, generated index, immutability | ✓ | ✓ |
| `docs/security.md` with required sections | ✓ | ✓ |
| All security checks (§11) | ✓ | ✓ |
| Engine unit tests in CI | ✓ | ✓ |
| `docs/workflows/` numbered procedures | | ✓ |
| `data/*.json` + schema validation | | ✓ |
| Change-trigger matrix in `CLAUDE.md` | short form | full form, every source directory covered |
| Separate code-quality CI job (frozen lockfile, lint, types, tests, dependency audit) | if code exists | ✓ |
| Branch protection documented in `security.md` | | ✓ |

---

## 2. Repository layout

```
.docsync.toml                  # tier and engine config
CLAUDE.md                      # rules + generated registry blocks
README.md                      # pitch + generated doc map block
docs/
  README.md                    # GENERATED index of every doc
  documentation-system.md      # this spec
  security.md                  # threat model + security controls log
  .docsync-state.json          # review ledger (VERSION CONTROLLED)
  .secret-allowlist            # reviewed false positives (may be empty)
  adr/
    README.md                  # GENERATED ADR index
    0001-adopt-docsync.md
  todo/
    README.md                  # GENERATED rollup
    T-001-<slug>.md
  workflows/                   # Full only
    README.md                  # GENERATED index
    W-01-<slug>.md
data/                          # Full only
  *.json
  schema/*.schema.json
scripts/
  docsync.py                   # the engine: ONE FILE, STDLIB ONLY
  test_docsync.py              # unittest suite for the engine
  install_hooks.py             # sets core.hooksPath
.githooks/pre-commit
.claude/settings.json
.github/workflows/ci.yml
```

---

## 3. Commands

```bash
python3 scripts/docsync.py sync
```

Run `sync` after every change to Markdown, `data/`, `docs/todo/`, `docs/adr/`,
or any path a doc `governs`.

| Command | Behaviour |
|---|---|
| `sync` | Regenerate every generated file and block. Register new docs. Write the ledger. Then run every check. Exit 1 if anything still fails. **Never clears a STALE flag.** |
| `check` | Same traversal with `write=False`. Writes nothing; any would-be write is a failure. Used by CI. |
| `check --staged` | `check`, plus: secret-scan the **staged** blob contents rather than the working tree, and fail if any file under `docs/`, `CLAUDE.md`, `README.md` or the ledger has unstaged changes (so what was checked is what gets committed). Used by the pre-commit hook. |
| `status` | List docs (status, last review date/by), open STALE flags, TODO counts, and files skipped by the secret scan. |
| `review <doc_id>... --by <who> --note "<text>"` | Record that each doc was re-read against its current dependencies. **The only command that clears STALE.** See §6.4. |
| `review --all --yes --by <who> --note "<text>"` | Refused without `--yes`. Only for changes known not to affect meaning, such as a typo fix or a reflow. |
| `new-todo <slug> --title "..." --priority P0..P3` | Scaffold a TODO with the next id, then sync. |
| `new-adr <slug> --title "..."` | Scaffold an ADR with the next id and status `proposed`, then sync. |
| `self-test` | Run the engine's static safety checks on its own source (§11.4). |

Exit codes: 0 = clean, 1 = check failures, 2 = usage error or refused command.

---

## 4. Front matter

Every Markdown file in the repo (except files inside directories ignored by git)
starts with front matter. A file without it fails.

### 4.1 Parser: a deliberate YAML subset

Implement it by hand. No YAML library.

- The file starts with `---\n`; the block ends at the first line that is exactly `---`.
- One `key: value` per line. Blank lines and lines starting with `#` are skipped.
  A line with no colon is an error.
- `[a, b, c]` is an inline list; `[]` is an empty list. Items are trimmed; quotes are stripped.
- `"x"` and `'x'` are strings with quotes stripped. `true`/`false` are booleans.
  Empty, `null` and `~` are null.
- **All other values are strings.** Never coerce to numbers, so `id: 007` keeps its padding.
- **Unknown keys are an error.** This catches typos like `depend_on`, which would
  otherwise silently opt a doc out of staleness tracking.
- Keys may appear once. Values may not span lines.

### 4.2 Doc shape

Applies to `CLAUDE.md`, `README.md`, and every `.md` file that is not a TODO or an ADR.

```yaml
---
doc_id: security
title: Security
status: authoritative
owns: Threat model, trust boundaries, secrets handling, and the log of security controls
update_when: Any change to auth, input handling, secrets, dependencies, CI, or hooks
depends_on: [architecture]
governs: [src/auth/**, src/api/middleware.py, .github/workflows/**]
---
```

| Key | Required | Rule |
|---|---|---|
| `doc_id` | yes | `^[a-z0-9]+(-[a-z0-9]+)*$`, unique repo-wide. Renaming it is a breaking change. |
| `title` | yes | Non-empty. |
| `status` | yes | `authoritative` \| `draft` \| `stub` \| `generated` |
| `owns` | yes | One line naming the facts this doc is the only home for. **If you cannot write it, the doc should not exist.** |
| `update_when` | yes | One line naming the trigger that obliges an edit. |
| `depends_on` | yes | List of doc_ids, explicitly `[]` if none. It may never name a `generated` doc (depend on that doc's source instead). |
| `governs` | Lite: no. Full: yes on `security.md`. | List of repo-relative globs (§6.2). Each must match at least one tracked file. |
| `generated_by` | iff `status: generated` | Path of the generator, normally `scripts/docsync.py`. |

Status meanings:

- `authoritative`: may be relied on as fact.
- `draft`: must be listed in some TODO's `produces`.
- `stub`: must be listed in some TODO's `produces`; do not rely on it.
- `generated`: never hand-edit; `generated_by` is required.

### 4.3 TODO shape

File name: `docs/todo/T-NNN-<slug>.md`.

```yaml
---
id: T-014
title: Rate-limit the login endpoint
status: not_started
priority: P1
produces: [docs/security.md]
blocked_by: []
updated: 2026-09-17
---
```

- `status`: `not_started` \| `in_progress` \| `blocked` \| `in_review` \| `done` \| `dropped`
- `priority`: `P0` (drop everything) through `P3` (someday).
- The body must contain `## Goal` and `## Definition of done`.
- A `dropped` item must also contain `## Why dropped`.

### 4.4 ADR shape

File name: `docs/adr/NNNN-<slug>.md`.

```yaml
---
adr_id: "0007"
title: Store sessions server-side, not in JWTs
status: accepted
date: 2026-09-17
summary: Sessions are opaque ids backed by a server store; JWTs are not used for sessions
supersedes: []
superseded_by: []
---
```

- `status`: `proposed` \| `accepted` \| `superseded`
- The body must contain `## Context`, `## Decision`, `## Consequences` and
  `## Alternatives rejected`.
- `summary` feeds the generated index. This replaces a hand-maintained index.

---

## 5. Generated content

**Whole files** carry this banner right after the front matter:

```
<!-- GENERATED FILE — DO NOT EDIT. Regenerate: python3 scripts/docsync.py sync
     Source of truth: <source> -->
```

**Blocks inside hand-written files** sit between markers; everything between
them is replaced on each sync:

```
<!-- docsync:begin registry -->
<!-- docsync:end registry -->
```

- The marker id matches `[a-z0-9._-]+`.
- A marker with no generator, a generator whose marker is missing, or an
  unclosed or nested marker is an **error**.

Minimum generators (both tiers):

| Artifact | Source |
|---|---|
| `docs/README.md` | front matter of every doc |
| `docs/todo/README.md` | every TODO: status counts, then a table sorted by priority, then id |
| `docs/adr/README.md` | every ADR: id, title, status, summary, supersession links |
| `CLAUDE.md` block `registry` | every doc: path, doc_id, status, owns, update_when, governs |
| `README.md` block `doc-map` | authoritative docs, ordered by doc_id |
| `docs/workflows/README.md` (Full) | every workflow doc |

These properties are non-negotiable:

1. **Idempotence.** A second `sync` changes nothing. `check` regenerates in
   memory and byte-compares, and any difference fails with "run sync".
2. **Generators never read the clock or the network.** A generated date must
   come from a source (for example, the newest `updated` among TODOs). Only
   `review`, `new-todo`, `new-adr` and first-time registration may call
   `date.today()`, because those record an action someone just took.
3. **Deterministic output.** Sort everything explicitly. Write files with `\n`
   line endings and exactly one trailing newline. Write JSON with
   `sort_keys=True, indent=2, ensure_ascii=False`.

`CLAUDE.md` does **not** get hand-written paragraphs per file. The generated
registry already carries `owns` and `update_when`, and restating them would
break the one-home rule.

---

## 6. Staleness engine

### 6.1 Doc fingerprint

This is a SHA-256 over the authored body only. Front matter, trailing whitespace
and generated blocks are excluded, so status edits and regeneration never flag
dependents.

```python
GENERATED_BLOCK_RE = re.compile(
    r"<!-- docsync:begin ([a-z0-9._-]+) -->\n.*?<!-- docsync:end \1 -->", re.S
)


def fingerprint(body: str) -> str:
    stripped = GENERATED_BLOCK_RE.sub("", body)
    norm = "\n".join(line.rstrip() for line in stripped.strip().splitlines())
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]
```

### 6.2 Code fingerprint (`governs`)

This is how code changes flag docs. It replaces the purely manual doc-to-code
half of the change-trigger matrix.

**Candidate files** come from
`git -c core.fsmonitor=false ls-files -z --cached --others --exclude-standard`:
tracked files plus new files that are not ignored. Ignored files, such as `.env`,
are never read or hashed.

**Glob syntax** (no `fnmatch`, since its `*` crosses `/`):

```python
def glob_to_regex(pattern: str) -> re.Pattern[str]:
    if pattern.startswith("/") or ".." in pattern.split("/"):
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
    return re.compile("".join(out))  # use .fullmatch()
```

**The fingerprint of a glob** is the SHA-256 (first 16 hex chars) over the
sorted matched paths, where each path contributes `path + "\0" + sha256(bytes) + "\n"`.
Symlinks are **not followed**: hash the link text from `os.readlink`, not the target.

- A glob that matches nothing is an error.
- A governed path change flags **the doc that governs it** as STALE.
- Keep globs narrow. A doc that governs `**` is flagged by every commit and
  will be rubber-stamped, which defeats it.

### 6.3 The review ledger: `docs/.docsync-state.json`

This file is a **ledger, not a cache**. It is committed, and its diff is the
attestation record.

```json
{
  "version": 2,
  "updated": "2026-09-17",
  "next_ids": { "todo": 15, "adr": 8 },
  "todos": ["T-001", "T-002"],
  "adrs": { "0001": "a91b0c33de77f204" },
  "docs": {
    "security": {
      "path": "docs/security.md",
      "fingerprint": "3f1c9a27b4e0d5aa",
      "verified_against": {
        "doc:architecture": "9a71c2d0e4b85f13",
        "path:src/auth/**": "0f3c88a1b2d4e6f7"
      },
      "last_review": {
        "date": "2026-09-17",
        "by": "claude-code",
        "note": "Re-read against src/auth/** after adding lockout; updated Trust boundaries §2"
      }
    }
  }
}
```

- `verified_against` holds the dependency fingerprints **as of the last review**.
- `updated` moves only when anything else in the file changed.
- `next_ids` and the `todos`/`adrs` registries make ids permanent (§7, §8).
- `adrs` maps each **accepted** ADR to its body fingerprint (§8).
- If the ledger has a merge conflict, never hand-merge fingerprints. Take one
  side, run `sync`, then re-review whatever is flagged.

### 6.4 Operations

```
check (write=False):
  for each doc, for each edge (doc:<id> and path:<glob>):
      recorded != current  -> STALE failure
  a doc with no ledger row -> failure ("run sync")
  a ledger row for a missing doc -> failure

sync (write=True):
  new doc -> register with current fingerprints and
             last_review = {today, "bootstrap", "registered on creation"}
  existing doc -> update path and own fingerprint;
                  verified_against[edge] = RECORDED value if present, else current
                  (this is why sync cannot clear a flag);
                  drop edges no longer declared
  deleted doc -> drop its row
  then report every STALE found

review <doc_id> --by --note:
  refuse unless every rule below holds
  verified_against := all current edge fingerprints
  last_review      := {today, by, note}
```

**Rules for `review`, enforced mechanically:**

1. `--by` is required and non-empty. Claude Code always uses `--by claude-code`;
   a human uses their name.
2. `--note` is at least 30 characters after trimming.
3. If the doc is currently STALE, the note must contain the name of **every**
   stale edge: the doc_id for doc edges, the literal glob for path edges. This
   forces the reviewer to acknowledge each dependency individually.
4. `review` on a doc that is not stale still works, but it must name why.

The STALE message names the remedy:

```
STALE: docs/security.md was last reviewed against an older 'path:src/auth/**'.
Re-read it against the current files, fix it if it disagrees, then run:
  python3 scripts/docsync.py review security --by <who> --note "<what you checked, naming src/auth/**>"
If you cannot tell whether it is still true: set status: draft, write the
uncertainty into the doc, open a TODO. Do NOT review.
```

### 6.5 Resolving a STALE flag

1. Read the doc against the changed dependency. `git diff` on that dependency helps.
2. If it **disagrees**, fix it, run `sync`, then `review` with a note saying what changed.
3. If it is **still correct**, `review` with a note saying what you checked.
4. If you **cannot tell**, do not review. Set `draft`, write down the unknown,
   and open a TODO. This is the honest way out when a Stop hook is blocking you.

---

## 7. TODO protocol

- **Create items with `new-todo`.** The id is `next_ids.todo`, zero-padded to 3.
  It is never reused and never renumbered.
- **Deleting a TODO file is a failure.** The id stays in `ledger.todos`. A bad
  idea becomes `dropped` with `## Why dropped`, because deletion loses the reasoning.
- **Set `in_progress` and `updated` when you start**, not when you finish.
- **Durable knowledge** goes into the doc that owns it or into an ADR, not into TODO notes.
- **Reference items by id** in commits and docs (`T-014`), never by title.

Scaffold written by `new-todo`:

```markdown
---
id: T-015
title: <title>
status: not_started
priority: P2
produces: []
blocked_by: []
updated: <today>
---

# T-015 — <title>

## Goal

_What becomes possible when this is done._

## Definition of done

- [ ] _A checkable condition._
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes
```

Invariants:

- `done` requires every `produces` path to exist and none to be `stub` or `draft`.
- `blocked` requires a non-empty `blocked_by` in which every id resolves.
- Every `stub` or `draft` doc appears in some non-`dropped` TODO's `produces`.

---

## 8. ADR protocol

**When to write one:** any choice that would be expensive to reverse. That
includes a language, a dependency, a data format, a schema shape, a **trust
boundary or security control**, and a rule that resolves an ambiguity. If a
code comment would need to explain "why not the obvious alternative", write an
ADR and cite it (`# see ADR-0007`).

- **Create with `new-adr`**, which starts at `proposed`. Nothing may cite a
  `proposed` ADR as settled.
- **Promote to `accepted`** in the same commit that implements it. On `sync`,
  its body fingerprint is recorded in `ledger.adrs`.
- **Accepted ADRs are immutable.** If the body fingerprint changes, the check
  fails. Only `status` and `superseded_by` may change.
- **To reverse a decision**, write a new ADR with `supersedes: ["0007"]`. The
  old ADR gets `status: superseded` and `superseded_by: ["0012"]`. The check
  verifies the links are symmetric, and the new ADR's `## Context` must say
  **which part of the old decision still stands**.
- **Deleting an ADR file is a failure.**
- **Write the Decision so it can be checked:** as something a test or a
  reviewer can hold the code against.
- **Consequences must include the costs.** A list of only benefits is
  advertising, not a record.
- **Update the doc that owns the consequence** in the same commit as the ADR.

Required first ADRs:

- `0001-adopt-docsync`: documentation is ground truth, and staleness is a build failure.
- `0002-security-baseline`: the controls in §11, stated so each can be checked.

---

## 9. Check list

Every item fails the run. **L** means Lite, **F** means Full; unmarked items
run in both tiers.

**Structure**

1. A Markdown file lacks front matter, has an unknown or duplicate key, or is missing a required key.
2. A value is outside its vocabulary, or an id or slug has the wrong format.
3. A duplicate `doc_id`, TODO `id` or `adr_id`.
4. A TODO or ADR filename does not start with its id.
5. `depends_on` names an unknown doc or a `generated` doc.
6. A relative link points at a missing path, or at a path outside the repo.
7. **F:** A link anchor (`#heading`) does not resolve. Use GitHub-style heading
   slugs: lowercase; remove characters other than letters, digits, spaces and
   hyphens; turn spaces into hyphens; add `-1`, `-2` for duplicate headings.
8. A generated file or block is out of date, or a marker/generator mismatch exists.

**Staleness**

9. A doc or path edge changed since the last review.
10. A `governs` glob matches nothing, or is unsafe.
11. A ledger row has no matching doc, or a doc has no ledger row.

**Work tracking**

12. A TODO is missing a required section.
13. `done` or `blocked` invariants are violated (§7).
14. A `stub` or `draft` doc is untracked.
15. A registered TODO or ADR file was deleted.
16. An accepted ADR's body changed, or supersession links are asymmetric.

**Security** (§11)

17. Secret-scan hit not covered by the allowlist, or zero files scanned.
18. A stale allowlist entry that matches nothing.
19. A tracked env file other than `*.env.example` or `.env.example`.
20. A workflow action not pinned to a 40-character commit SHA; a workflow with
    no top-level `permissions:`; or any use of `pull_request_target`.
21. `docs/security.md` is missing a required section.
22. **F:** `docs/security.md` has an empty `governs`.
23. Engine `self-test` failure.

**Data (F)**

24. A `data/*.json` file is invalid, has no schema, or violates its schema. The
    validator supports a subset of JSON Schema: `type`, `required`, `properties`,
    `items`, `enum`, `additionalProperties`. Schemas outside that subset are errors.

---

## 10. Automation wiring

### 10.1 Git pre-commit hook: `.githooks/pre-commit`

```sh
#!/bin/sh
# Refuses the commit if documentation or secrets checks fail.
# Installed by: python3 scripts/install_hooks.py
set -eu
command -v python3 >/dev/null 2>&1 || {
  echo "pre-commit: python3 not found; refusing to commit unverified." >&2; exit 1; }
repo_root=$(git rev-parse --show-toplevel)
if ! python3 "$repo_root/scripts/docsync.py" check --staged; then
  cat >&2 <<'MSG'

Commit refused.
  * Generated file out of date?  python3 scripts/docsync.py sync
  * STALE?  Re-read the doc, fix it, then review with --by and --note.
            If you cannot tell whether it is true: draft + TODO, not review.
  * Secret found?  Remove it from the file AND rotate the credential.
            A committed secret must be treated as leaked even if never pushed.
Never bypass with --no-verify.
MSG
  exit 1
fi
```

`scripts/install_hooks.py` runs `git config core.hooksPath .githooks` and marks
the hook executable. It must never copy the hook into `.git/hooks`, because
hooks there are invisible to review. With `--status`, it reports the current
state without changing anything.

### 10.2 Claude Code: `.claude/settings.json`

```json
{
  "permissions": {
    "deny": [
      "Edit(docs/.docsync-state.json)",
      "Write(docs/.docsync-state.json)",
      "Read(.env)",
      "Read(.env.*)",
      "Bash(git commit --no-verify:*)",
      "Bash(git push --force:*)"
    ]
  },
  "hooks": {
    "PostToolUse": [
      { "matcher": "Write|Edit|MultiEdit|NotebookEdit",
        "hooks": [{ "type": "command",
          "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/docsync.py\" sync --quiet || echo 'docsync: sync reported problems (see check output)' >&2",
          "timeout": 60 }] }
    ],
    "Stop": [
      { "hooks": [{ "type": "command",
          "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/docsync.py\" check || exit 2",
          "timeout": 60 }] }
    ]
  }
}
```

- `sync` runs after every edit and never blocks, but failures stay visible
  (unlike hiding errors with `2>/dev/null || true`). `check` runs at the end of the turn and
  blocks. The ledger can only change through `sync` and `review`, never by direct edit.
- **At bootstrap, verify the permission and hook syntax against the current
  Claude Code documentation**, since this format evolves.
- `Read(.env)` denial is defence in depth, not a guarantee.

### 10.3 CI: `.github/workflows/ci.yml`

```yaml
name: CI
on:
  push: { branches: [main] }
  pull_request:
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  documentation:            # NOTHING INSTALLED: proves the engine is stdlib-only
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<40-char-sha>        # vX.Y.Z
        with: { persist-credentials: false }
      - uses: actions/setup-python@<40-char-sha>    # vX.Y.Z
        with: { python-version: "3.11" }
      - run: python3 scripts/docsync.py self-test
      - run: python3 -m unittest scripts/test_docsync.py
      - run: python3 scripts/docsync.py check

  code:                     # Full tier, or Lite when there is code
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<40-char-sha>        # vX.Y.Z
        with: { persist-credentials: false }
      - uses: astral-sh/setup-uv@<40-char-sha>      # vX.Y.Z
      - run: uv sync --frozen          # lockfile must match manifest; never silently updated
      - run: uv run ruff format --check .
      - run: uv run ruff check .
      - run: uv run mypy src
      - run: uv run pytest
      - run: uv run pip-audit          # pip-audit pinned in the locked dev dependencies
```

- **Resolve each SHA at bootstrap** with
  `git ls-remote https://github.com/<owner>/<action> refs/tags/<tag>` and
  record the tag in the trailing comment. Use `refs/tags/<tag>^{}` for annotated tags.
- The `code` job above is the Python example. For other languages, use the
  equivalent frozen install, format check, lint, types, tests and audit.
- **A red run is fixed, never bypassed.** Never turn it green by weakening what
  it runs: no skipped tests, no loosened lint rules, no review without reading.

### 10.4 Branch protection (Full, documented in `security.md`)

On `main`: require the `documentation` and `code` checks to pass, block force
pushes and deletion, and require changes to arrive via pull request.

The engine cannot verify these settings offline, so `security.md` records them
and the date they were confirmed. On a free private repo where they are not
available, say so in writing, and name the owner as the gate.

---

## 11. Security requirements

### 11.1 Secret scanning (both tiers)

**What gets scanned:** every file from the `git ls-files` set in §6.2, with
`--staged` reading index blobs instead of the working tree.

- Binary files are skipped and listed in `status`. A file counts as binary if
  its first 8 KB contain a NUL byte.
- **Zero files scanned is a failure.**

**Built-in patterns** (extendable via `[secrets] extra_patterns` in `.docsync.toml`):

| Name | Regex |
|---|---|
| private-key | `-----BEGIN [A-Z ]*PRIVATE KEY-----` |
| aws-access-key | `\b(AKIA\|ASIA)[0-9A-Z]{16}\b` |
| github-token | `\b(ghp\|gho\|ghu\|ghs\|ghr)_[A-Za-z0-9]{36,}\b\|\bgithub_pat_[A-Za-z0-9_]{50,}\b` |
| anthropic-key | `\bsk-ant-[A-Za-z0-9_-]{20,}` |
| openai-key | `\bsk-(proj-)?[A-Za-z0-9_-]{20,}` |
| slack-token | `\bxox[abprs]-[A-Za-z0-9-]{10,}` |
| stripe-live | `\b(sk\|rk)_live_[A-Za-z0-9]{16,}` |
| jwt | `\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}` |
| assigned-secret | `(?i)\b(secret\|token\|passw(or)?d\|api[_-]?key\|client[_-]?secret)\b\s*[:=]\s*["']?([A-Za-z0-9/+_.=-]{16,})` |

**Output must never print the secret.** Report `path:line`, the pattern name,
and a redaction (first 4 characters, then `…[N chars]`). CI logs are often
readable by more people than the repo is.

**False positives** go in `docs/.secret-allowlist`, one per line:
`<sha256 of the matched value>  <path>  <reason of at least 10 chars>`.

- Entries are keyed by value **and** path, so an allowlist can never exempt a
  whole file.
- Entries that no longer match anything fail the check.
- **Only allowlist values that are not real credentials**, such as test
  fixtures. A hash of a weak real secret can be brute-forced.

**Env files:** a tracked file named `.env` or `.env.*` fails unless it ends
in `.example`. `.gitignore` must contain `.env` and `.env.*` with
`!.env.example`, and the check verifies these lines exist.

**If the scan finds a real secret:** remove it, rotate the credential, and log
the incident in `security.md`. Removing it from history does not un-leak it.

### 11.2 Path and input safety

Every path taken from front matter (`produces`, links, `governs`, `generated_by`)
and every CLI slug is untrusted input.

- **Slugs** must match `^[a-z0-9]+(-[a-z0-9]+)*$` and be at most 60 characters.
- **Paths** are rejected if absolute, containing a `..` segment, or containing
  NUL. After joining to the repo root, `Path.resolve()` must still be
  `relative_to(repo_root)`; otherwise it is an error.
- **Directory walks** use `os.walk(followlinks=False)` and skip `.git/`.
  The engine never reads files outside the repo.
- **Writes** go only to generated targets, scaffolded files and the ledger. Write
  to a temp file in the same directory, then `os.replace` it, so a crash never
  leaves a half-written file.

### 11.3 Subprocess safety

- **Only `git` is ever executed**, via `subprocess.run([...], shell=False, check=False)`
  with list arguments. Always pass `-c core.fsmonitor=false`, so a hostile repo
  config cannot make the engine run arbitrary commands.
- Pass `env` with `GIT_TERMINAL_PROMPT=0`, and set a timeout.

### 11.4 `self-test`: the engine audits its own source

Parse `scripts/docsync.py` with `ast` and fail if any of these hold:

- **An import outside the allowlist.** Allowed: `argparse`, `ast`, `dataclasses`,
  `datetime`, `hashlib`, `json`, `os`, `pathlib`, `re`, `subprocess`, `sys`,
  `tempfile`, `textwrap`, `tomllib`, `typing`, `__future__`.
- **An import of a network, serialization or FFI module**, such as `socket`,
  `ssl`, `urllib`, `http`, `pickle`, `marshal`, `shelve`, `ctypes` or `importlib`.
- **A call to `eval`, `exec`, `compile` or `__import__`.**
- **An unsafe subprocess call:** any call whose `shell=` is not the literal
  `False`, or whose first argument is not a list literal starting with `"git"`.

This makes "stdlib-only, no network, no shell" a checked property, not a
promise. The nothing-installed CI job is the second proof.

### 11.5 Python and parsing

- **Python 3.11 or newer** (needed for `tomllib`). The engine exits with a
  clear message on older versions.
- **JSON only**, parsed with `json.loads`. Never `pickle`, `eval` or YAML libraries.

### 11.6 `docs/security.md`: required sections (both tiers)

- `## Threat model`: what is worth protecting, from whom, and what is out of scope.
- `## Trust boundaries`: where untrusted input enters, and where privilege changes.
- `## Secrets handling`: where secrets live, how they reach the app, and how
  they are rotated.
- `## Security controls log`: one dated entry per control added, changed or
  removed, each naming the ADR or commit that introduced it. **Every security
  step taken while building is recorded here.** Bootstrapping this system
  produces the first entries: stdlib-only engine, secret scan, SHA-pinned
  actions, least-privilege CI, hooks path, and Claude Code deny rules.

---

## 12. `CLAUDE.md`: required content

1. **Prime directive:** security first; docs are ground truth; a stale doc is a defect.
2. **The one command**, and when to run it.
3. **The change loop** (below).
4. **Hard rules** (below).
5. **The change-trigger matrix** (below).
6. **The generated `registry` block.**

**Change loop**

- Before starting: run `status` and `check`. Fix an already-failing tree first.
  Read the doc that owns the thing you will change. If nothing owns it, stop and
  decide its home in an ADR.
- While working: change sources of truth, never generated views. A resolved
  ambiguity is an ADR. A new security control gets an entry in the controls log.
- Before calling it done: `sync`, resolve every STALE (§6.5), update the TODO,
  run the code checks, make sure `check` exits 0, then commit code, docs,
  generated files and the ledger together.
- **Tell the user every security-relevant step taken during the task.**

**Hard rules**

1. Never edit a generated file or block. Edit its source.
2. Never run `review` on a doc you have not just re-read. The note must say what you checked.
3. When unsure whether a doc is true: set it to `draft` and open a TODO. Never review.
4. Never leave a `stub` or `draft` doc untracked.
5. Never restate a fact that has a home. Link to it.
6. Never delete a TODO or ADR. Drop or supersede it.
7. Never edit an accepted ADR's body.
8. Never commit a secret, bypass hooks, or weaken CI to turn it green.
9. Never add a dependency, action, or permission without an ADR and a controls-log entry.
10. Never mark a TODO `done` while something it produces is a stub or draft.

**Change-trigger matrix: starting rows**

| If you change… | You must also update… | Why |
|---|---|---|
| auth, sessions, input validation, crypto | `docs/security.md` (governed) + tests + controls log | security facts rot silently |
| a dependency, lockfile, or CI action | ADR + controls log; SHA-pin any action | supply-chain surface |
| an env var | `.env.example` + the doc that owns configuration | the example is the contract |
| a public interface | the doc that owns it + its tests | the doc is the contract |
| a tunable number (Full) | `data/*.json` only, then `sync` | one home for numbers |
| a procedure you followed (Full) | its `docs/workflows/W-NN` doc | the next run should not rediscover it |
| the engine, hooks, or CI | this spec, in the same commit (§13) | a checker whose docs drift is the worst drift |
| work status | the `T-NNN` file, never the rollup | the rollup is generated |

> If a change fits no row, either it is trivial or the matrix is incomplete.
> **Assume the matrix is incomplete first, and add a row.**

---

## 13. Engine implementation requirements

**Structure.** One file, `scripts/docsync.py`, containing:

- a front-matter parser;
- a repo loader that goes through the path-safety layer;
- generators, each returning a string;
- `apply_block` and `apply_whole_file`, both taking a `write` flag;
- the checks, each appending to a `Report`;
- the ledger;
- the CLI.

`run(write: bool, staged: bool) -> Report` is importable, so tests can call it
without the CLI.

**Order inside `run`:**

1. Load and validate front matter.
2. Assign nothing silently. Ids come only from `new-todo` and `new-adr`.
3. Run source checks: secrets, env files, workflows, data schemas.
4. Generate every file and block.
5. If writing, re-read the files, because generation changed them.
6. Run link, anchor, TODO, ADR and stub-tracking checks.
7. Run staleness checks, then write the ledger.

**Required tests** in `scripts/test_docsync.py`, using stdlib `unittest` and
temporary git repos:

- **Idempotence.** Two `sync` runs; the second changes nothing.
- **No clock dependence.** Patch `date.today()` to 2031 and confirm `check`
  still passes on an unchanged repo.
- **sync never clears STALE; review does.** Also: a review note that fails to
  name a stale edge is refused.
- **governs edges.** A governed file change flags the doc; a glob matching
  nothing fails.
- **Path safety.** `..`, absolute paths, symlinks escaping the repo, and bad
  slugs are all rejected.
- **Secret scanning.**
  - Each built-in pattern is detected.
  - Output never contains the full secret.
  - Allowlist entries are value-and-path scoped.
  - Zero scanned files fails.
  - `--staged` scans index content, not the working tree.
- **Deletion and immutability.** A deleted TODO or ADR fails; an accepted ADR
  body edit fails.
- **Workflow checks.** Unpinned actions, a missing `permissions:`, and
  `pull_request_target` are each detected.
- **self-test.** It catches an injected `import socket` and a
  `subprocess.run(..., shell=True)`.

**Changing the engine** (strictest procedure):

1. Snapshot every generated artifact.
2. Make the change.
3. Run `sync` twice.
4. Run the unit tests and `self-test`.
5. Diff the artifacts against the snapshot. For a change meant to alter
   nothing, zero differences is the only correct result.
6. Update this spec in the same commit.

---

## 14. Bootstrap procedure for Claude Code

Announce each security step to the user as you take it.

1. **Ask the user for the tier** if it was not given. Write `.docsync.toml`.
2. **Create the layout** (§2) and `scripts/docsync.py` exactly as specified.
   Write `scripts/test_docsync.py` first, and make the tests pass.
3. **Run `self-test`** and report the result.
4. **Existing repo:** add front matter to every `.md` file.
   - Anything you cannot confirm is true becomes `draft` or `stub`, with a TODO.
     Do not guess.
   - Establish ground truth in this order: running code, then data, then docs.
5. **Write the core docs:** `docs/security.md` with the four sections,
   `CLAUDE.md` (§12), ADR-0001 and ADR-0002.
6. **Secrets.**
   - Update `.gitignore` (§11.1).
   - Run the scan. **If it finds anything, stop and tell the user before continuing.**
   - Never print or commit the value.
7. **Hooks and settings.** Write the pre-commit hook and `install_hooks.py`, then
   run the installer. Write `.claude/settings.json` after verifying the syntax
   against current Claude Code docs.
8. **CI.** Write `.github/workflows/ci.yml`, resolving every action to a full
   commit SHA via `git ls-remote`. Report each tag and SHA to the user.
9. **Run `sync`.** The ledger bootstraps with `by: bootstrap`. Then run `check`,
   which must exit 0.
10. **Record** the controls-log entries in `security.md`.
11. **Full tier only:** list the branch-protection settings for the user to
    apply (§10.4). Claude Code cannot confirm these itself.
12. **Commit everything together** with a message citing ADR-0001 and ADR-0002.

---

## 15. Limitations

State these so a green check is not oversold.

- **A green check does not mean the prose is true.** It means every mechanical
  invariant holds, and every semantic obligation was acknowledged by a named
  reviewer with a note. That acknowledgement is only as honest as the reviewer.
  The note requirement makes rubber-stamping visible in `git diff`; it cannot
  make it impossible.
- **The ledger is not tamper-proof.** Anyone with write access can edit it.
  Claude Code's deny rules and diff review are the defences.
- **Secret scanning is pattern-based.** It will miss secrets with unknown shapes
  and flag some harmless strings. It does not replace provider-side secret
  scanning or rotation.
- **Hooks are local and optional.** CI is the floor, and branch protection is
  what makes the floor binding.
- **The parser and schema validator implement deliberate subsets.** Content
  outside them fails rather than being partially understood.
- **`governs` detects that code changed, not whether the change matters.**
  Narrow globs keep the signal worth reading.
