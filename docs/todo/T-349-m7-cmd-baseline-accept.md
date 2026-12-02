---
id: T-349
title: "Add the /baseline accept command"
status: not_started
priority: P2
produces: [polaris/telegram/commands.py, tests/unit/test_tg_commands.py]
blocked_by: [T-344, T-195]
updated: 2026-12-02
roadmap: "M7 — Planning, feedback and second project"
---

# T-349 — Add the /baseline accept command

## Goal

The owner can use `/baseline accept` from the phone.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Tested with a fake Telegram.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `/baseline accept`
