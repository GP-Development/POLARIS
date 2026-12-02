---
id: T-003
title: "Export a hash-pinned lockfile and require hashes on install"
status: not_started
priority: P0
produces: [requirements.lock, docs/runbook.md]
blocked_by: [T-002]
updated: 2026-12-02
roadmap: "Build approach"
---

# T-003 — Export a hash-pinned lockfile and require hashes on install

## Goal

Installs are reproducible and refuse any package whose hash is not in the lockfile.

## Who does it

**Both**

Build approach row: 'uv; lockfile exported with hashes; installs use pip --require-hashes'. Adding uv and the locked dependencies is the owner's call.

- Claude Code: writes the lock export, the install command and the test.
- Owner: approves the dependency set and runs the first locked install on the host.

## Definition of done

- [ ] The lockfile carries a hash for every package.
- [ ] A test or CI step shows an install without hashes is refused.
- [ ] The runbook says how the owner refreshes the lock.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming Supply chain (supports S12) and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Build approach table: Dependencies row
- Security invariant(s): Supply chain (supports S12).
- Owner decision 2026-12-02: lockfile with hashes and hash-checked installs (A1).
