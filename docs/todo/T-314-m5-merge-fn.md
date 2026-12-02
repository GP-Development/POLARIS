---
id: T-314
title: "Build the single merge function behind merge_enabled = false"
status: not_started
priority: P2
produces: [polaris/github/merge.py, tests/unit/test_merge.py, config.example.toml]
blocked_by: [T-313]
updated: 2026-12-02
roadmap: "M5 — Shadow mode (2 weeks)"
---

# T-314 — Build the single merge function behind merge_enabled = false

## Goal

There is exactly one code path that can merge, and it is off by default.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] With `merge_enabled = false` no merge call is ever made (test).
- [ ] It re-reads the PR before deciding.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S5 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Single merge function behind `merge_enabled = false`: re-read the PR
- Security invariant(s): S5.
