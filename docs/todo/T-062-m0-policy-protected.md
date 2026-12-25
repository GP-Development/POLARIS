---
id: T-062
title: "Add the protected-paths rule to policy.yml"
status: done
priority: P0
produces: [templates/managed-repo/.github/workflows/policy.yml, tests/unit/test_managed_repo_templates.py, docs/security/controls.md, docs/adr/0026-protected-paths-matching.md]
blocked_by: [T-061]
updated: 2026-12-25
roadmap: "M0 — Hardening / GitHub and repo controls (in each managed repo)"
---

# T-062 — Add the protected-paths rule to policy.yml

## Goal

policy.yml fails a PR that contains protected paths unless the owner signs off.

## Who does it

**Both**

It ships in the managed repo's workflow, which the owner installs.

- Claude Code: writes the rule and the fixture test.
- Owner: installs it in each managed repo.

## Definition of done

- [x] A fixture PR with the change fails the rule; one without passes.
- [x] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [x] `docs/security/controls.md` has a row for this control naming S6 and its test.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `policy.yml` rules: protected paths
- Security invariant(s): S6.
- Owner decision 2026-12-24: same list as `CODEOWNERS`, strict matching, one step with isolated rules, pattern-and-count output (ADR 0026).
- 2026-12-25: built and tested locally. Not run on GitHub; first exercised at T-067. Set `done` after the PR is merged.
- 2026-12-25: PR merged; all three CI checks passed on it. Done means the rule is in the template: it blocks nothing until T-067 installs it.
