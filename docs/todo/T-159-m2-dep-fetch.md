---
id: T-159
title: "Fetch releases with the read-only deploy key"
status: not_started
priority: P0
produces: [polaris/deploy/fetch.py, tests/integration/test_deploy.py, docs/runbook.md]
blocked_by: [T-158, T-013]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-159 — Fetch releases with the read-only deploy key

## Goal

Self-deploy can read the POLARIS repo and can never push to it.

## Who does it

**Both**

The code is repo work; the deploy key is a credential the owner puts on the host.

- Claude Code: writes the fetch code and runbook step.
- Owner: installs the key.

## Definition of done

- [ ] Fetch works with a fixture remote.
- [ ] The owner has installed the key file 0600 `polaris`.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S5 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: fetch with the read-only deploy key
- Security invariant(s): S5.
