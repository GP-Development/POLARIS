---
id: T-107
title: "Stream the agent transcript to the job folder"
status: not_started
priority: P0
produces: [polaris/executor/runner.py, tests/unit/test_runner.py]
blocked_by: [T-105]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-107 — Stream the agent transcript to the job folder

## Goal

The watchdog and `polaris trace` can see what the agent is doing as it happens.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The transcript file grows during a fake run.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: stream transcript
