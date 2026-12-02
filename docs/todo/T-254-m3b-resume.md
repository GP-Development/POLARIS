---
id: T-254
title: "Start a resume job carrying the question, answer and earlier result.json"
status: not_started
priority: P1
produces: [polaris/core/resume.py, tests/integration/test_resume.py]
blocked_by: [T-252]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-254 — Start a resume job carrying the question, answer and earlier result.json

## Goal

Work continues after a question without losing context.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The new job's `in/` holds all three.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Resume jobs — a fresh job carrying the question, the answer and the earlier `result.json`
