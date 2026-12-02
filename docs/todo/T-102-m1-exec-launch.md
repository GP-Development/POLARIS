---
id: T-102
title: "Launch polaris-job@JOB from the local executor"
status: not_started
priority: P0
produces: [polaris/executor/local.py, tests/unit/test_executor.py]
blocked_by: [T-101]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-102 — Launch polaris-job@JOB from the local executor

## Goal

The orchestrator starts and stops jobs through systemd only.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Tests use a fake systemd.
- [ ] The unit name is built from a validated job ID only.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: and launches `polaris-job@JOB`
