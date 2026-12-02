---
id: T-255
title: "Count resume jobs toward the job budget"
status: not_started
priority: P1
produces: [polaris/core/resume.py, tests/unit/test_resume.py]
blocked_by: [T-254]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-255 — Count resume jobs toward the job budget

## Goal

Questions cannot be used to run unlimited jobs.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Budget exhausted → NEEDS_HUMAN.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: counts toward the job budget.
