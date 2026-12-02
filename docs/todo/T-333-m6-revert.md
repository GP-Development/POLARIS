---
id: T-333
title: "Open a revert PR when main goes red after a merge"
status: not_started
priority: P2
produces: [polaris/core/postmerge.py, tests/unit/test_postmerge.py]
blocked_by: [T-331, T-270]
updated: 2026-12-02
roadmap: "M6 — Auto-merge (first managed repo)"
---

# T-333 — Open a revert PR when main goes red after a merge

## Goal

A bad auto-merge is undone quickly.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Red on `main` after a POLARIS merge → revert PR.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Post-merge red on `main` → revert PR
