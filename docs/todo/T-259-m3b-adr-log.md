---
id: T-259
title: "Log every PM approval and send it to Telegram"
status: not_started
priority: P1
produces: [polaris/ai/decisions.py, tests/unit/test_decisions.py]
blocked_by: [T-257, T-190]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-259 — Log every PM approval and send it to Telegram

## Goal

The owner sees every decision made in their name.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Each approval → an events row and a Telegram message.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: every approval logged, sent to Telegram
