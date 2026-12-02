---
id: T-105
title: "Run claude -p with the fixed flag set"
status: not_started
priority: P0
produces: [polaris/executor/runner.py, tests/unit/test_runner.py]
blocked_by: [T-104]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-105 — Run claude -p with the fixed flag set

## Goal

The agent runs headless with a schema, a turn cap, no prompts and no saved session.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Args include `--json-schema`, `--max-turns`, `--permission-mode dontAsk`, `--settings in/settings.json`, `--no-session-persistence` (test with a fake `claude`).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: run `claude -p` with `--json-schema`, `--max-turns`, ...
