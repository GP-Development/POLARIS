---
id: T-185
title: "Block task selection per repo, not globally"
status: not_started
priority: P0
produces: [polaris/core/selection.py, tests/unit/test_selection.py]
blocked_by: [T-144]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy / Exit test"
---

# T-185 — Block task selection per repo, not globally

## Goal

An open PR in one repo does not stall work in another.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] With an open PR in repo A, a task for repo B is selected.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: queue blocking is per repo
