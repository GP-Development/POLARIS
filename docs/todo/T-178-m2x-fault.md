---
id: T-178
title: "Build fault injection that kills polaris.service in every task and job state"
status: not_started
priority: P0
produces: [tests/integration/test_fault_injection.py]
blocked_by: [T-145, T-147, T-130]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy / Exit test"
---

# T-178 — Build fault injection that kills polaris.service in every task and job state

## Goal

Recovery is proven for every state automatically.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Every state is covered; each ends resumed or in NEEDS_HUMAN with a reason; no side effect duplicated.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Fault injection kills `polaris.service` in every task and job state
