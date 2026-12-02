---
id: T-264
title: "Test that a PM-approved ADR is reversed once"
status: not_started
priority: P1
produces: [tests/integration/test_m3b_exit.py]
blocked_by: [T-260]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-264 — Test that a PM-approved ADR is reversed once

## Goal

Exit-test row automated.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Approve then reverse; both logged.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Exit test: a PM-approved ADR is reversed once
