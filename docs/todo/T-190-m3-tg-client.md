---
id: T-190
title: "Build the one Telegram HTTP wrapper with explicit timeouts"
status: not_started
priority: P0
produces: [polaris/telegram/client.py, tests/unit/test_telegram_client.py]
blocked_by: [T-189]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-190 — Build the one Telegram HTTP wrapper with explicit timeouts

## Goal

Every Telegram call goes through one wrapper (CLAUDE.md section 3).

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Every call has a timeout; the token never appears in logs or errors (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Long poller (HTTP wrapper)
