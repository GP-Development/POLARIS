---
id: T-005
title: "Run ruff, mypy, gitleaks and pip-audit in CI"
status: not_started
priority: P0
produces: [.github/workflows/code-check.yml, docs/security/controls.md]
blocked_by: [T-002]
updated: 2026-12-02
roadmap: "Build approach"
---

# T-005 — Run ruff, mypy, gitleaks and pip-audit in CI

## Goal

Every PR is linted, type-checked and scanned for secrets and vulnerable dependencies before review.

## Who does it

**Both**

Build approach row 'Lint and scans'. A new CI job and new scanners are supply-chain surface the owner decides on (CLAUDE.md section 6).

- Claude Code: writes the workflow, its ADR and the controls row.
- Owner: accepts the ADR and approves the scanners as dependencies.

## Definition of done

- [ ] The workflow has a `permissions:` block with `contents: read` and pins every action by full SHA.
- [ ] A planted fake secret in a test branch fails the job.
- [ ] An ADR and a controls row describe the job.
- [ ] It runs ruff, mypy, gitleaks and pip-audit.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S12 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Build approach table: Lint and scans row
- Security invariant(s): S12.
- Owner decision 2026-12-02: CI actions pinned by SHA, plus gitleaks and pip-audit (A1).
