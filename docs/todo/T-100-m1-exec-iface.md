---
id: T-100
title: "Define the Executor interface"
status: not_started
priority: P0
produces: [polaris/executor/base.py, tests/unit/test_executor.py]
blocked_by: [T-002]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-100 — Define the Executor interface

## Goal

Every way of running a job has the same five calls: prepare, launch, status, collect, cancel.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A typed Protocol with the five methods; mypy --strict passes.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Executor interface — `prepare / launch / status / collect / cancel`
