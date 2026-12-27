---
id: T-084
title: "Run the M0 exit test on the real host"
status: in_progress
priority: P0
produces: []
blocked_by: [T-078, T-079, T-083, T-080, T-081, T-082, T-031, T-033, T-034, T-036, T-040, T-042, T-044, T-046, T-048, T-050, T-054, T-057, T-059, T-067, T-070, T-075, T-076]
updated: 2026-12-27
roadmap: "M0 — Hardening / Exit test"
---

# T-084 — Run the M0 exit test on the real host

## Goal

S1, S2, S7, S9 and S11 are proven on the host, not just in CI.

## Who does it

**Human required**

Running an exit test on the real host is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] All five rows print the expected result.
- [ ] The output (no host names or IPs) is summarised here.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: M0 Exit test (run)
- 2026-12-25: First run on a host, reported by the owner: 5 of 6 passed. The App token was revoked at the end. **The exit test has not passed**, because S9 is missing.

| Line | Result | What the script reported |
| --- | --- | --- |
| S1 | PASS | `claude-svc` refused the one file (the planted canary) and the folder, in the job unit and outside it |
| S2 | PASS | Other host and raw IP refused (403, and dropped when direct); model API answered (3864 tokens in, 4 out) |
| S5 (early) | PASS | App not installed on the POLARIS repo; a push to `main` refused |
| S7 | PASS | Workflow push and check-run POST refused for lack of permission |
| S9 | FAIL, then deferred | Could not read the scan file. No scan has been judged (T-081) |
| S11 | PASS | Nine verbs listed; an extra argument and another command refused |

- 2026-12-25: After-run checks. The newest commit on the POLARIS repo's `main` was checked from a Claude Code session and is not the probe commit. A leftover `polaris-m0-probe-` branch in the managed repo has not been reported as checked.
- 2026-12-27: after-run tidy-up, reported by the owner: no scan running, scan files deleted on the
  owner's computer and on the host, and no `polaris-m0-probe-` branch in the managed repo.
  The newest POLARIS `main` history holds no probe commit (checked from a Claude Code session).
- 2026-12-27: the owner chose to keep the second (host-only) adapter, against the runbook's "After
  the run", because they use it for SSH (see T-394). S9 stays deferred and unproven.
