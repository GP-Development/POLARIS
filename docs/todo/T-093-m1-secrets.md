---
id: T-093
title: "Read secrets from files only, never env vars"
status: not_started
priority: P0
produces: [polaris/secrets.py, tests/unit/test_secrets.py, docs/security/controls.md]
blocked_by: [T-092]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-093 — Read secrets from files only, never env vars

## Goal

A secret can only come from its file in `/etc/polaris/secrets/`, with mode checks, and is never logged.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A secret file with a mode wider than 0600 is refused.
- [ ] Setting an env var with the same name has no effect.
- [ ] Secret values never appear in `repr` or logs (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S1 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: secrets read from files, never env vars
- Security invariant(s): S1.
