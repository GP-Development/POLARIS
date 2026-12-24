---
id: T-018
title: "Set a hard credit limit on each OpenRouter key"
status: done
priority: P0
produces: []
blocked_by: [T-017]
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-018 — Set a hard credit limit on each OpenRouter key

## Goal

No role can spend past its budget even if POLARIS misbehaves.

## Who does it

**Human required**

Spending limits come from the instance budget in the private plan.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [x] Each key shows a hard credit limit taken from the instance budget.
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: each with a hard credit limit from the instance budget.
- 2026-12-24: the owner reported this complete. The boxes rest on that report; Claude Code did not verify it.
