---
id: T-274
title: "Record the managed-repo workflow design in an ADR"
status: not_started
priority: P1
produces: [docs/adr/README.md, docs/security/controls.md]
blocked_by: [T-267]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-274 — Record the managed-repo workflow design in an ADR

## Goal

The runner tiers, permissions and pinning rules are decided once.

## Who does it

**Both**

CLAUDE.md section 6: a CI workflow needs an ADR and a controls row; accepting an ADR is the owner's.

- Claude Code: drafts the ADR and row.
- Owner: accepts it.

## Definition of done

- [ ] An accepted ADR and a controls row.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Managed-repo workflows (decision)
- Security invariant(s): S7.
