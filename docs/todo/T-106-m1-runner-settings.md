---
id: T-106
title: "Write the agent's in/settings.json permission file"
status: not_started
priority: P0
produces: [polaris/executor/settings_template.py, tests/unit/test_runner.py, docs/security/controls.md]
blocked_by: [T-101]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-106 — Write the agent's in/settings.json permission file

## Goal

The agent's own permission rules are generated, reviewed and identical for every job.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The generated file denies reading secrets and network tools.
- [ ] A test pins its content.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming defence in depth for S1, S2 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `--settings in/settings.json`
- Security invariant(s): defence in depth for S1, S2.
