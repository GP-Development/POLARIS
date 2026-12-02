---
id: T-213
title: "Send approval cards with inline buttons"
status: not_started
priority: P0
produces: [polaris/telegram/approvals.py, tests/unit/test_approvals.py]
blocked_by: [T-209]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-213 — Send approval cards with inline buttons

## Goal

The owner approves with one tap.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The card shows task, action and short head SHA.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Approval cards (presentation)
