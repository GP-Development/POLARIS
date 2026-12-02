---
id: T-067
title: "Install CODEOWNERS and policy.yml in each managed repo"
status: not_started
priority: P0
produces: []
blocked_by: [T-060, T-062, T-063, T-064, T-065, T-066]
updated: 2026-12-02
roadmap: "M0 — Hardening / GitHub and repo controls (in each managed repo)"
---

# T-067 — Install CODEOWNERS and policy.yml in each managed repo

## Goal

The controls actually run on the repos POLARIS will touch.

## Who does it

**Human required**

Configuring managed repos and their required checks is a third-party account action.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] Each managed repo has both files and policy.yml is a required check where the plan allows.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: GitHub and repo controls (in each managed repo)
- Security invariant(s): S6.
