---
id: T-332
title: "Check GitHub before retrying an unconfirmed merge after restart"
status: not_started
priority: P2
produces: [polaris/core/recovery.py, tests/integration/test_merge_effects.py]
blocked_by: [T-331]
updated: 2026-12-02
roadmap: "M6 — Auto-merge (first managed repo)"
---

# T-332 — Check GitHub before retrying an unconfirmed merge after restart

## Goal

A merge is never attempted twice.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Restart with an unconfirmed row checks the fake GitHub first.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: restart checks GitHub before retrying.
