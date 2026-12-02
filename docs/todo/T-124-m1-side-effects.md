---
id: T-124
title: "Record every GitHub call as an intended-then-confirmed side_effects row"
status: not_started
priority: P0
produces: [polaris/db/side_effects.py, tests/integration/test_side_effects.py]
blocked_by: [T-121, T-088]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-124 — Record every GitHub call as an intended-then-confirmed side_effects row

## Goal

After a crash POLARIS knows which outside calls happened.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The row is written before the call and confirmed after (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: every call is a `side_effects` row, intended then confirmed
