# 0001 — Roadmap checkbox evidence and staleness date

- Status: proposed
- Date: 2026-12-02
- Roadmap step: none (out-of-band process step requested by the owner)

## Context

A ticked box in `docs/plan/roadmap.md` was the only record of progress, and nothing tied
it to evidence. The roadmap is also a copy of a private plan, with no way to see how
old that copy is. Both let the plan drift from reality without anyone noticing.

## Decision

- The roadmap carries `Last reconciled with private plan: YYYY-MM-DD`. Missing,
  malformed or future-dated fails the check. Older than 30 days only warns.
- Every ticked box ends with `(test: tests/<path>[::name])` or `(human: <what was
  checked>)`. A `test:` marker must point at an existing file under `tests/`; the name,
  if given, must be a `def` or `class` in it.
- `scripts/check_roadmap.py` (standard library only) enforces this. It runs in the
  pre-commit hook on the staged roadmap and in `.github/workflows/roadmap-check.yml`.
- The `human:` marker exists because some boxes (credentials, "one traced task explained
  back") cannot be automated. Only the owner adds it; Claude Code never does.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Separate mapping file from box IDs to tests | A second file that can drift from the roadmap |
| Only check that tests named in the roadmap exist | Does not tie a tick to proof |
| Pre-commit only | `--no-verify` skips it, so it would not be enforced |
| CI only | Feedback only after pushing |
| Fail (not warn) when the date is old | Would turn CI red by the calendar, not by any change |

## Security impact

No invariant in S1–S12 changes. The script only reads text, never imports or runs what
the roadmap points at, rejects absolute paths, `..` and symlinks leaving the repo, and
prints line numbers and marker text but never file contents. The workflow uses a
read-only token, no secrets and no third-party actions. It touches `.github/`, a
protected path, so the owner reviews it closely.

## Consequences

Ticking a box now needs a real test, which pushes tests to exist before milestones are
declared done. A test existing does not prove it passes; the check proves a link, not
success, and the milestone exit test and the owner's trace remain the real gates.
The `human:` marker can be abused by anyone who can edit the roadmap; review catches that.
Revisit if the roadmap moves out of Markdown or the 30-day warning proves too noisy.
