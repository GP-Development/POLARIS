---
id: T-292
title: "Run the reviewer bake-off on real diffs with 2 to 3 candidates"
status: not_started
priority: P1
produces: [scripts/reviewer_bakeoff.py]
blocked_by: [T-288, T-232]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-292 — Run the reviewer bake-off on real diffs with 2 to 3 candidates

## Goal

The reviewer model is chosen on evidence.

## Who does it

**Both**

It needs real diffs and real API keys, and judging the results is the owner's.

- Claude Code: writes the bake-off script.
- Owner: runs it with real diffs and keys.

## Definition of done

- [ ] A comparison table of the candidates on real diffs (no identifying data in the repo).
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Reviewer bake-off — real diffs through 2–3 candidates
