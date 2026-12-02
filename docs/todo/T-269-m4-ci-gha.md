---
id: T-269
title: "Build the GitHub Actions CI adapter"
status: not_started
priority: P1
produces: [polaris/ci/github_actions.py, tests/unit/test_ci_adapter.py]
blocked_by: [T-268]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-269 — Build the GitHub Actions CI adapter

## Goal

POLARIS reads CI results for managed repos.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fake GitHub; one HTTP wrapper with timeouts.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: CI adapter (GitHub Actions)
