---
id: T-357
title: "Let the PM propose whole roadmap phases"
status: not_started
priority: P2
produces: [polaris/ai/pm.py, tests/unit/test_pm.py]
blocked_by: [T-356, T-236]
updated: 2026-12-02
roadmap: "M7 — Planning, feedback and second project"
---

# T-357 — Let the PM propose whole roadmap phases

## Goal

Planning works at phase level, not just task level.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A phase proposal is validated and needs owner approval.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: roadmap-phase proposals.
