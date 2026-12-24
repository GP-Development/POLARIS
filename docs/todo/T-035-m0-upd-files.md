---
id: T-035
title: "Review the updates-by-hand files and runbook step"
status: done
priority: P0
produces: [deploy/system/dnf-automatic/automatic.conf, docs/runbook.md]
blocked_by: []
updated: 2026-12-24
roadmap: "M0 — Hardening / Host and users"
---

# T-035 — Review the updates-by-hand files and runbook step

## Goal

The host is patched by the owner between tasks, never mid-job, and never reboots by itself.

## Who does it

**Both**

The files and runbook text are in the repo; only the owner can check them against the real host.

- Claude Code: wrote the files, the runbook step and the tests (merged in PR 2).
- Owner: reviews them before applying.

## Definition of done

- [x] The files and runbook step exist and their static and parser tests pass in CI.
- [x] The owner has read them and agrees they match the decision ADRs.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Automatic security updates
- Security invariant(s): none (patching hygiene).
- Exists in the repo (merged in PR 2, M0 step 1): `deploy/system/dnf-automatic/automatic.conf`, runbook Step 4 and ADR 0004 (accepted: updates by hand, timers masked). The roadmap line says 'Automatic security updates'; ADR 0004 replaced that. The owner still has to verify: that all four dnf-automatic timers are masked and the first `dnf upgrade` was taken after the snapshot. Do not mark done until the owner has applied it on the host (see the matching 'apply' TODO).
- The host action is tracked in T-036 (Human required).
- 2026-12-24: the owner reported that they reviewed the files and runbook text and accept them. CI passed on the merged commits.
