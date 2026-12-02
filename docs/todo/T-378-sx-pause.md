---
id: T-378
title: "Pause task selection when an invariant test fails"
status: not_started
priority: P0
produces: [polaris/core/selection.py, tests/unit/test_selection.py, docs/security/controls.md]
blocked_by: [T-365]
updated: 2026-12-02
roadmap: "Security test matrix"
---

# T-378 — Pause task selection when an invariant test fails

## Goal

A broken security control stops new work.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A failing suite result pauses selection until cleared by the owner.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: a failing invariant test pauses task selection.
