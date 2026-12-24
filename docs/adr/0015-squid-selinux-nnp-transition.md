# 0015 — Allow Squid to enter its SELinux domain under NoNewPrivileges

- Status: proposed
- Date: 2026-12-24
- Roadmap step: M0, "Egress proxy and job unit" (T-386)

## Context

On a RHEL-compatible 9 host with SELinux `Enforcing`, Squid did not start at runbook step 8.
The Squid drop-in sets `NoNewPrivileges=yes` (ADR 0003). Under no-new-privileges, SELinux
moves a process to another domain only if policy grants `process2 nnp_transition` between
the two domains (or the new domain is a bounded subset of the old one). The owner's host
showed both refused for `init_t` to `squid_t`. Squid stayed in `init_t`, could not create
its PID file and exited.

## Decision

Keep `NoNewPrivileges=yes` and install one local CIL module,
`deploy/system/selinux/polaris_squid_nnp.cil`, holding exactly one rule:
`(allow init_t squid_t (process2 (nnp_transition)))`. The owner installs it with
`semodule -i` in runbook step 8. No domain is permissive and SELinux stays `Enforcing`.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Remove `NoNewPrivileges=yes` | Squid could again gain rights through a setuid program if it were taken over. |
| Disable SELinux, or make SELinux or `squid_t` permissive | Removes the confinement this fix is meant to keep. |
| `audit2allow` output | It would allow whatever was denied, including `init_t` creating Squid's files. That treats the symptom and leaves Squid in the wrong domain. |
| A `.te` module built with `checkmodule` or `selinux-policy-devel` | Needs build tools on the host. `semodule` compiles CIL itself and is part of the base system. |

## Security impact

S2. The rule lets a process move from `init_t` into the confined domain `squid_t` although
no-new-privileges is set. It grants no file, network or capability right. It is host-wide:
any `init_t` service with `NoNewPrivileges` that executes Squid's program enters `squid_t`.
Without it the egress proxy does not run at all. The nftables rule still drops the agent's
other traffic, but the agent then has no permitted way out.

## Consequences

- One more thing to install and undo in step 8. The module persists across reboots.
- CI has no RHEL policy. Tests pin the file's content and the runbook text. The rule was
  compiled once by hand against a stub policy, which checks its syntax only. Whether Squid
  starts, and whether `squid_t` needs more under this setup, is **unproven until the owner
  runs step 8**. Each further denial needs its own decision.
- `polaris-job@.service` also sets `NoNewPrivileges=yes` and may meet the same block when
  M1 step 5 gives it a real `ExecStart`. If stock policy does not grant the transition, the
  job may run on in `init_t` without failing. M1 step 5 must check the job process's domain.
  This ADR does not change that unit.
- Revisit if the stock policy grants the transition itself, or if the drop-in changes.
