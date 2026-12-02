---
id: T-017
title: "Create one OpenRouter key per role"
status: not_started
priority: P0
produces: []
blocked_by: []
updated: 2026-12-02
roadmap: "Stage P — Prepare (no code)"
---

# T-017 — Create one OpenRouter key per role

## Goal

Reviewer, triage, PM and research each use their own key, so a leak or runaway spend is contained to one role.

## Who does it

**Human required**

Creating credentials on a third-party account.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] Four keys exist, named by role only.
- [ ] Each is in the password manager.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Create one OpenRouter key per role (reviewer, triage, PM, research)
