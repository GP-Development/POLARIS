---
id: T-360
title: "Write the pre-publish checklist for making the POLARIS repo public"
status: not_started
priority: P2
produces: [docs/runbook.md]
blocked_by: [T-343]
updated: 2026-12-02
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

- [ ] The checklist covers a full-history S12 scan, secrets scan and settings review.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Pre-publish checklist (write)
- Security invariant(s): S12.
