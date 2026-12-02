---
id: T-309
title: "Test that a simulated runner outage consumes no attempt"
status: not_started
priority: P1
produces: [tests/integration/test_m4_exit.py]
blocked_by: [T-284]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-309 — Test that a simulated runner outage consumes no attempt

## Goal

Exit-test row automated.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Infra failure fixture; attempts unchanged.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Exit test: a simulated runner outage consumes no attempt
