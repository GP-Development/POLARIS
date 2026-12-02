---
id: T-236
title: "Validate planning-pass output with pydantic"
status: not_started
priority: P1
produces: [polaris/ai/schemas.py, tests/unit/test_pm.py]
blocked_by: [T-229]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-236 — Validate planning-pass output with pydantic

## Goal

PM output is data with a fixed shape, never free text acted on.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Malformed JSON fails validation.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: pydantic-validated JSON
