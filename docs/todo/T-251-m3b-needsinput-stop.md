---
id: T-251
title: "Let execution stop with status needs_input"
status: not_started
priority: P1
produces: [polaris/executor/runner.py, polaris/ai/schemas.py, tests/unit/test_runner.py]
blocked_by: [T-109]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-251 — Let execution stop with status needs_input

## Goal

The agent can ask a question instead of guessing.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] `result.json` with `status: needs_input` is valid and moves the task to NEEDS_INPUT.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: NEEDS_INPUT — Execution stops with `status: needs_input`
