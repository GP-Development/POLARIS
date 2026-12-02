---
id: T-032
title: "Review the host firewall runbook step"
status: in_review
priority: P0
produces: [docs/runbook.md]
blocked_by: []
updated: 2026-12-02
roadmap: "M0 — Hardening / Host and users"
---

# T-032 — Review the host firewall runbook step

## Goal

The host accepts inbound connections on port 22 only.

## Who does it

**Both**

The files and runbook text are in the repo; only the owner can check them against the real host.

- Claude Code: wrote the files, the runbook step and the tests (merged in PR 2).
- Owner: reviews them before applying.

## Definition of done

- [ ] The files and runbook step exist and their static and parser tests pass in CI.
- [ ] The owner has read them and agrees they match the decision ADRs.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: host firewall ... allow inbound 22 only
- Security invariant(s): S9.
- Exists in the repo (merged in PR 2, M0 step 1): runbook Step 9 (firewalld, runtime first then permanent) and `test_firewall_changes_runtime_first_then_makes_permanent`. The owner still has to verify: that the zone lists only ssh after a reboot. Do not mark done until the owner has applied it on the host (see the matching 'apply' TODO).
- The host action is tracked in T-033 (Human required).
