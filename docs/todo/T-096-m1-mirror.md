---
id: T-096
title: "Build the bare mirror manager"
status: not_started
priority: P0
produces: [polaris/github/mirror.py, tests/integration/test_mirror.py]
blocked_by: [T-092]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-096 — Build the bare mirror manager

## Goal

Each managed repo has one bare mirror that POLARIS fetches into and runs all git in.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Creating and fetching a mirror works against a local fixture repo.
- [ ] No git command runs outside the mirror folder (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S3 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Mirror manager — bare mirror per repo
- Security invariant(s): S3.
