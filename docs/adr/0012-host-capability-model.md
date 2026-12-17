# 0012 — Host capability model and interruption tolerance

- Status: proposed
- Date: 2026-12-17
- Roadmap step: Host capability model (roadmap amendment A1); lands across M0 to M4 as the roadmap's "Where this lands in the stages" table lists

## Context

The roadmap assumed one always-on cloud VM with SSH as its only inbound port. Other
hosts are now being considered: a part-time VM that is shut down and resumed, with
outbound-only networking; the same disk image moved between machines with different
resources; hosts with a metered egress budget; and hosts whose own OS could serve a
local model. Separately, any host (cloud included) can reboot or lose its network, and
the roadmap's timers (dwell limits, a 24 h approval expiry, nightly work) did not say
what happens across such a gap. Constraints: S1 to S12 must not change, the stage order
must not change, no inbound port may be added, and core code must not learn about
specific providers, hypervisors or machines.

## Decision

1. **Generalize, do not fork.** The instance config declares host capabilities
   (`availability`, `local_inference`, resource budgets, egress budget,
   `verify_execution`). The reconciler reads them, with measured values, as facts. Core
   code tests capabilities, never profile or provider names. Host differences live only
   in the config and in host profiles under `deploy/system/`, whose systemd drop-ins may
   change resource settings only.
2. **Two clocks.** Awake time (built from reconciler ticks, gaps recorded as `host_gap`
   events) for timers that measure POLARIS waiting on itself; wall time for deadlines
   others keep and for security expiries. The per-timer table is in the roadmap. The
   first reconcile pass after a gap re-reads all facts before any timeout fires.
3. **Catch-up, once.** Overdue periodic work runs once on the next boot, after the first
   pass and after kill switches.
4. **Explicit drain.** A drain stops new work and new side effects; a job that cannot
   finish is cancelled as `host-shutdown`, which uses no repair attempt. No new state.
5. **Clock gate.** Time-dependent actions wait for a synchronized clock after a gap.
6. **Optional local model provider** behind the existing routing, for classification,
   digest, triage and an advisory reviewer pre-screen only; fallback only when declared
   and always logged. Interface only in v1.
7. **Verify execution** as a capability-gated, no-network sandbox step before publish;
   an early filter, never a replacement for CI or the merge function.

The approval card expiry decision (expire and re-issue, recommended) stays open until
the owner rules on roadmap open question Q1.

## Alternatives considered

| Option | Why not |
| --- | --- |
| A separate fork or branch per host type | Two codebases drift; each security fix must be made twice. |
| Profile checks (`if profile == ...`) in core code | Scatters host knowledge; every new host touches core logic; hard to test as a matrix. |
| One clock (wall time) for every timer | A host-off weekend would push every waiting task into NEEDS_HUMAN on boot. |
| One clock (awake time) for every timer | Security expiries and external deadlines would stretch in real time; a token could stay valid for days (weakens S8). |
| Silent fallback between model providers | Hides cost, quality and data-policy changes; M3b already forbids it. |
| Local model reachable by the job agent | Adds an egress path outside the proxy allowlist (breaks S2). |
| Replay every missed nightly run on boot | Wastes tokens and egress; one coalesced run covering the gap gives the same information. |

## Security impact

S1 to S12 are unchanged and host-independent; the same invariant tests run on every
profile. Points that touch them:

- **S2:** the local inference endpoint is never in the proxy allowlist, never forwarded
  onto the VM's loopback, and is reachable only by the orchestrator. The existing three
  egress layers already block the job agent from it.
- **S1:** profile drop-ins may not change any sandbox, user or network setting of the job
  unit; a static test enforces this when M0's profile layout is built. Verify execution
  runs with no credentials and no network.
- **S3:** verify execution uses a checkout POLARIS makes from its own mirror, never the
  agent's `work/` folder.
- **S8:** the approval expiry stays on wall time (recommended); a tap is judged when
  processed; an expired token is never re-opened, even after a backward clock jump.
- **S9:** no profile adds an inbound port. An outbound-only host has none. A relay
  tunnel, if used, carries SSH only (open question Q5).
- **S10:** kill switches still call no model, and are applied first after a gap. While
  the host is off they cannot act; the roadmap says so and lists the owner's
  out-of-band stops.
- **New trust boundary:** the host OS that serves a local model is outside POLARIS's
  control. What is sent there is treated as leaving the VM.
- **Cloned disks:** a clone carries the database, secrets and identity. The lease does
  not protect against two live copies. A retired copy stays cold, or is re-keyed and
  re-identified before reuse.

## Consequences

Easier: running POLARIS on more than one kind of host without code changes; correct
behaviour after any reboot or outage, cloud included; a capability-matrix test suite.
Harder: every timer needs a recorded pause-or-expire decision; the reconciler must track
awake time and gaps; more tests (fake clock, matrix, migration). Revisit if a host needs
an inbound port, if GPU compute becomes available inside the guest, or if a real need for
local inference beyond the cheap call classes appears.
