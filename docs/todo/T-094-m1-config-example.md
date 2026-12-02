---
id: T-094
title: "Document every M1 config key in config.example.toml"
status: not_started
priority: P0
produces: [config.example.toml, tests/unit/test_config.py]
blocked_by: [T-092]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-094 — Document every M1 config key in config.example.toml

## Goal

The owner can write the real config from a commented, fictional example.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Every key in the model appears in the example with a comment.
- [ ] A test loads the example through the model.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Config (CLAUDE.md section 4: every config key in config.example.toml)
