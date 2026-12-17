---
id: T-069
title: "Add the merge_mode key to config.example.toml"
status: not_started
priority: P0
produces: [config.example.toml, tests/unit/test_repo_hygiene.py]
blocked_by: [T-029]
updated: 2026-12-17
roadmap: "M0 — Hardening / GitHub and repo controls (in each managed repo)"
---

# T-069 — Add the merge_mode key to config.example.toml

## Goal

Every managed repo has a documented `merge_mode` of `api` or `github-auto-merge`.

## Who does it

**AI only**

A config key with a comment in a PR (CLAUDE.md section 4); the pydantic validation that proves it lands in M1.

## Definition of done

- [ ] `config.example.toml` has a per-repo `merge_mode` with a comment and fictional repo names.
- [ ] `config.example.toml` is removed from the PLANNED list in `test_repo_hygiene.py`.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `merge_mode` recorded per repo in instance config
- 2026-12-17: `config.example.toml` now exists as a commented design sketch (roadmap amendment A1, T-383), and it is no longer in PLANNED. This TODO still adds the first real key, `merge_mode`.
