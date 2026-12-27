---
id: T-390
title: "Install polkit in runbook step 14 before anything uses it"
status: done
priority: P0
produces: [docs/adr/0019-polkit-package.md, docs/runbook.md, docs/security/controls.md, tests/unit/test_host_first_run.py]
blocked_by: []
updated: 2026-12-27
roadmap: "M0 — Hardening"
---

# T-390 — Install polkit in runbook step 14 before anything uses it

## Goal

Runbook step 14 works on a host that has no polkit yet, such as a Minimal Install.

## Who does it

**Both**

- Claude Code: writes the failing tests, then the runbook, script and docs.
- Owner: approves the plan, runs step 14 on a real host and merges.

## Definition of done

- [x] A test fails without the fix and passes with it.
- [x] Runbook step 14 and `setup-host.sh` install polkit before anything uses it.
- [ ] The owner has run step 14 on a host restored to a state without polkit.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Cause, confirmed 2026-12-24 by the owner: step 14 failed because `polkit` was not installed.
  The owner installed it by hand, `rpm -q polkit` shows 0.117 for el9, and step 14 then passed.
- Owner's decisions: install without weak dependencies; start the service; read the journal
  after Check A.
- Security invariant(s): S1, S11. The polkit rule does not change.
- Related: T-389 (first-run audit). T-057 (the rule on the host) is the owner's to mark.
- 2026-12-27: Checked and kept `in_review`. PR #20 is merged. Not met: step 14 has not been reported run on a host without polkit (the controls register says not proven).
- 2026-12-27: **the owner waived** the item "run step 14 on a host restored to a state without polkit". The box stays unticked. The install line is not proven on a fresh host.
