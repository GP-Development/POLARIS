---
id: T-360
title: "Write the pre-publish checklist for making the POLARIS repo public"
status: done
priority: P2
produces: [docs/runbook.md, docs/security/controls.md, docs/adr/0032-public-repo-checklist.md, scripts/scan_history.py, tests/unit/test_scan_history.py]
blocked_by: []
updated: 2026-12-27
roadmap: "M7 — Planning, feedback and second project"
---

# T-360 — Write the pre-publish checklist for making the POLARIS repo public

## Goal

Publishing the repo cannot leak identifying data or secrets.

## Who does it

**Both**

Repo text, but completing it needs the owner's judgement and account.

- Claude Code: writes the checklist.
- Owner: completes it.

## Definition of done

- [x] The checklist covers a full-history S12 scan, secrets scan and settings review.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Pre-publish checklist (write)
- Security invariant(s): S12.
- 2026-12-27: brought forward, because the repository is public already. The owner approved
  the plan and dropping the wait for T-343 (ADR 0032). The checklist includes a script for the
  denylist check, which only the owner can run.
- 2026-12-27: a cloud session scanned every commit, branch and pull request and all check logs
  for secrets and for the generic S12 patterns, and found no secret, address, phone number or
  cloud ID. Private names are not covered by that: they need the denylist (T-361).
