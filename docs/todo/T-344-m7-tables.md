---
id: T-344
title: "Add the findings and benchmarks tables"
status: not_started
priority: P2
produces: [migrations/0002_findings_benchmarks.sql, tests/integration/test_schema.py]
blocked_by: [T-343]
updated: 2026-12-02
roadmap: "M7 — Planning, feedback and second project"
---

# T-344 — Add the findings and benchmarks tables

## Goal

Findings and benchmarks are stored for planning.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A new forward-only migration; tests apply it.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `findings` and `benchmarks` tables
