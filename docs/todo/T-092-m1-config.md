---
id: T-092
title: "Build the pydantic config model loaded from /etc/polaris/config.toml"
status: not_started
priority: P0
produces: [polaris/config.py, tests/unit/test_config.py]
blocked_by: [T-002]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-092 — Build the pydantic config model loaded from /etc/polaris/config.toml

## Goal

POLARIS reads one validated config file and refuses unknown keys.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] An unknown key fails loading.
- [ ] Tests use a fictional config in a temp folder.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Config — pydantic model loaded from `/etc/polaris/config.toml`; unknown keys rejected.
