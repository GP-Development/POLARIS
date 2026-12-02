---
id: T-191
title: "Long-poll getUpdates with the offset stored in the DB"
status: not_started
priority: P0
produces: [polaris/telegram/poller.py, tests/integration/test_poller.py]
blocked_by: [T-190]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-191 — Long-poll getUpdates with the offset stored in the DB

## Goal

Updates are read once each, surviving restarts.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] After a restart no update is processed twice (fake Telegram).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Long poller — `getUpdates` with the offset in the DB
