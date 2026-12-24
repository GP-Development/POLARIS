---
id: T-060
title: "Write the CODEOWNERS template for managed repos"
status: done
priority: P0
produces: [templates/managed-repo/CODEOWNERS, tests/unit/test_managed_repo_templates.py, docs/security/controls.md]
blocked_by: [T-029]
updated: 2026-12-24
roadmap: "M0 — Hardening / GitHub and repo controls (in each managed repo)"
---

# T-060 — Write the CODEOWNERS template for managed repos

## Goal

Changes to `.github/`, `tests/acceptance/`, benchmark paths, `CLAUDE.md` and `docs/polaris/` ask for the owner's review.

## Who does it

**Both**

The file goes into each managed repo, which only the owner configures; on GitHub Free it is advisory.

- Claude Code: writes the template and its test.
- Owner: adds it to each managed repo.

## Definition of done

- [x] The template covers every listed path.
- [x] A test checks each path is present.
- [x] The same test runs the S12 identity scan over everything in `templates/` (fictional names only).
- [x] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [x] `docs/security/controls.md` has a row for this control naming S6 and its test.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `CODEOWNERS` covering `.github/`, `tests/acceptance/`, ...
- Security invariant(s): S6.
- Owner decision 2026-12-02: managed-repo files live in `templates/managed-repo/` with a test, and that test also runs the S12 identity scan over the templates (Q2).
- Owner decisions 2026-12-24:
  - The template uses the placeholder `@example-owner`. A real handle goes only into each managed repo's copy (T-067).
  - `benchmark paths` means `/benchmarks/`.
  - Beyond the roadmap, the template also covers `/.claude/`, `/.gitleaks.toml` and `/.gitleaksignore`, so an agent cannot loosen its own hooks or the secret scan unreviewed. Record this in an ADR in the PR that builds the template.
  - The controls row says the control is advisory until a ruleset requires code owner review.
  - Require code owner review in a managed repo only once its PRs are opened by the POLARIS GitHub App: an author cannot approve their own PR.
  - Before POLARIS itself becomes a managed repo (M7), decide how its CODEOWNERS names the owner without breaking S12.
- Owner decision 2026-12-24 (at plan approval): use `.claude/` (any depth) instead of `/.claude/`, and add `/.mcp.json` (ADR 0024).
- 2026-12-24: merged; CI passed. Built: the template and its test. Adding it to each managed repo is T-067; until then, and without a code owner ruleset there, it blocks nothing.
