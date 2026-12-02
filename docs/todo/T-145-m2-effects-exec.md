---
id: T-145
title: "Execute intended actions separately from reconcile_once"
status: not_started
priority: P0
produces: [polaris/core/effects.py, tests/integration/test_effects.py]
blocked_by: [T-144]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-145 — Execute intended actions separately from reconcile_once

## Goal

Side effects happen in one place that records intent and outcome.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Each action goes through the side_effects helper.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: side effects executed separately.
