---
id: T-345
title: "Add deterministic regression rules"
status: not_started
priority: P2
produces: [polaris/core/regression.py, tests/unit/test_regression.py]
blocked_by: [T-344]
updated: 2026-12-02
roadmap: "M7 — Planning, feedback and second project"
---

# T-345 — Add deterministic regression rules

## Goal

Regressions are found by rules, not a model.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fixtures trigger each rule.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: deterministic regression rules
