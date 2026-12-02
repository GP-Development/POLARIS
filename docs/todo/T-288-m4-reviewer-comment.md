---
id: T-288
title: "Post validated reviewer findings as one PR comment"
status: not_started
priority: P1
produces: [polaris/ai/reviewer.py, tests/unit/test_reviewer.py]
blocked_by: [T-287]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-288 — Post validated reviewer findings as one PR comment

## Goal

The owner reads one structured review per PR.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Findings are pydantic-validated JSON; one comment posted (fake GitHub).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: JSON findings as one PR comment
