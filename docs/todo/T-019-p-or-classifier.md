---
id: T-019
title: "Create a dedicated classifier OpenRouter key capped at about $1 a month"
status: done
priority: P1
produces: []
blocked_by: []
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-019 — Create a dedicated classifier OpenRouter key capped at about $1 a month

## Goal

M3 free-text classification has its own tiny, capped key, separate from the four role keys.

## Who does it

**Human required**

Creating a credential and setting its limit are the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [x] A key named for the classifier role exists with a hard limit of about $1 a month.
- [x] It is in the password manager only.
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: (owner decision Q4; supports M3 step 4 Free text)
- Owner decision 2026-12-02: free text uses a dedicated classifier key capped at about $1 a month (plan question Q4).
- 2026-12-24: the owner reported this complete. The boxes rest on that report; Claude Code did not verify it.
