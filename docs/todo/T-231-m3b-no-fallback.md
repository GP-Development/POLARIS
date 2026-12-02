---
id: T-231
title: "Raise errors instead of falling back to another model"
status: not_started
priority: P1
produces: [polaris/ai/client.py, tests/unit/test_ai_client.py]
blocked_by: [T-229]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-231 — Raise errors instead of falling back to another model

## Goal

A call never silently goes to a model with a weaker data policy.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A failing provider raises; no second request is made.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: errors instead of falling back.
