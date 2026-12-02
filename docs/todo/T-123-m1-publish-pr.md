---
id: T-123
title: "Open the PR as the App"
status: not_started
priority: P0
produces: [polaris/github/publish.py, tests/unit/test_publish.py]
blocked_by: [T-122]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-123 — Open the PR as the App

## Goal

The owner gets a PR authored by the App, not a person.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fake GitHub receives one PR-create call.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: opens the PR as the App
