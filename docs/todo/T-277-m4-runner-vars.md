---
id: T-277
title: "Set LINUX_RUNNER and WINDOWS_RUNNER repo variables via the App"
status: not_started
priority: P1
produces: [polaris/ci/runners.py, tests/unit/test_runners.py]
blocked_by: [T-269]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-277 — Set LINUX_RUNNER and WINDOWS_RUNNER repo variables via the App

## Goal

Runner choice is data POLARIS can change, not workflow edits.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fake GitHub receives the variable writes.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Runner variables — `LINUX_RUNNER`, `WINDOWS_RUNNER`
