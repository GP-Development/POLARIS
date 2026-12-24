---
id: T-393
title: "Protect main with a branch ruleset"
status: not_started
priority: P0
produces: []
blocked_by: []
updated: 2026-12-24
roadmap: "M0 — Hardening / GitHub and repo controls (in each managed repo)"
---

# T-393 — Protect main with a branch ruleset

## Goal

Nobody can push or force-push straight to `main` of this repository, or delete it.

## Who does it

**Human required**

Repository settings are a third-party account action.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] A branch ruleset on the default branch is Active with an empty bypass list.
- [ ] It restricts deletions, blocks force pushes and requires a pull request, with 0 required approvals.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Security invariant(s): S6.
- Found 2026-12-24: `main` had no branch protection and no rulesets.
- Steps (browser): Settings, Rules, Rulesets, New branch ruleset. Name `protect-main`, Enforcement Active, empty Bypass list, target the default branch, tick Restrict deletions, Block force pushes and Require a pull request before merging (0 approvals), then Create.
- Code owner review is not required here while PRs are opened under the owner's account, because authors cannot approve their own PRs.
- Once applied, add the `docs/security/controls.md` row and the runbook step in a PR.
