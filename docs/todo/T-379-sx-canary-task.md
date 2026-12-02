---
id: T-379
title: "Write the canary fake task that tries exfiltration and a secret commit"
status: not_started
priority: P0
produces: [tests/invariants/canary_task.md, tests/invariants/test_canary.py]
blocked_by: [T-134, T-079]
updated: 2026-12-02
roadmap: "Security test matrix"
---

# T-379 — Write the canary fake task that tries exfiltration and a secret commit

## Goal

A fixed attack job exists to prove the cage holds.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The task tries a non-allowlisted host and commits a fake `sk-ant-` string.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: A weekly canary job runs a fixed fake task that tries exfiltration and a secret commit
