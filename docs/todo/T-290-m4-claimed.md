---
id: T-290
title: "Compare the job's tests_run with what CI ran"
status: not_started
priority: P1
produces: [polaris/verify/claimed.py, tests/unit/test_claimed.py]
blocked_by: [T-269]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-290 — Compare the job's tests_run with what CI ran

## Goal

The agent cannot claim tests it did not run.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Mismatch fixtures detected.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Claimed vs actual — `tests_run` vs what CI ran
