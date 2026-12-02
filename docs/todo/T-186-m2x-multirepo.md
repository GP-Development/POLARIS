---
id: T-186
title: "Test multi-repo selection with a fictional second repo and its own merge mode"
status: not_started
priority: P0
produces: [tests/integration/test_multi_repo.py]
blocked_by: [T-185]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy / Exit test"
---

# T-186 — Test multi-repo selection with a fictional second repo and its own merge mode

## Goal

The multi-repo check is automated with fictional fixtures.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] `example-repo` and a second fictional repo with a different `merge_mode`.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Multi-repo check: a fictional second repo with its own merge mode
