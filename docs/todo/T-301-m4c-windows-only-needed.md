---
id: T-301
title: "Use a real Windows runner only for tests that must run there"
status: not_started
priority: P3
produces: [templates/managed-repo/.github/workflows/ci.yml]
blocked_by: [T-300]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair / Managed-project CI policy"
---

# T-301 — Use a real Windows runner only for tests that must run there

## Goal

Windows runner time is spent only where needed.

## Who does it

**Both**

Optional per project; the owner decides.

- Claude Code: writes the split.
- Owner: decides per project.

## Definition of done

- [ ] The template separates must-run-on-Windows tests.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: a real Windows runner only for tests that must run there.
