---
id: T-066
title: "Add gitleaks with a custom sk-ant- rule to the managed-repo policy"
status: done
priority: P0
produces: [templates/managed-repo/.gitleaks.toml, templates/managed-repo/.github/workflows/policy.yml, tests/unit/test_managed_repo_templates.py, docs/security/controls.md, docs/adr/0028-gitleaks-in-managed-repos.md]
blocked_by: [T-061]
updated: 2026-12-25
roadmap: "M0 — Hardening / GitHub and repo controls (in each managed repo)"
---

# T-066 — Add gitleaks with a custom sk-ant- rule to the managed-repo policy

## Goal

An Anthropic API key pattern is caught in every managed-repo PR.

## Who does it

**Both**

gitleaks is a new tool (dependency, the owner's call) and runs in managed repos.

- Claude Code: writes the config and test.
- Owner: approves gitleaks as a dependency and installs the config.

## Definition of done

- [x] A planted fake `sk-ant-` string fails the job.
- [x] gitleaks is pinned by version and checksum.
- [x] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [x] `docs/security/controls.md` has a row for this control naming S4, S12 and its test.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: plus `gitleaks` with a custom `sk-ant-` rule.
- Security invariant(s): S4, S12.
- Owner approved gitleaks 8.30.1 as a dependency on 2026-12-25 (ADR 0028). The config test passes locally with the real binary; not run on GitHub until T-067.
- 2026-12-25: PR 35 merged; all three CI checks passed on it, with the tests for this item run in CI. Done means it is in the template: it blocks nothing until T-067 installs it.
