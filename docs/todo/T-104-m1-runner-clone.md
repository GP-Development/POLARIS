---
id: T-104
title: "Clone --shared and check out base_sha in the job runner"
status: not_started
priority: P0
produces: [polaris/executor/runner.py, tests/integration/test_runner.py]
blocked_by: [T-103]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-104 — Clone --shared and check out base_sha in the job runner

## Goal

The agent works on a private copy at the exact commit it was given.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The work tree is at `base_sha` (test with a fixture repo).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `git clone --shared`; check out `base_sha`
