---
id: T-144
title: "Write the pure reconcile_once function"
status: not_started
priority: P0
produces: [polaris/core/reconcile.py, tests/unit/test_reconcile.py]
blocked_by: [T-142]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-144 — Write the pure reconcile_once function

## Goal

Decisions are a pure function of facts, so they can be tested exhaustively.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] `reconcile_once` does no I/O (test with recorded facts).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `reconcile_once()` — pure: facts in, intended actions out
