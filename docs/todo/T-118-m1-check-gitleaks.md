---
id: T-118
title: "Add the gitleaks-on-the-range collect-time check"
status: not_started
priority: P0
produces: [polaris/verify/checks.py, tests/unit/test_verify_gitleaks.py, docs/runbook.md, docs/security/controls.md]
blocked_by: [T-111]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-118 — Add the gitleaks-on-the-range collect-time check

## Goal

No secret in the agent's commit range reaches GitHub.

## Who does it

**Both**

gitleaks on the host is a new binary (a dependency, the owner's call) that the owner installs.

- Claude Code: writes the check and test.
- Owner: approves and installs the pinned gitleaks on the host.

## Definition of done

- [ ] A planted fake `sk-ant-` string is rejected before push (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S4 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: the eight checks: gitleaks on the range
- Security invariant(s): S4.
