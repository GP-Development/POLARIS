---
id: T-108
title: "Bundle base_sha..HEAD in the job runner"
status: not_started
priority: P0
produces: [polaris/executor/runner.py, tests/integration/test_runner.py]
blocked_by: [T-105]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-108 — Bundle base_sha..HEAD in the job runner

## Goal

The agent's commits leave the job only as a git bundle file.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The bundle holds exactly `base_sha..HEAD` (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: bundle `base_sha..HEAD`
