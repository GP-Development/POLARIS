---
id: T-215
title: "Echo a classified command back for a confirm tap before queueing"
status: not_started
priority: P1
produces: [polaris/telegram/freetext.py, tests/unit/test_freetext.py]
blocked_by: [T-214]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-215 — Echo a classified command back for a confirm tap before queueing

## Goal

A misread sentence never becomes an action.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Nothing is queued until the owner taps confirm.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S8 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: a command is echoed back for a confirm tap before it is queued.
- Security invariant(s): S8.
