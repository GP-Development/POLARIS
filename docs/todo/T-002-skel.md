---
id: T-002
title: "Create the Python project skeleton and tool config"
status: not_started
priority: P0
produces: [pyproject.toml, polaris/__init__.py, docs/adr/README.md]
blocked_by: [T-087]
updated: 2026-12-02
roadmap: "Build approach"
---

# T-002 — Create the Python project skeleton and tool config

## Goal

An importable `polaris` package laid out as the roadmap's Repository layout says, with ruff, mypy --strict and pytest configured.

## Who does it

**Both**

The roadmap's Build approach implies a package, `pyproject.toml` and tool settings, and every dependency is the owner's call (CLAUDE.md section 2).

- Claude Code: writes the skeleton, the tool config and the dependency ADR.
- Owner: approves or refuses each dependency and accepts the ADR.

## Definition of done

- [ ] `polaris/` has the sub-packages named in the roadmap's Repository layout.
- [ ] `ruff check`, `mypy --strict` and the unit tests pass on the empty package.
- [ ] An ADR records the tool settings, and each new dependency has why, what it replaces, licence and maintenance state.
- [ ] The skeleton ships with the pre-commit identity hook wired and documented.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Build approach table (implied; not a box)
- Owner decision 2026-12-02: include as Both (A1); the skeleton ships with the pre-commit identity hook.
