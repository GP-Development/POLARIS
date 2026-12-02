---
id: T-334
title: "Pause the project after a post-merge failure"
status: not_started
priority: P2
produces: [polaris/core/postmerge.py, tests/unit/test_postmerge.py]
blocked_by: [T-333]
updated: 2026-12-02
roadmap: "M6 — Auto-merge (first managed repo)"
---

# T-334 — Pause the project after a post-merge failure

## Goal

No more merges until the owner looks.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Project paused; selection skips it.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: project paused
