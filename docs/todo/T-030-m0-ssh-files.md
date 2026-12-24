---
id: T-030
title: "Review the sshd hardening files and runbook steps"
status: done
priority: P0
produces: [deploy/system/ssh/00-polaris-hardening.conf, deploy/system/ssh/10-polaris-allowusers.conf.template, docs/runbook.md]
blocked_by: []
updated: 2026-12-24
roadmap: "M0 — Hardening / Host and users"
---

# T-030 — Review the sshd hardening files and runbook steps

## Goal

Only the admin key (and the restricted ops-agent key) can log in; no password and no root login.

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

- Roadmap line covered: SSH key-only for admin; `PasswordAuthentication no`, `PermitRootLogin no`
- Security invariant(s): supports S9.
- Exists in the repo (merged in PR 2, M0 step 1): `deploy/system/ssh/00-polaris-hardening.conf`, `deploy/system/ssh/10-polaris-allowusers.conf.template`, runbook Steps 3 and 12, ADR 0005, `SshdTest` and `SshdParserTest`. The owner still has to verify: that `sshd -T` on the host shows key-only login and no root, and that a second session still works before closing the first. Do not mark done until the owner has applied it on the host (see the matching 'apply' TODO).
- The host action is tracked in T-031 (Human required).
- 2026-12-24: the owner reported that they reviewed the files and runbook text and accept them. CI passed on the merged commits.
