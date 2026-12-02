---
id: T-359
title: "Require a data-flow note in each POLARIS PR"
status: not_started
priority: P2
produces: [polaris/verify/checks.py, tests/unit/test_verify_dataflow.py]
blocked_by: [T-343]
updated: 2026-12-02
roadmap: "M7 — Planning, feedback and second project"
---

# T-359 — Require a data-flow note in each POLARIS PR

## Goal

Every self-change explains how data moves.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A POLARIS PR without the note fails the check.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: data-flow note required in each PR.
