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
   `verify_execution`, `fencing`). The reconciler reads them, with measured values, as facts. Core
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
7. **Verify execution** as a capability-gated, no-network sandbox step before publish,
   under its own no-login account; interface in the M1 publish gate, runner at M4; an
   early filter, never a replacement for CI or the merge function.
8. **Approval cards** (owner ruling Q1, 2026-12-16): the 24 h counts awake time, with a
   7-day wall-time cap; an expired card is re-issued with a new token, never extended.
9. **Startup merge verification** (Q4): every merge in `merge_pending_verification` is
   checked on every boot, on every profile, before new work starts; the drain waits for a
   post-merge verdict, bounded by a timeout.
10. **Fencing epoch** (Q6) on profiles with a relay: the publish gate refuses a
    superseded epoch; only an owner action registers a new epoch; fail closed.
11. **Waiting commands** (Q7) by class with TTLs; **evaluation windows** (Q8) in active
    host-hours plus a minimum decision count, whichever completes later; **egress** (Q9)
    in priority tiers (the first threshold starts the defer tier, the second stops new
    jobs, the nightly backup is essential) with notices at thresholds; **caches** at
    M0/M1 and the **index** at M3b (Q2); **S9** on outbound-only profiles as a
    three-part scripted check (Q5). SSH on those profiles arrives over an outbound
    tunnel to a relay, or through a localhost-only forward on NAT with no relay
    (clarified 2026-12-19); the second declares `fencing = "none"`.

The owner's rulings on Q1 to Q9 are recorded in the roadmap section "Owner rulings on
the open questions (2026-12-16)", with the details this record had to fill in.

## Alternatives considered

| Option | Why not |
| --- | --- |
| A separate fork or branch per host type | Two codebases drift; each security fix must be made twice. |
| Profile checks (`if profile == ...`) in core code | Scatters host knowledge; every new host touches core logic; hard to test as a matrix. |
| One clock (wall time) for every timer | A host-off weekend would push every waiting task into NEEDS_HUMAN on boot. |
| One clock (awake time) for every timer | Security expiries and external deadlines would stretch in real time; a token could stay valid for days (weakens S8). |
| Approval expiry on wall time only (the first recommendation) | Punishes a part-time host: most cards would expire while it is off. The 7-day cap keeps the security bound. |
| Refusing auto-merge on part-time hosts | Rejected by the owner (Q4); startup verification covers the risk on every profile. |
| A boot registers a new fencing epoch | A stale copy booting later would fence out the live one. |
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
- **S8:** the approval pauses while the host is off but has a 7-day wall-time cap, so a
  token's real lifetime stays bounded; a tap is judged when processed; an expired token
  is never re-opened, even after a backward clock jump. Stale state-changing commands
  need a fresh confirm.
- **S9:** no profile adds an externally reachable inbound port. An outbound-only host has
  none. A relay tunnel, if used, carries SSH only (Q5). Without a relay, a localhost-only
  forward on NAT carries SSH, and the S9 check asks that `sshd` is reachable only through
  the declared path, never on an externally routed interface.
- **S10:** kill switches still call no model, and are applied first after a gap. While
  the host is off they cannot act; the roadmap says so and lists the owner's
  out-of-band stops. With an emergency stop in force, startup merge verification opens
  no revert PR.
- **Accepted residue (Q4):** between a red merge and the next boot, `main` may be red
  and unobserved. Bounded: no new work builds on it and the response runs on return.
- **Relay (Q5, Q6):** a new trust boundary. Whoever controls it can reach the host's SSH
  port (key-only SSH still protects it) and can block publishing (fail closed), but
  cannot make a stale copy publish without also forging the epoch answer.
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
