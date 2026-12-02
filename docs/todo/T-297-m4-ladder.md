---
id: T-297
title: "Step models down as spend rises, as the budget spec says"
status: not_started
priority: P1
produces: [polaris/ai/budget.py, tests/unit/test_budget.py, config.example.toml]
blocked_by: [T-296]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-297 — Step models down as spend rises, as the budget spec says

## Goal

Spend stays inside budget without stopping work.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Each threshold steps down as configured.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: step-downs from the spec
- Open question (Q6, accepted as open on 2026-12-02): the roadmap does not define which spec 'step-downs from the spec' means, its thresholds, or the step-down order. The session that builds this must ask the owner first and must not guess.
