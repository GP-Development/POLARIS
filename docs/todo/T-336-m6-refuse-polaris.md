---
id: T-336
title: "Refuse to merge the POLARIS repo in code, independent of config"
status: not_started
priority: P2
produces: [polaris/github/merge.py, tests/unit/test_merge.py, docs/security/controls.md]
blocked_by: [T-314]
updated: 2026-12-02
roadmap: "M6 — Auto-merge (first managed repo)"
---

# T-336 — Refuse to merge the POLARIS repo in code, independent of config

## Goal

No config mistake can let POLARIS merge its own code.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Even with config saying otherwise, the POLARIS repo is refused (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S5 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: The POLARIS repo is refused in code, independent of config.
- Security invariant(s): S5.
