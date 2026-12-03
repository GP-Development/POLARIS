---
id: T-011
title: "Install the GitHub App on managed repos only"
status: done
priority: P0
produces: []
blocked_by: [T-010]
updated: 2026-12-03
roadmap: "Stage P — Prepare (no code)"
---

# T-011 — Install the GitHub App on managed repos only

## Goal

The App cannot touch any repo that POLARIS does not manage, including the POLARIS repo.

## Who does it

**Human required**

Installing an App is a third-party account action.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [x] The installation lists only managed repos ('Only select repositories').
- [x] The POLARIS repo is not in the list.
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Install on managed repos only.
- Security invariant(s): S5, S7.
- Owner reported done on 2026-12-03 (not verified by Claude): the App was installed with "Only select repositories", on managed repos only. The POLARIS repo is not in the list.
