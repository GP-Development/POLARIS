# 0008 — Adopt Keystone TODO tracking; the roadmap becomes reference only

- Status: accepted
- Date: 2026-12-02
- Supersedes: 0006
- Roadmap step: none (out-of-band process step requested by the owner)

## Context

ADR 0006 adopted docsync and decided two things that go together: documentation
staleness is a failed check, and "the roadmap stays the only work tracker; there is no
second TODO system". The owner has now decided the second half was wrong: Keystone's
TODO protocol tracks work better than ticking boxes in one long file.

**What still stands from ADR 0006**, unchanged: the Lite tier and its amendments;
front matter on every Markdown file except the listed exclusions; generated indexes and
blocks; broken links and STALE docs fail the check; only a noted `review` clears STALE;
accepted ADRs are immutable and permanent; `controls.md` is the single controls log;
the engine runs from the pre-commit hook and from CI with no third-party actions.
ADR 0007 (the security baseline) is untouched.

**What is replaced:** "the roadmap is the only tracker", the rejected-alternatives row
about Keystone's TODO system, and the rule that a `draft` or `stub` doc is tracked by an
unchecked roadmap box. A `draft` or `stub` doc is now tracked by a TODO's `produces`.

ADR 0001 (evidence for ticked roadmap boxes, and the reconcile date) is not superseded.
Its checks keep running, but no new box is ticked, so they now only guard the frozen file.

## Decision

- Work is tracked in `docs/todo/T-NNN-<slug>.md`, one file per item. Ids come only from
  `python3 scripts/docsync.py new-todo`, are permanent, and are never reused. The status
  rollup `docs/todo/README.md` is generated.
- A TODO has `id`, `title`, `status` (`not_started`, `in_progress`, `blocked`,
  `in_review`, `done`, `dropped`), `priority` (`P0` to `P3`), `produces`, `blocked_by`,
  `updated` and `roadmap`. Its body needs `## Goal` and `## Definition of done`, and a
  `dropped` item also needs `## Why dropped`.
- Deleting a TODO file fails the check. A bad idea is `dropped`, with its reasoning.
- `done` needs every `produces` path to exist, none to be a `draft` or `stub`, and every
  produced doc to have been reviewed at its current content (the review gate).
- `blocked` needs a non-empty `blocked_by` whose ids all exist.
- Every `draft` or `stub` doc must be listed in the `produces` of some non-dropped TODO.
- **The `roadmap` key links a TODO to the reference plan.** It is `none`, or a roadmap
  heading written `Section` or `Section / Sub-section`. The check fails if that heading
  no longer exists, so TODOs cannot drift from the plan without a visible failure.
- **Staleness guards, none of which fail CI by the calendar:** `docsync status` warns
  about any `in_progress`, `blocked` or `in_review` TODO not updated for 30 days;
  `CLAUDE.md` requires `status` and `check` before work starts and `in_progress` plus a
  fresh `updated` when it starts; `check` stays free of the clock.
- `docs/plan/roadmap.md` is kept in full as the reference plan. It carries a banner, its
  boxes are frozen, and progress is recorded in TODOs only.

A test or reviewer can hold this to: `tests/unit/test_docsync.py::TodoTest`, and
`python3 scripts/docsync.py check` exits 0.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Keep the roadmap as the only tracker (ADR 0006) | The owner's decision: one long file is a poor tracker, and ticks cannot carry a goal, a definition of done or a reason for dropping |
| Mirror every TODO into a roadmap box | Two places to update, which is the drift this system exists to prevent |
| Fail CI when an in-flight TODO is old | ADR 0001 rejected failing by the calendar: it turns CI red with no change to the code |
| Make the `roadmap` link optional with no `none` | Work that belongs to no roadmap section (a doc gap) would have no honest value to write |
| Delete the roadmap | It is still the reference design; the owner wants it kept |

## Security impact

No invariant in S1 to S12 changes. The new inputs are untrusted text: each `produces`
path goes through the same path-safety rule as every other path (absolute paths, `..`,
backslashes and NUL are rejected), new ids and slugs are validated, and the `roadmap`
value is only compared to heading text, never used as a path. The review gate adds a
defence: a TODO cannot be marked done on top of a doc nobody has re-read.

## Consequences

- Easier: each item carries its goal, its definition of done and its history. The
  rollup is always true because it is generated. A finished item proves its docs were
  reviewed.
- Harder: every item is a file, and a doc edited after its TODO is `done` fails the
  gate until it is re-reviewed. That is deliberate, and it costs a real re-read.
- The roadmap and the TODOs can still disagree in prose; only the heading link is
  checked. The roadmap's reconcile warning (ADR 0001) is now the only reminder to
  refresh it from the private plan.
- Revisit when: the number of TODOs makes the rollup unwieldy (split it by status), or
  the owner wants Keystone's Full tier workflows.
