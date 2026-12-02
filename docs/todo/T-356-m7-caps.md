---
id: T-356
title: "Cap the number of open tasks"
status: not_started
priority: P2
produces: [polaris/core/selection.py, tests/unit/test_selection.py, config.example.toml]
blocked_by: [T-343]
updated: 2026-12-02
roadmap: "M7 — Planning, feedback and second project"
---

# T-356 — Cap the number of open tasks

## Goal

The PM cannot flood the queue.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Proposals beyond the cap are held.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Open-task caps
