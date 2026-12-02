---
id: T-195
title: "Route each Telegram command to a commands row"
status: not_started
priority: P0
produces: [polaris/telegram/commands.py, tests/unit/test_tg_commands.py]
blocked_by: [T-192, T-148]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-195 — Route each Telegram command to a commands row

## Goal

A Telegram command is only ever a queued row, never a direct action.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Unknown commands are refused with help text.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Commands — each becomes a `commands` row.
