---
id: T-287
title: "Build the non-Claude reviewer with spec, criteria and diff only"
status: not_started
priority: P1
produces: [polaris/ai/reviewer.py, tests/unit/test_reviewer.py]
blocked_by: [T-229]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-287 — Build the non-Claude reviewer with spec, criteria and diff only

## Goal

A second model family reviews every PR with no repo access.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The request contains only spec, criteria and diff (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Reviewer — non-Claude model; spec, criteria and diff only
