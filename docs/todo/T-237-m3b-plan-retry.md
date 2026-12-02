---
id: T-237
title: "Retry a malformed planning pass once, then NEEDS_HUMAN with the raw output"
status: not_started
priority: P1
produces: [polaris/ai/pm.py, tests/unit/test_pm.py]
blocked_by: [T-236]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-237 — Retry a malformed planning pass once, then NEEDS_HUMAN with the raw output

## Goal

Bad PM output is never acted on and never lost.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Two malformed outputs → NEEDS_HUMAN carrying the raw text.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: one retry, then NEEDS_HUMAN with the raw output.
