---
id: T-099
title: "Set core.hooksPath=/dev/null and transfer.fsckObjects=true on mirrors"
status: not_started
priority: P0
produces: [polaris/github/mirror.py, tests/integration/test_mirror.py, docs/security/controls.md]
blocked_by: [T-096]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-099 — Set core.hooksPath=/dev/null and transfer.fsckObjects=true on mirrors

## Goal

Hooks never run in a mirror and corrupt objects are refused on fetch.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A hook planted in the mirror never runs (test).
- [ ] A corrupt pack is refused.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S3 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Mirror config: `core.hooksPath=/dev/null`, `transfer.fsckObjects=true`.
- Security invariant(s): S3.
