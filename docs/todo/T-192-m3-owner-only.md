---
id: T-192
title: "Drop and log every update not from the owner's numeric ID"
status: not_started
priority: P0
produces: [polaris/telegram/poller.py, tests/unit/test_poller.py, docs/security/controls.md]
blocked_by: [T-191]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-192 — Drop and log every update not from the owner's numeric ID

## Goal

Only the owner can command POLARIS.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] An update from another ID is dropped and logged, never acted on.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S8 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: drop and log any update not from the owner's numeric ID (S8)
- Security invariant(s): S8.
