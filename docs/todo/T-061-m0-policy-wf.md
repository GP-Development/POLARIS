---
id: T-061
title: "Write the policy.yml workflow skeleton for managed repos"
status: not_started
priority: P0
produces: [templates/managed-repo/.github/workflows/policy.yml, tests/unit/test_managed_repo_templates.py, docs/security/controls.md]
blocked_by: [T-029]
updated: 2026-12-02
roadmap: "M0 — Hardening / GitHub and repo controls (in each managed repo)"
---

# T-061 — Write the policy.yml workflow skeleton for managed repos

## Goal

A least-privilege workflow exists that the policy rules plug into.

## Who does it

**Both**

A CI workflow needs an ADR and a controls row the owner decides on (CLAUDE.md section 6), and it runs in managed repos.

- Claude Code: writes the workflow, its ADR and test.
- Owner: accepts the ADR.

## Definition of done

- [ ] `permissions: contents: read`, no `pull_request_target`, actions pinned by full SHA.
- [ ] An ADR records the design.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S6 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `policy.yml` with its rules inline
- Security invariant(s): S6.
