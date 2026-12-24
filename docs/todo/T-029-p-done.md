---
id: T-029
title: "Sign off Stage P: every credential exists with the narrowest scope"
status: not_started
priority: P0
produces: []
blocked_by: [T-007, T-009, T-011, T-012, T-013, T-015, T-016, T-018, T-024, T-025, T-026, T-028]
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-029 — Sign off Stage P: every credential exists with the narrowest scope

## Goal

M0 can start: 'Every credential exists, is stored in the owner's password manager and has the narrowest scope'.

## Who does it

**Human required**

Marking a stage done is the owner's (CLAUDE.md section 1).

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] Every Stage P TODO is done.
- [ ] Each secret has one home off the host (password manager) and none in chat, history or env vars.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Stage P intro and Security note (stage gate)
- 2026-12-24: owner ruling (ADR 0021): T-020 to T-022 are deferred and are not required for this sign-off.
