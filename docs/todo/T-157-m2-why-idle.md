---
id: T-157
title: "Answer why is nothing running"
status: not_started
priority: P0
produces: [polaris/core/why.py, tests/unit/test_why.py]
blocked_by: [T-156]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-157 — Answer why is nothing running

## Goal

An idle system explains itself.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fixtures for empty queue, quota park, lease held and disk guard each give a clear answer.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: also “why is nothing running?”
