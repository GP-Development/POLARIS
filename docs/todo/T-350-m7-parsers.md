---
id: T-350
title: "Use strict parsers and length caps for the new commands"
status: not_started
priority: P2
produces: [polaris/telegram/parsing.py, tests/unit/test_tg_parsing.py, docs/security/controls.md]
blocked_by: [T-347, T-348, T-349]
updated: 2026-12-02
roadmap: "M7 — Planning, feedback and second project"
---

# T-350 — Use strict parsers and length caps for the new commands

## Goal

Owner input is bounded and well-formed.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Over-long and malformed input is refused.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S8 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: strict parsers, length caps.
- Security invariant(s): S8.
