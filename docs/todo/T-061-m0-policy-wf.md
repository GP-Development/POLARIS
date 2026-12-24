---
id: T-061
title: "Write the policy.yml workflow skeleton for managed repos"
status: done
priority: P0
produces: [templates/managed-repo/.github/workflows/policy.yml, tests/unit/test_managed_repo_templates.py, docs/security/controls.md]
blocked_by: [T-029]
updated: 2026-12-24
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

- [x] `permissions: contents: read`, no `pull_request_target`, actions pinned by full SHA.
- [x] An ADR records the design.
- [x] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [x] `docs/security/controls.md` has a row for this control naming S6 and its test.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `policy.yml` with its rules inline
- Security invariant(s): S6.
- Owner decision 2026-12-24: sign-off for the T-062 to T-065 rules is a ruleset bypass, not workflow code (ADR 0025). No actions are used, so there is nothing to pin.
- 2026-12-24: built (template and tests). No rules yet. Not run on GitHub; first exercised at T-067.
- 2026-12-24: merged; all three CI checks passed on the PR. Done means the frame exists: it enforces nothing until T-062 to T-066 add rules and T-067 installs it.
- For T-066: gitleaks needs its own job and a ruleset with no bypass (ADR 0025).
