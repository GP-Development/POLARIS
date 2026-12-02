---
id: T-351
title: "Record research in research rows before decisions"
status: not_started
priority: P2
produces: [migrations/0003_research.sql, polaris/ai/research.py, tests/unit/test_research.py]
blocked_by: [T-343]
updated: 2026-12-02
roadmap: "M7 — Planning, feedback and second project"
---

# T-351 — Record research in research rows before decisions

## Goal

Each decision cites the research behind it.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A research row is required for the decision types listed.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Research before decisions: `research` rows
