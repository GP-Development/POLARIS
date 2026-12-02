---
id: T-111
title: "Verify the bundle and fetch it into refs/polaris/JOB in the mirror"
status: not_started
priority: P0
produces: [polaris/verify/collect.py, tests/integration/test_collect.py, docs/security/controls.md]
blocked_by: [T-110, T-099]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-111 — Verify the bundle and fetch it into refs/polaris/JOB in the mirror

## Goal

All git work on agent output happens in POLARIS's mirror, never in `work/`.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] `git bundle verify` runs in the mirror.
- [ ] A static test finds no subprocess `cwd` under the jobs folder.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S3 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: all git runs in the mirror: `git bundle verify`, fetch into `refs/polaris/JOB`
- Security invariant(s): S3.
