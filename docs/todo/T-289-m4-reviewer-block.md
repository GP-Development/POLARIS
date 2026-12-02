---
id: T-289
title: "Block auto-merge on critical or high findings"
status: not_started
priority: P1
produces: [polaris/core/merge_gates.py, tests/unit/test_merge_gates.py]
blocked_by: [T-288]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-289 — Block auto-merge on critical or high findings

## Goal

Serious findings stop automation.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A critical or high finding sets the block.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: critical/high blocks auto-merge.
