---
id: T-211
title: "Accept an approval only if the PR head still matches"
status: not_started
priority: P0
produces: [polaris/telegram/approvals.py, tests/unit/test_approvals.py]
blocked_by: [T-209]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-211 — Accept an approval only if the PR head still matches

## Goal

The owner approves exactly the code they saw.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A push after the card was sent makes the token refuse.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S8 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: only if the PR head still matches.
- Security invariant(s): S8.
