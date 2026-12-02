---
id: T-335
title: "Notify the owner of a post-merge failure"
status: not_started
priority: P2
produces: [polaris/core/postmerge.py, tests/unit/test_postmerge.py]
blocked_by: [T-333, T-219]
updated: 2026-12-02
roadmap: "M6 — Auto-merge (first managed repo)"
---

# T-335 — Notify the owner of a post-merge failure

## Goal

The owner hears about it at once.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A fake Telegram message is sent.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: owner notified.
