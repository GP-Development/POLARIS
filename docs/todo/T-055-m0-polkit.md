---
id: T-055
title: "Write the polkit rule letting polaris start and stop job units only"
status: done
priority: P0
produces: [deploy/system/polkit/50-polaris-jobs.rules, tests/unit/test_host_config_static.py, tests/unit/test_host_config_parsers.py, docs/runbook.md, docs/security/controls.md, docs/adr/0010-polkit-rule-choices.md, docs/architecture/data-flow.md]
blocked_by: [T-029]
updated: 2026-12-24
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-055 — Write the polkit rule letting polaris start and stop job units only

## Goal

The orchestrator can manage job units without sudo, and nothing else.

## Who does it

**Both**

A `deploy/system/` file the owner applies.

- Claude Code: writes the rule and its test.
- Owner: applies it (see the install TODO).

## Definition of done

- [x] The rule allows start and stop of `polaris-job@*.service` for user `polaris` only.
- [x] A test shows any other unit or verb is not matched.
- [x] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [x] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [x] `docs/security/controls.md` has a row for this control naming S1, S11 and its test.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: polkit rule: `polaris` may start/stop only `polaris-job@*.service`
- Security invariant(s): S1, S11.
- 2026-12-24: the owner reported that they reviewed the files and runbook text and accept them. CI passed on the merged commits.
