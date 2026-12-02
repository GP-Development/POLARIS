# 0006 — Adopt docsync: documentation staleness is a build failure

- Status: superseded by 0008
- Date: 2026-12-02
- Roadmap step: none (out-of-band process step requested by the owner)

## Context

The owner wants documentation that cannot quietly rot. Today three things can drift
without anything failing: an index or table that no longer matches the files, a doc that
still describes code or a rule that has since changed, and a claim in the controls
register about a file that does not exist (two such claims were found and fixed in the
docs-hygiene step). `docs/plan/roadmap.md` is protected only for its checkboxes and its
reconciled date (ADR 0001).

The Keystone specification (`docs/documentation-system.md`) describes an engine,
`scripts/docsync.py`, that fixes this. Its original text conflicts with POLARIS rules in
several places. This record says which parts of the spec stand and which are amended.
The amendments are listed in the spec under "Local amendments (POLARIS)".

## Decision

Adopt the Keystone **Lite** tier, amended for POLARIS:

- Every Markdown file carries front matter, except files listed in `.docsync.toml`
  `exclude` (the pull request template and the ADR template). ADRs keep their bullet
  format and are checked by the same engine.
- Indexes and registry blocks are generated from the files. `check` fails if a generated
  file is out of date, a relative link is broken, or a `draft`/`stub` doc is not named on
  an unchecked roadmap box.
- A doc that `depends_on` another doc, or `governs` a set of files, is flagged STALE when
  that dependency changes. Only `docsync review --by <who> --note "<what was checked>"`
  clears it, and the note must name every stale dependency. `sync` never clears it.
- Accepted ADRs are immutable (only the `- Status:` line may change) and cannot be
  deleted. Ids are permanent.
- The roadmap stays the only work tracker. There is no second TODO system.
- `docs/security/controls.md` stays the single controls log; `docs/security.md` links to it.
- The engine runs from `scripts/hooks/pre-commit` (merged with the S12 and roadmap checks)
  and from a new CI workflow. Both fail the commit or the build on any problem.

A test or a reviewer can hold this to: `python3 scripts/docsync.py check` exits 0 on
`main`; the unit tests in `tests/unit/test_docsync.py` pass; no document is edited by hand
in a generated region.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Adopt Keystone exactly as written | ADR ids 0001 and 0002 are taken, `.githooks/` would replace the S12 hook, and the CI template uses third-party actions that `CLAUDE.md` makes the owner's call |
| Keystone Full tier | Needs `data/` schemas, numbered workflows and branch-protection records POLARIS does not have yet; Lite lets those arrive with the code that needs them |
| Keep the roadmap checks only (ADR 0001) | They cover one file and say nothing about the other docs |
| A third-party docs linter | New dependency and supply-chain surface; none of them tracks semantic staleness |
| Keystone's own TODO system | Two trackers would disagree; the roadmap is the plan |

## Security impact

No invariant in S1 to S12 changes. The engine adds checks rather than privileges: it
reads files and runs `git` only, never opens a network connection, and writes only
generated files and its ledger. The controls are listed in ADR 0007. The roadmap
evidence check (ADR 0001) is unchanged and still runs from the same hook.

## Consequences

- Easier: a stale or wrong doc fails the commit, so the next reader can trust the page.
  Every review is a line in version control with a name and a note.
- Harder: every doc edit may flag other docs STALE, and each flag costs a real re-read.
  Narrow `governs` globs keep the noise low. A reviewer can still rubber-stamp a note;
  the note requirement makes that visible in a diff, not impossible.
- Cost: about 1,500 lines of Python to maintain, plus its tests. The engine is held to
  the same standard as the rest of the code (`mypy --strict`, `ruff`).
- The review ledger is not tamper-proof. Anyone with write access can edit it. Claude
  Code is denied direct edits to it; human review of the diff is the defence.
- Revisit when: the repo gains a code package (add the `code` CI job), or the owner wants
  the Full tier's data schemas and numbered workflows.
