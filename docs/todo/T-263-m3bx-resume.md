---
id: T-263
title: "Test that a needs_input stop finishes via a resume job"
status: not_started
priority: P1
produces: [tests/integration/test_m3b_exit.py]
blocked_by: [T-255]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-263 — Test that a needs_input stop finishes via a resume job

## Goal

Exit-test row automated.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fixture task stops, is answered, resumes, finishes.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Exit test: a `needs_input` stop finishes via a resume job
