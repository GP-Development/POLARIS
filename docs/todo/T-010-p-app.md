---
id: T-010
title: "Register the GitHub App with the exact permission set"
status: done
priority: P0
produces: []
blocked_by: []
updated: 2026-12-03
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

- [x] Contents RW, Pull requests RW, Checks/Actions R, Metadata R, Variables W.
- [x] Workflows, Checks-write, Statuses-write and Administration are None.
- [x] The permission screen was re-read after saving.
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Create the GitHub App: Contents RW, Pull requests RW, ... Administration all None.
- Security invariant(s): S7.
- Owner reported done on 2026-12-03 (not verified by Claude): the GitHub App was registered with Contents RW, Pull requests RW, Actions R, Checks R, Metadata R and Variables W. Workflows, Checks-write, Statuses-write and Administration are at No access. The owner re-read the permission screen after saving.
