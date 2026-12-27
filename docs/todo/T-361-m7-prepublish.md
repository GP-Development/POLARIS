---
id: T-361
title: "Complete the pre-publish checklist before the repo goes public"
status: not_started
priority: P2
produces: []
blocked_by: [T-360]
updated: 2026-12-27
roadmap: "M7 — Planning, feedback and second project"
---

# T-361 — Complete the pre-publish checklist before the repo goes public

## Goal

The repo is safe to publish.

## Who does it

**Human required**

Making a repo public is a third-party account action and the owner's call.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] Every checklist item ticked by the owner.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Pre-publish checklist complete before the POLARIS repo goes public.
- Security invariant(s): S12.
- 2026-12-27: the repository is public already, so this is due now, not in M7 (ADR 0032). The
  checklist is in `docs/runbook.md`, "Public repository checklist". Record the date and "clean"
  or "found and handled" for each part, never what was found.
