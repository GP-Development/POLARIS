---
id: T-001
title: "Create TODOs for every roadmap build step"
status: in_review
priority: P0
produces: [tests/unit/test_todo_actor.py, docs/security/controls.md]
blocked_by: []
updated: 2026-12-02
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

- [ ] Every roadmap build step maps to at least one TODO in the PR's coverage table.
- [ ] `tests/unit/test_todo_actor.py` passes and enforces the `## Who does it` section.
- [ ] A process-integrity row for the classification test is in `docs/security/controls.md`.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: (this session)
