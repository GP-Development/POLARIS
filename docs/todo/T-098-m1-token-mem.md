---
id: T-098
title: "Keep installation tokens in memory only"
status: not_started
priority: P0
produces: [polaris/github/mirror.py, tests/integration/test_mirror.py, docs/security/controls.md]
blocked_by: [T-097, T-096]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-098 — Keep installation tokens in memory only

## Goal

A token never lands on disk, in argv, in env vars or in git config.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A test inspects the mirror config, process args and environment after a fetch and finds no token.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S1 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: token passed in memory only
- Security invariant(s): S1.
