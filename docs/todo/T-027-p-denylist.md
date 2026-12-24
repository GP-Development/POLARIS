---
id: T-027
title: "Create the local identity denylist outside the repo"
status: done
priority: P0
produces: []
blocked_by: []
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-027 — Create the local identity denylist outside the repo

## Goal

The pre-commit hook can block real identifying data.

## Who does it

**Human required**

It holds the real names, hosts and IDs that must never be committed (S12); Claude Code must never read or write it.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [x] `~/.config/polaris/denylist.txt` exists on the owner's machine, one entry per line.
- [x] It is not inside any repo.
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Create the local denylist at `~/.config/polaris/denylist.txt` (outside the repo)
- Security invariant(s): S12.
- 2026-12-24: the owner reported this complete. The boxes rest on that report; Claude Code did not verify it.
