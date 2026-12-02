---
id: T-296
title: "Feed model usage from OpenRouter into the usage table"
status: not_started
priority: P1
produces: [polaris/ai/usage.py, tests/unit/test_usage.py]
blocked_by: [T-229]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-296 — Feed model usage from OpenRouter into the usage table

## Goal

Spend is visible and drives the budget ladder.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fake OpenRouter usage lands in `usage`.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Budget ladder — usage fed from OpenRouter
