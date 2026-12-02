---
id: T-219
title: "Notify the owner: post-merge failure"
status: not_started
priority: P0
produces: [polaris/telegram/notify.py, tests/unit/test_notify.py]
blocked_by: [T-190]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-219 — Notify the owner: post-merge failure

## Goal

The owner hears about 'post-merge failure' without asking.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A fake Telegram receives one message per event, with no secret in it.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Notifications — post-merge failure
