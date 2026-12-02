---
id: T-126
title: "Build polaris trace TASK-n"
status: not_started
priority: P0
produces: [polaris/cli.py, polaris/db/trace.py, tests/integration/test_trace.py]
blocked_by: [T-125]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-126 — Build polaris trace TASK-n

## Goal

The owner can see every state change, owner, file and record for a task.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Trace output for a fixture task lists each of those (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `polaris trace TASK-n`
