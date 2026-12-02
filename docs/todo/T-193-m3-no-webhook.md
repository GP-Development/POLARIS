---
id: T-193
title: "Make sure no webhook is ever set"
status: not_started
priority: P0
produces: [polaris/telegram/poller.py, tests/unit/test_poller.py, docs/security/controls.md]
blocked_by: [T-191]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-193 — Make sure no webhook is ever set

## Goal

There is no inbound path to POLARIS (S9).

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Startup clears any webhook; no code path calls `setWebhook` (static test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S9 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: No webhook.
- Security invariant(s): S9.
