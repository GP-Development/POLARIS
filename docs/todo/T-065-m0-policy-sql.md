---
id: T-065
title: "Add the risky-SQL-in-migrations rule to policy.yml"
status: done
priority: P0
produces: [templates/managed-repo/.github/workflows/policy.yml, tests/unit/test_managed_repo_templates.py, docs/security/controls.md, docs/adr/0027-policy-content-rules.md]
blocked_by: [T-061]
updated: 2026-12-25
roadmap: "M0 — Hardening / GitHub and repo controls (in each managed repo)"
---

# T-065 — Add the risky-SQL-in-migrations rule to policy.yml

## Goal

policy.yml fails a PR that contains risky SQL in migrations unless the owner signs off.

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

- Roadmap line covered: `policy.yml` rules: risky SQL in migrations
- Security invariant(s): S6.
- Owner decision 2026-12-25: strict keyword matching, comments included (ADR 0027).
- 2026-12-25: PR 35 merged; all three CI checks passed on it, with the tests for this item run in CI. Done means it is in the template: it blocks nothing until T-067 installs it.
