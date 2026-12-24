---
id: T-043
title: "Review the folders-and-modes runbook step"
status: done
priority: P0
produces: [docs/runbook.md]
blocked_by: []
updated: 2026-12-24
roadmap: "M0 — Hardening / Host and users"
---

# T-043 — Review the folders-and-modes runbook step

## Goal

Mirrors, jobs, logs and secrets each have the narrowest owner and mode.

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

- Roadmap line covered: Folders: `/srv/polaris/mirrors` ..., `/etc/polaris/secrets` (0700 dir, 0600 files, owner polaris).
- Security invariant(s): S1.
- Exists in the repo (merged in PR 2, M0 step 1): runbook Step 6 and `test_folder_modes_match_the_decisions` (ADR 0002). The owner still has to verify: with `stat` that `/etc/polaris/secrets` is 0700 `polaris` and empty, and `claude-svc` cannot enter `/etc/polaris`. Do not mark done until the owner has applied it on the host (see the matching 'apply' TODO).
- The host action is tracked in T-044 (Human required).
- 2026-12-24: the owner reported that they reviewed the files and runbook text and accept them. CI passed on the merged commits.
