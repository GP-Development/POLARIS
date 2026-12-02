---
id: T-110
title: "Read out/ as plain files only"
status: not_started
priority: P0
produces: [polaris/verify/collect.py, tests/unit/test_collect.py, docs/security/controls.md]
blocked_by: [T-109]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-110 — Read out/ as plain files only

## Goal

Collect never follows a symlink or opens a device the agent planted.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Symlinks, FIFOs and oversize files in `out/` are refused (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S3 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: read `out/` as plain files only
- Security invariant(s): S3.
