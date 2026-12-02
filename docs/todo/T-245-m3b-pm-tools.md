---
id: T-245
title: "Restrict PM tools to writing commands rows only"
status: not_started
priority: P1
produces: [polaris/ai/pm_tools.py, tests/unit/test_pm_tools.py, docs/security/controls.md]
blocked_by: [T-229, T-148]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-245 — Restrict PM tools to writing commands rows only

## Goal

The PM can ask for things but never do them directly.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Every PM tool's only effect is a commands insert (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S5 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: PM tools write only `commands` rows.
- Security invariant(s): S5.
