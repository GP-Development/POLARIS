---
id: T-209
title: "Generate approval tokens and store only their SHA-256"
status: not_started
priority: P0
produces: [polaris/telegram/approvals.py, tests/unit/test_approvals.py, docs/security/controls.md]
blocked_by: [T-195]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-209 — Generate approval tokens and store only their SHA-256

## Goal

A stolen database row cannot be replayed as an approval.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] 32 random bytes from `secrets`; only the hash is stored with task, action, head SHA and 24 h expiry.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S8 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Approval cards — 32 random bytes per token, only its SHA-256 stored ...
- Security invariant(s): S8.
