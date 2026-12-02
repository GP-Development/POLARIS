---
id: T-147
title: "Hold a leases row with a 30 s heartbeat so a second instance exits"
status: not_started
priority: P0
produces: [polaris/db/lease.py, tests/integration/test_lease.py]
blocked_by: [T-145]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-147 — Hold a leases row with a 30 s heartbeat so a second instance exits

## Goal

There is only ever one writer.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A second instance exits while the first heartbeats; it takes over after expiry.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: a `leases` row with a 30 s heartbeat makes a second instance exit.
