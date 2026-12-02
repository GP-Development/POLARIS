---
id: T-381
title: "Correct the roadmap line that all twelve invariants are automated by M3"
status: not_started
priority: P1
produces: [docs/plan/roadmap.md]
blocked_by: []
updated: 2026-12-02
roadmap: "Security test matrix"
---

# T-381 — Correct the roadmap line that all twelve invariants are automated by M3

## Goal

The roadmap says S5 is fully automated when the merge function lands, with an early part at M0.

## Who does it

**Both**

The roadmap is frozen and changes only after the private plan does; the reconcile date is the owner's.

- Claude Code: edits the line in its own PR.
- Owner: updates the private plan first, then sets 'Last reconciled'.

## Definition of done

- [ ] The Security test matrix text matches the decision.
- [ ] No heading changes.
- [ ] The owner updated the private plan first and set the reconcile date.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: All twelve invariants are automated by M3 (roadmap correction)
- Owner decision 2026-12-02: correct this roadmap line (Q5). Not done in the TODO-creation PR because that session was told not to edit the roadmap.
