---
id: T-391
title: "Make the pre-commit hook run in cloud sessions"
status: in_review
priority: P0
produces: [docs/adr/0020-cloud-commit-hook.md, docs/security/controls.md, docs/documentation-system.md, docs/process/session-loop.md, tests/unit/test_repo_hygiene.py]
blocked_by: []
updated: 2026-12-24
roadmap: "M0 — Hardening"
---

# T-391 — Make the pre-commit hook run in cloud sessions

## Goal

A commit made in a fresh cloud session runs the pre-commit hook.

## Who does it

**Both**

- Claude Code: writes the failing tests, then the fix and docs.
- Owner: approves the plan, checks a new cloud session and merges.

## Definition of done

- [x] The tests fail without the fix and pass with it.
- [ ] In a new cloud session, `git config core.hooksPath` prints `scripts/hooks`.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Security invariant(s): S12.
- Owner's decisions 2026-12-24: a new branch and PR; correct session-loop to say cloud
  sessions are the normal place.
