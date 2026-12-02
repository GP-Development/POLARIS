---
id: T-283
title: "Classify CI failures as code, test-flake, infra, config or unknown"
status: not_started
priority: P1
produces: [polaris/ci/classify.py, tests/unit/test_classify.py]
blocked_by: [T-269]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-283 — Classify CI failures as code, test-flake, infra, config or unknown

## Goal

Repairs are spent only on real code failures.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Recorded log fixtures map to each class.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Failure classification — `code`, `test-flake`, `infra`, `config`, `unknown`
