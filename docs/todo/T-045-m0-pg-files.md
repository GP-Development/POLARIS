---
id: T-045
title: "Review the PostgreSQL socket-only files and runbook step"
status: in_review
priority: P0
produces: [deploy/system/postgresql/polaris.conf, deploy/system/postgresql/pg_hba.conf, deploy/system/postgresql/pg_ident.conf, deploy/system/postgresql/01-create-role.sql, docs/runbook.md]
blocked_by: []
updated: 2026-12-02
roadmap: "M0 — Hardening / Host and users"
---

# T-045 — Review the PostgreSQL socket-only files and runbook step

## Goal

The database is reachable only through the local socket, as the one mapped role.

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

- Roadmap line covered: PostgreSQL 16 on the Unix socket only; peer auth maps `polaris` to role `polaris_rw`.
- Security invariant(s): supports S1.
- Exists in the repo (merged in PR 2, M0 step 1): `deploy/system/postgresql/polaris.conf`, `pg_hba.conf`, `pg_ident.conf`, `01-create-role.sql`, runbook Step 7, `PostgresqlTest` and `PostgresqlParserTest`. The owner still has to verify: that `listen_addresses` is empty, peer auth maps `polaris` to `polaris_rw`, and SELinux logged no denial. Do not mark done until the owner has applied it on the host (see the matching 'apply' TODO).
- The host action is tracked in T-046 (Human required).
