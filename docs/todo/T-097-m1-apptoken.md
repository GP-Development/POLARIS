---
id: T-097
title: "Mint one-hour GitHub App installation tokens via one wrapper"
status: not_started
priority: P0
produces: [polaris/github/auth.py, tests/unit/test_github_auth.py]
blocked_by: [T-093]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-097 — Mint one-hour GitHub App installation tokens via one wrapper

## Goal

POLARIS gets short-lived tokens from the App key through a single HTTP wrapper with explicit timeouts.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Tests use a fake GitHub and a throwaway test key.
- [ ] Every call has an explicit timeout.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: fetched with a one-hour installation token
