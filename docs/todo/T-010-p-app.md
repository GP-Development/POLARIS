---
id: T-010
title: "Register the GitHub App with the exact permission set"
status: not_started
priority: P0
produces: []
blocked_by: []
updated: 2026-12-02
roadmap: "Stage P — Prepare (no code)"
---

# T-010 — Register the GitHub App with the exact permission set

## Goal

POLARIS has a GitHub identity that can do only what the roadmap allows.

## Who does it

**Human required**

Registering a GitHub App is named as human-only (third-party account and credential).

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] Contents RW, Pull requests RW, Checks/Actions R, Metadata R, Variables W.
- [ ] Workflows, Checks-write, Statuses-write and Administration are None.
- [ ] The permission screen was re-read after saving.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Create the GitHub App: Contents RW, Pull requests RW, ... Administration all None.
- Security invariant(s): S7.
