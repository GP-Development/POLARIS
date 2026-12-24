---
id: T-041
title: "Review the users-and-groups runbook step"
status: done
priority: P0
produces: [docs/runbook.md]
blocked_by: []
updated: 2026-12-24
roadmap: "M0 — Hardening / Host and users"
---

# T-041 — Review the users-and-groups runbook step

## Goal

Each part of POLARIS runs as its own user, so file modes can keep the agent away from secrets.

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

- Roadmap line covered: Users: `polaris`, `claude-svc` (nologin), `ops-agent`, `polaris-proxy` (nologin); groups ...
- Security invariant(s): S1.
- Exists in the repo (merged in PR 2, M0 step 1): runbook Step 5 and `test_service_accounts_have_no_login…` (ADR 0002). The owner still has to verify: that `claude-svc` and `polaris-proxy` have no login shell and `claude-svc` is only in `polaris-job`. Do not mark done until the owner has applied it on the host (see the matching 'apply' TODO).
- The host action is tracked in T-042 (Human required).
- 2026-12-24: the owner reported that they reviewed the files and runbook text and accept them. CI passed on the merged commits.
