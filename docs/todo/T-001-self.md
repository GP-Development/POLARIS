---
id: T-001
title: "Create TODOs for every roadmap build step"
status: done
priority: P0
produces: [tests/unit/test_todo_actor.py, docs/security/controls.md]
blocked_by: []
updated: 2026-12-27
roadmap: none
---

# T-001 — Create TODOs for every roadmap build step

## Goal

Every build step in the frozen roadmap is tracked as at least one TODO, each saying who does it.

## Who does it

**Both**

The TODO files and their test are repo-only work, but whether each classification is right is the owner's judgement.

- Claude Code: writes the TODO files, the classification test and the controls row, and opens the PR.
- Owner: reviews every classification and the coverage table, pushes back where a call is wrong, and merges.

## Definition of done

- [x] Every roadmap build step maps to at least one TODO in the PR's coverage table.
- [x] `tests/unit/test_todo_actor.py` passes and enforces the `## Who does it` section.
- [x] A process-integrity row for the classification test is in `docs/security/controls.md`.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: (this session)
- 2026-12-27: Closed. Evidence: the coverage table in PR #4 (merged); the failing-first commit 7b34e9d; `tests/unit/test_todo_actor.py` passes; the classification row is in the controls register.
