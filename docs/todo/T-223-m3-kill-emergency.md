---
id: T-223
title: "Make /emergency-stop work without calling a model or the agent"
status: not_started
priority: P0
produces: [polaris/core/killswitch.py, tests/unit/test_killswitch.py, docs/security/controls.md]
blocked_by: [T-204]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-223 — Make /emergency-stop work without calling a model or the agent

## Goal

Emergency stop halts everything without the agent's cooperation.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Stops the job unit via systemd and pauses selection, with the model client failing (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S10 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Kill switches — neither path calls a model (/emergency-stop).
- Security invariant(s): S10.
