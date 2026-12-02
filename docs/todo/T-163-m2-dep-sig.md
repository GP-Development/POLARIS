---
id: T-163
title: "Verify the release commit's signature"
status: not_started
priority: P0
produces: [polaris/deploy/gates.py, tests/unit/test_deploy_gates.py, docs/runbook.md, docs/security/controls.md]
blocked_by: [T-159]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-163 — Verify the release commit's signature

## Goal

Only commits signed by the owner's key deploy.

## Who does it

**Both**

The roadmap says 'signature verified' but not which scheme or key; the owner's signing key and allowed-signers file live on the host.

- Claude Code: writes the check, test and ADR.
- Owner: chooses the scheme, installs the allowed-signers file.

## Definition of done

- [ ] An unsigned or wrongly signed fixture is refused.
- [ ] An ADR records the scheme.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S5 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: signature verified
- Security invariant(s): S5.
- Owner decision 2026-12-02: a Both TODO with an ADR (Q7). The ADR must say: if step 8 gates the deploy pull, verify the GitHub web-flow signature plus an API check that the PR was merged by the owner; if it checks downloaded artifacts, use the publisher's signature with a pinned key.
