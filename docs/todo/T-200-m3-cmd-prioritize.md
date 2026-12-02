---
id: T-200
title: "Add the /prioritize command"
status: not_started
priority: P1
produces: [polaris/telegram/commands.py, tests/unit/test_tg_commands.py]
blocked_by: [T-195]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-200 — Add the /prioritize command

## Goal

The owner can send `/prioritize` from the phone.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] `/prioritize` with valid and invalid arguments is tested against a fake Telegram.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Commands: `/prioritize`
