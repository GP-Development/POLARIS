---
doc_id: roadmap
title: "POLARIS build roadmap"
status: authoritative
owns: The reference build plan: stages, steps and exit tests (frozen; progress lives in docs/todo)
update_when: The plan itself changes, or it is reconciled with the private plan
depends_on: []
---

# POLARIS — Build roadmap (v1)

> **Reference only.** Progress is tracked in `docs/todo/` (see `docs/todo/README.md`),
> not here. The boxes below are frozen: do not tick them. Each TODO points at a section
> of this plan with its `roadmap` key, and the check fails if that heading is renamed or
> removed, so keep the headings stable. ADR 0008 records the change.

Last reconciled with private plan: 2026-12-02

**Checkbox rule.** A ticked box (`- [x]`) must end with evidence, checked by
`scripts/check_roadmap.py` in the pre-commit hook and in CI:

- `(test: tests/invariants/test_example.py::test_name)` — a test that exists under
  `tests/`. The `::name` part is optional.
- `(human: what you personally checked)` — for things only the owner can verify
  (credentials, "one traced task explained back"). Only the owner adds this marker;
  Claude Code never ticks a box with it.

The date above is refreshed by the owner each time the roadmap is compared with the
private plan. After 30 days the check warns; a missing or future date fails it.

This is the generic, repo-safe version of the implementation plan. It names no real
project, host, account or budget figure (invariant S12). Instance-specific values
(hostnames, repo names, IDs, runner providers, spending limits) live in the private
plan and in `/etc/polaris/config.toml` on the host.

POLARIS is built in ten gated stages: P, then M0 to M7. Each stage ends with an exit
test you run and one real task you trace with `polaris trace` and explain back without
notes. The next stage does not start until both pass. The core value — describe work
from your phone, get back a verified PR — arrives at M3.

```text
P ─▶ M0 ─▶ M1 ─▶ M2 ─▶ M3 ─▶ M3b ─▶ M4 ─▶ M5 ─▶ M6 ─▶ M7
prep  harden  one job  loop  phone  PM     CI+review shadow auto  planning
                                                          merge
```

Names used below: **the host** (the single VM POLARIS runs on), **admin** (the human's
sudo account), **managed project** (a repo POLARIS works on), **the owner** (the human).

> **A1 (2026-12-17):** "the host" is still one VM and one writer, but it need not be the
> always-on cloud VM. It may be any host profile the instance config declares. The
> always-on cloud VM stays the reference. See "Host capability model".

---

## Build approach

| Concern | Choice | Why |
| --- | --- | --- |
| Language | Python 3.12, `mypy --strict` | Strict typing catches state-machine mistakes early |
| Dependencies | uv; lockfile exported with hashes; installs use `pip --require-hashes` | Hash-checked installs at deploy |
| Database | psycopg 3, raw SQL in numbered `migrations/*.sql`, no ORM | The SQL reviewed is the SQL that runs |
| Schemas | pydantic v2 for config, job files, PM and reviewer JSON | One validator for every model output |
| HTTP | httpx with explicit timeouts; GitHub App JWT via PyJWT | Few dependencies, one wrapper per service |
| CLI | typer: `polaris run`, `trace`, `why`, `migrate`, `reconcile` | One entry point for the owner, systemd and tests |
| Tests | pytest; throwaway PostgreSQL; fakes for GitHub, Telegram, OpenRouter, systemd | The reconciler is tested against recorded reality |
| Lint and scans | ruff, mypy, gitleaks, pip-audit, pre-commit identity hook | S12 enforced before anything is committed |

### Repository layout

```text
polaris/
  core/        reconciler, state machines, timeouts, leases
  executor/    Executor interface + local systemd executor, job runner
  verify/      collect-time checks (bundle, scope, secrets, identity, size)
  github/      App auth, publish, merge function
  ci/          CI provider adapter interface + GitHub Actions adapter
  telegram/    long poller, commands, approval cards
  ai/          model client wrapper, PM, dispatch, reviewer, triage, researcher
  db/          queries, lease, side_effects helpers
  deploy/      self-deploy script and health check
migrations/    0001_init.sql ...
deploy/system/ systemd units, polkit rule, sudoers, proxy allowlist, agent-ops (privileged)
config.example.toml
docs/          plan, architecture, security, ADRs, runbook
tests/         unit, integration, invariants (fictional fixtures only)
```

---

## Host capability model (amendment A1, 2026-12-17)

> **Amendment A1, 2026-12-17.** This section is added; nothing above or below it is
> renamed, renumbered or reordered. Stages still run P, then M0 to M7. Invariants S1 to
> S12 are unchanged. The design record is ADR 0012 (proposed). The owner's rulings on the
> open questions (2026-12-16) are at the end of this section and are written into the text
> above them. Short "A1" notes in the stages below point back here.

### Why

The plan was written for one always-on cloud VM with SSH as its only inbound port. That
stays the **reference deployment**. But nothing in the design needs that to be the only
possible host. The same code should run on other hosts too, and it should stay correct
when any host reboots, loses its network or is switched off for a while. Cloud hosts do
that too, so this is about correctness, not only about other hosts.

The rule is **generalize, do not fork.** One codebase. The instance config says what the
host can do. The code reads those capabilities and adjusts. It never asks which provider,
hypervisor or machine it runs on.

### Deployment profiles (abstract)

| Profile | What it is | What changes |
| --- | --- | --- |
| Reference | One always-on cloud VM, small (2 vCPU / 12 GB class), SSH the only inbound port | Nothing. It behaves exactly as the rest of this roadmap says. |
| Intermittent | A VM that runs part-time. It may be shut down for long periods and resumed later. All network access is outbound-only: NAT networking, with SSH either over a tunnel to an always-on relay or through a localhost-only forward and no relay; no externally reachable inbound ports and no bridged networking. | No separate code path. "Interruption tolerance" below applies to every profile; this value only tells notices and the digest to expect gaps. |
| Migrated | The same VM disk image moved between machines with different resources (fewer vCPUs and less RAM at first, more later). Storage may be HDD or SSD. | Resources are read as facts at boot. See "Migration and cloned disks". |
| Metered egress | Any profile whose outbound data has a monthly budget or cap. | Egress is counted and budgeted. See "Egress budget". |
| Local inference available | A host whose own OS (outside the VM) can serve a local model. | An optional provider behind the model client wrapper. Low priority. See "Model client wrapper". |

These can combine. For example, an intermittent host can also be metered and also have
local inference.

### Capabilities the instance declares

The host declares its capabilities in `/etc/polaris/config.toml` (the shape is sketched in
`config.example.toml`, section `[host]`). The pydantic config model validates them like
every other key.

| Capability | Values | Reference profile |
| --- | --- | --- |
| `availability` | `always_on` or `intermittent` | `always_on` |
| `local_inference` | an endpoint, or `none` | `none` |
| Resource budgets | vCPU, RAM, disk, minimum free disk before a launch | 2 vCPU / 12 GB class; 10 GB free-disk guard (M2 step 6) |
| Egress budget | none, or a monthly data budget with a soft and a hard threshold | none |
| `verify_execution` | `off`, or `on` with resource limits | `off` |
| `fencing` | `relay` (epoch registered with an always-on relay) or `none` | `none` |

Rules for how capabilities are used:

1. **Capabilities are facts, not branches.** The reconciler reads them, together with
   what it measures (actual CPU count, memory, free disk, local provider health), as
   inputs to `reconcile_once()`. Core code tests a capability ("is verify execution
   on?"). It never tests a profile name or a provider name.
2. **Measured beats declared when it is smaller.** If the host has less memory or disk
   than the config declares, the smaller value wins, and `polaris why` says so. This
   covers a disk image moved to a smaller machine.
3. **Host differences live in two places only:** the instance config, and host profiles
   under `deploy/system/`. A profile there may hold systemd drop-ins that change
   **resource** settings only (`MemoryMax`, `CPUQuota`, `TasksMax`, `IOWeight` and
   similar). A static test refuses a drop-in that touches any sandbox or network setting
   of the job unit (`User`, `IPAddress*`, `ProtectSystem`, `ReadWritePaths`,
   `InaccessiblePaths`, `NoNewPrivileges`, capabilities, `HTTPS_PROXY`). So a host profile
   can make a job smaller or larger, but never less contained.
4. **No profile gets weaker controls.** The M0 and later invariant tests are the same on
   every profile. A capability can turn on extra work (local inference, verify
   execution). It can never turn off a check.

### Interruption tolerance (all profiles)

Any host can stop: a planned shutdown, a crash, a reboot after updates, a lost network,
or a VM that is saved and later resumed. The design must stay correct in all of them.

**Two clocks.** The reconciler keeps two kinds of time:

- **Wall time** — the real date and time. Used for deadlines that someone else keeps:
  GitHub token lifetimes, a provider's quota reset, a security expiry, calendar periods.
- **Awake time** — how long the host was actually up and able to act. It is built from
  the reconciler's own ticks: each tick adds the time since the last tick, capped at a
  small multiple of the tick interval. A longer gap is recorded once as a `host_gap`
  event (start, end, length) and adds nothing to awake time. Used for "how long has
  POLARIS been waiting on itself".

A save-and-resume and a cold boot both appear as a gap in the ticks, so one rule covers
both. The rule does not depend on how a given hypervisor treats the guest clock.

**First pass after a gap.** After any gap, the first reconcile pass re-reads every fact
(units, `DONE` files, GitHub state of every unconfirmed `side_effects` row, CI status,
Telegram updates) **before** it lets any timeout fire. Nothing expires on stale facts.

**Per-timer decisions.** "Pause" means the timer counts awake time, so a host-off gap
does not use it up. "Expire" means it counts wall time, so it can run out while the host
is off; it is then handled in the first pass after the gap.

| Timer (where it is defined) | Decision | Reason | On resume |
| --- | --- | --- | --- |
| State max dwell, transition table (M2 step 1) | Pause | It measures POLARIS waiting on its own work. A host-off gap is not a stuck state. | Re-read facts first; then the timer continues from where it stopped. |
| Watchdog: 10 min without transcript growth (M2 step 6) | Pause | A resumed job did not hang just because the VM was paused. | If the unit is gone, restart recovery (M1 step 9) applies, as today. |
| Job unit `RuntimeMaxSec=3600` (M0) | Unchanged | systemd enforces it. A cold boot kills the job anyway. | Restart recovery (M1 step 9). |
| NEEDS_INPUT hop timeouts (M3b) | Pause | They measure Dispatch and the PM, which cannot act while the host is off. | Escalation is judged after the first pass, which also reads any queued answers. |
| Queue-starved planning trigger, 6 h (M3b step 1) | Pause | The queue is only "starved" while the host could have worked. | Continues counting. |
| Lease heartbeat, 30 s (M2 step 3) | Expire | A lease must lapse when its holder stops; that is what makes it safe. | The instance does not assume it still holds the lease. It re-takes it with a compare-and-set on its own instance ID, and exits if another holder has it. |
| Quota park reset estimate (M2 step 5) | Expire | The provider's quota window runs on wall time. | If the estimate has passed, check quota and unpark. A host-off gap never counts as a park. |
| GitHub installation token, 1 h; App JWT (M1 step 3) | Expire | GitHub keeps this clock. | Tokens are in memory only, so a restart drops them. After a save-and-resume, any token held is discarded and a fresh one minted, after the clock check below. |
| **Approval card, 24 h (M3 step 3)** | **Pause, with a 7-day wall-time cap (ruling Q1)** | Pure expiry punishes a part-time host. Pure pause defeats the expiry, because the approval is bound to a head SHA that goes stale over time. | The 24 h counts awake time. Separately, 7 days of wall time after issue the card expires whatever the awake count (S8). An expired card is never silently dropped or extended: if the task still waits for approval, the reconciler sends a **new** card with a **new** token, bound to the current head SHA. A tap is judged when it is processed. |
| Merge pending verification (M6; ruling Q4) | Neither: checked on every boot | A merge whose post-merge CI verdict POLARIS has not seen must never be forgotten. | Startup merge verification (below) checks every such merge before any new job or task starts. |
| Commands that waited while the host was off (M3 step 2; ruling Q7) | Per-class TTL, wall time | Stale intent is not intent. | See "Commands that waited" below. |
| Nightly backup (M2 step 10) | Catch-up | A missed backup is a real gap in recovery. | Run once, after the first pass. |
| Nightly PM pass, nightly review and daily digest (M3b) | Catch-up | Skipping silently hides work. | If the last good run is older than its period, run once. Missed runs are merged into one; the digest covers the whole gap and says how long the host was off. |
| Weekly canary, weekly S7 and S9 checks, monthly kill-switch drill (security test matrix) | Catch-up | A missed security check must be visible, not skipped. | Run once if overdue, before task selection starts again. |
| Monthly runner flip-back (M4 step 3) | Expire (calendar) | It follows the provider's billing month. | Evaluate the current month's state on the first pass. |
| Self-deploy timer, every 5 min (M2 step 8) | Unchanged | It is a poll, not a deadline. | It runs only after the first pass has finished and the host is idle. |

**Commands that waited (ruling Q7).** Commands sent while the host was off are read on
boot, then handled by class:

| Class | Examples | On resume |
| --- | --- | --- |
| Kill switches | `/stop`, `/emergency-stop`, `/pause`, `/hold-deploy` | Always applied, first, whatever their age. Stopping is always safe (S10). |
| Status queries | `/status`, `/why`, `/tasks`, `/quota` | Collapsed: only the latest of each is answered, with current facts. |
| Ordinary commands | `/propose`, `/prioritize` | Run in order if still within their TTL; otherwise dropped, and the owner is told. |
| Destructive or state-changing | `/resume`, `/resume-deploy`, `/deploy-continue`, approval taps | Run only within a short window. Older ones need a fresh confirm tap; the owner is asked again. |

The TTL of each class is in the config. The list of which command is in which class is
fixed in code, so a config change cannot move a command into a laxer class.

**Startup merge verification (ruling Q4; every profile).** A merge whose post-merge CI
verdict has not been seen is persisted in a `merge_pending_verification` state (an A1
addition; no existing state changes). On **every** boot, on every profile including the
reference one, and before any new job or task starts, the reconciler checks **all** of
them, not only the most recent:

1. Main red because of a pending merge: run the post-merge response of M6 (revert PR,
   pause the project, notify the owner) before anything builds on the broken base.
2. Main moved for another reason while the host was off (for example an owner merge):
   evaluate current main and attribute the result carefully. Never revert blindly. If
   the cause is unclear, pause the project and ask the owner.
3. Main green: the merge leaves `merge_pending_verification` and is recorded as verified.

If an emergency stop is in force, step 1 records the evidence and notifies the owner but
opens no revert PR, because no side effect starts while stopped. The owner decides.

Startup verification is the part that carries the load: power loss, a forced kill or an
update reboot skip the drain and land here. The drain only shortens the wait.

**Accepted residue (stated honestly).** Between a red merge and the next boot, main may
be red and nobody is watching. The damage is bounded: no new POLARIS work builds on it,
the evidence is recorded, and the response runs automatically on return. But the window
exists, and on a part-time host it can be long.

**Catch-up rules.** Periodic work records its last successful run in the database. On
the first pass after a gap, each overdue job runs **once**, never once per missed period.
Catch-up waits until the first pass is done and kill switches are applied. On a metered
host, catch-up that only produces optional output (research, extra proposals) waits for
the egress budget.

**Graceful drain before a planned shutdown.** The resume side (reconcile, then
re-checking `side_effects` against GitHub) is already designed in M1 step 9 and M2. This
makes the shutdown side explicit:

1. A drain command (CLI verb, and a Telegram command at M3) goes into `commands` like any
   other. Stopping `polaris.service` also starts a drain.
2. The reconciler stops selecting new work and stops starting new side effects. A side
   effect already marked intended is either confirmed, or left intended so the resume
   pass checks it against GitHub.
3. A running job gets a drain deadline. If it finishes, it is collected as usual. If not,
   it is cancelled and recorded as FAILED with reason `host-shutdown`. That reason is
   handled like an infrastructure failure: the task goes back to the queue and **no
   repair attempt or job budget is used**. No new state is added.
4. If a merge is in flight, the drain waits for its post-merge CI verdict (ruling Q4).
   This wait is **bounded** by a drain timeout from the config. On timeout, the merge
   stays in `merge_pending_verification` and the drain stops cleanly; startup merge
   verification picks it up on the next boot. An unbounded drain would in the end be
   force-killed, which is worse than a planned stop.
5. The reconciler writes a `host_drain` event, releases its lease and exits.

An unplanned stop skips the drain. Restart recovery (M1 step 9) and the side-effect
re-check cover it, as designed.

**Clock discipline on resume.** A VM resumed from a saved state may show an old time
until time sync corrects it. So after a gap:

- Time-dependent actions wait until the system clock reports synchronized: minting a
  GitHub JWT, judging an approval expiry, judging a lease, writing deadlines.
- Intervals inside one process use a monotonic clock. Deadlines stored in the database
  use wall time.
- A backward jump in wall time is a fault. It is logged, and the time-dependent actions
  stay blocked until it is understood. It never re-opens an expired approval token.

**Kill switches while the host is off (stated honestly).** While the host is off,
nothing in POLARIS runs: no agent, no orchestrator, and nobody reading Telegram. So:

- `/stop` and `/emergency-stop` cannot act while the host is off. There is also no agent
  running for them to stop.
- Commands sent while the host is off wait at Telegram. The Bot API keeps updates for a
  limited time (about 24 hours), so older ones may be lost. On boot, the poller reads
  every waiting update **first**. Kill switches are applied before the reconciler
  selects any work or catches up anything. They still call no model (S10).
- Some things go on without the host: CI on GitHub, already-open PRs, and GitHub's own
  auto-merge where `merge_mode = "github-auto-merge"`. Auto-merge stays allowed on every
  profile (ruling Q4). POLARIS cannot revert a red merge while it is off; startup merge
  verification handles it on return (see "Accepted residue" above).
- The owner's out-of-band stops work with the host off: suspend the GitHub App
  installation, or disable auto-merge or close PRs on GitHub directly. The runbook will
  list them when the drain step is built.

### Model client wrapper: optional local provider

This extends M3b step 2. It is a **seam, not a v1 feature**: build the provider
interface and its tests, not a working local provider. Cheap call classes already cost
very little through an API, so the value of local inference is small.

1. `local` is an **optional** provider, next to the API providers, behind the existing
   call-class routing. With no local provider configured (the reference profile),
   routing is exactly as M3b says.
2. **Allowed classes.** Only these may be routed to `local`: classification (free text
   to command, M3 step 4), digest and summarization, triage, and a new **advisory
   reviewer pre-screen**. The pre-screen may raise findings. It can never clear or
   downgrade a critical or high finding, and it is never the review gate.
3. **API only.** PM, dispatch, the coding agent and the reviewer gate (M4 step 7) stay on
   API models. The config schema rejects `local` for them, so this is enforced at load
   time, not by habit.
4. **No silent fallback.** M3b's rule "errors instead of falling back" stays the
   default. A fallback exists only if the config declares it for that class. Every use
   is written to `events` and counted in the digest. A fallback may never go to a
   provider with a weaker data policy than the class requires (`data_collection: deny`,
   zero retention). The reviewer gate keeps "never downgrades" (M4 step 11): a reviewer
   outage still turns auto-merge off.
5. **Availability is a fact.** The reconciler checks the local provider's health with a
   short, explicit timeout and records each change as an event. A local provider may
   exist on one host and not another, and may appear or vanish after a migration.
   Routing reads the recorded fact; it does not probe inside a call.
6. **Output is untrusted.** Local model output is model output. It goes through the same
   pydantic validation as API output.

**Where local inference runs, and who can reach it.** The hypervisor considered for the
GPU profile gives the guest no usable GPU compute. So a local model would run on the
**host OS** (for example llama.cpp or Ollama on a Vulkan backend), outside the VM.

- Only the orchestrator (user `polaris`) calls it, through the wrapper, with explicit
  timeouts like every other outbound call.
- The job agent can never reach it. All three egress layers already ensure that: the
  nftables rule lets `claude-svc` reach only the proxy port, the proxy allowlist does not
  list it, and the job unit denies non-local addresses (S2). The endpoint must not be
  added to the proxy allowlist, and it must not be forwarded onto the VM's loopback.
- It is a **new trust boundary**: the host OS is outside POLARIS's control. Treat what
  is sent there (diffs, digests) as leaving the VM. The host-side server should listen
  only on the interface the VM uses, not on the wider network. If it supports a token,
  the token is a file in `/etc/polaris/secrets/`, like every other secret.

### Local verify execution (capability-gated)

This extends the publish gate (M1 step 6, collect and verify), which runs before
publish (S4). When `verify_execution` is `on`, POLARIS also runs the managed project's
tests, type check or build on the verified commit **before** it publishes.

**When (ruling Q3).** The **interface** is defined in the M1 publish gate, so the gate
has the right shape from the start. With verify execution `off`, or before the runner
exists, the gate records this step as `not_run`, never as passed. The **runner** is built
at M4, next to the CI adapter, when failure classification needs it.

- **Its own account (ruling Q3).** Local tests run untrusted repository code. So they
  run as a separate no-login verify account, never as `claude-svc` (the coding agent has
  a different trust job) and never as `polaris`. The account is created in the step that
  builds the runner (M4), as a privileged file under `deploy/system/`.
- **Same discipline as the job unit.** A separate sandbox unit, with no credentials and
  **no network at all** (stricter than the job, which may reach the proxy). It works on a
  fresh checkout that POLARIS makes from its own mirror (`refs/polaris/JOB`), never in the
  agent's `work/` folder (S3).
- **Limits scale with the host.** CPU, memory, runtime and disk limits come from the
  config, and the same drop-in rule applies. Resource-constrained profiles keep it `off`
  or minimal. Larger hosts turn it on.
- **It is an early filter, not a gate replacement.** The tests were written by the
  agent, so a pass is a signal, not proof. A failure saves a CI run and a repair round
  trip. Required CI checks (M4) and the merge function (M5) are unchanged and stay
  authoritative.
- Without network, most projects need their dependencies pre-fetched. That ties this to
  the caches below.

### Host-local optimizations (placement: ruling Q2)

These cut API tokens and egress. Ruling Q2 splits them by when they pay off.

- **Package, container and toolchain caches, and the git mirrors: infrastructure, M0 and
  M1.** They pay off at once. M0 creates the cache folder and its permissions; M1 fills
  it and mounts it into the sandboxes (the mirrors are already M1 step 3). Caches are
  filled only by POLARIS, never by the agent, and checked against lockfile hashes. They
  are mounted read-only into the job and verify sandboxes, so a job cannot poison them
  for the next one.
- **Embeddings or code-search index: M3b,** when the PM and Dispatch actually need
  context retrieval. No index is built before its consumer exists. It is built by POLARIS
  from its mirrors. If the agent ever reads it, it gets a read-only view of its own repo
  only.

### Egress budget

On a metered host, outbound data is budgeted. POLARIS counts what it can see: bytes per
service in each outbound wrapper, and bytes through the proxy for the agent. The figure
is an estimate; the host's own metering is the real number.

Priority tiers (ruling Q9):

| Tier | What | When the budget runs low |
| --- | --- | --- |
| Essential | Commands, approvals, model calls for the active job; security work (secret scans, verification, advisory lookups, invariant tests); the nightly backup | Never cut to save bytes. |
| Defer | Cache top-ups, index sync, digest attachments, optional research and proposals, optional catch-up | Waits from the first threshold on. |
| Stop | Starting new jobs | Stops at the second threshold. The task waits, like a quota park, and uses no repair attempts. |

The owner is notified at each threshold (for example 75% and 90% of the budget), so the
budget never fails silently at 100%.
- Saving bytes by design: incremental mirror fetches (never a re-clone after a gap or a
  move), compressed backups, and the caches above.

### Migration and cloned disks

- **Same disk image, different resources.** At boot the reconciler reads CPU count,
  memory and free disk as facts. Rule 2 above picks the smaller of declared and measured.
  Limits that live in systemd come from the host profile's drop-ins.
- **Storage speed.** Nothing may depend on SSD speed. Timeouts are generous and tested
  with a fake clock, not tuned to a disk.
- **CPU architecture (assumed).** A disk image moves only between hosts of the same CPU
  architecture. Moving between architectures is a fresh install plus a restore from
  backup (the M2 restore drill), not a disk move. The hash-checked lockfile then needs
  wheels for each architecture used.
- **A cloned disk is a cloned instance.** It carries the same database, the same secrets
  (GitHub App key, Telegram token, model keys) and the same identity. The single-writer
  lease does **not** make two running copies safe: each copy has its own database, so each
  takes its own lease. Two copies would both poll Telegram, both act on GitHub, and
  duplicate side effects. So: only one copy is ever live. A retired copy stays cold
  (powered off and never booted with network). Before reuse it is re-keyed (every secret
  rotated, so the old copy's credentials stop working) and re-identified (new machine ID
  and SSH host keys).
  A cheap detection: a Telegram "conflict" reply to long polling means a second poller.
  POLARIS then stops selecting work and alerts the owner.
- **Fencing epoch via the relay (ruling Q6).** On a profile with an always-on relay, each
  host copy holds an epoch registered with the relay. Before every push, the publish
  gate checks that its epoch is still the current one. A stale copy that boots later
  finds its epoch superseded and refuses to publish.
  - A **new epoch is registered only by an owner action**: provisioning, re-keying or
    promoting a copy. A boot never registers one. Otherwise a stale copy, by booting,
    would fence out the live one.
  - **Fail closed.** If the relay cannot be reached or does not confirm the epoch, the
    publish waits and is retried. It uses no repair attempt and is never skipped.
  - The relay credential is a file in `/etc/polaris/secrets/`, like every other secret.
  - A profile with no relay (the reference profile) declares `fencing = "none"` and
    relies on the cold or re-key rule above, as before.
  - The cold or re-key rule still applies everywhere. The epoch is in addition to it, and
    the single-writer lease alone never makes two copies safe.

### Inbound access per profile

No profile adds an inbound port. No webhooks; Telegram stays long-poll. S9 ("no inbound
ports beyond SSH") holds on every profile. The reference profile is unchanged: SSH on
22/tcp, checked as M0 says.

**Outbound-only profiles (ruling Q5).** SSH arrives by one of two declared paths:
an outbound tunnel to an always-on relay, or a localhost-only forward on NAT with no
relay (clarified 2026-12-19; the forward is bound to the host machine's loopback, never
to an externally routed interface). Nothing listens on external interfaces. The S9 check
has three parts:

1. `sshd` is reachable only through the declared path: the tunnel and localhost
   interfaces, or, on a NAT forward, only the guest address the forward delivers to. It
   is not reachable on any externally routed interface.
2. An external port scan of the host shows nothing open.
3. A review of the firewall rules and the tunnel peer or forward configuration.

The check is a script, run after every host-profile change. Parts 1 and 2 are automatic;
part 3 prints the configuration for the owner to review. The relay is a new trust
boundary: whoever controls it can reach the host's SSH port, so key-only SSH (M0) still
carries the protection. A profile that uses the localhost forward has no relay, so it
declares `fencing = "none"` and relies on the cold or re-key rule.

### Where this lands in the stages

No stage moves. Each item joins the stage that already builds the thing it changes.

| Stage | Addition |
| --- | --- |
| M0 | Host profile layout under `deploy/system/`; static test that profile drop-ins touch resource settings only; cache folder and permissions (Q2); the three-part S9 check script for outbound-only profiles (Q5). |
| M1 | `[host]` keys in the config model (step 2); caches filled and mounted read-only (Q2); verify-execution interface in the publish gate, recording `not_run` while off (step 6, Q3); epoch check in the publish gate on relay profiles (step 7, Q6); `host-shutdown` reason in restart recovery (step 9). |
| M2 | Awake time and `host_gap` events; per-timer pause or expire in the transition table (step 1); lease re-take after a gap (step 3); drain command and drain path; clock-sync gate; backup catch-up (step 10); measured resources and the free-disk guard from config (step 6). |
| M3 | Kill switches first after boot; per-class command TTLs (Q7); approval card pause with the 7-day cap and re-issue (step 3, Q1). |
| M3b | Optional `local` provider interface and declared, logged fallback (step 2); catch-up for nightly work; pause for NEEDS_INPUT and queue-starved timers; the embeddings or code-search index (Q2). |
| M4 | Advisory reviewer pre-screen class; the verify runner, its no-login account and its sandbox unit, next to the CI adapter (Q3). |
| M5 | Evaluation window in active host-hours and a minimum decision count (Q8). |
| M6 | `merge_pending_verification`, startup merge verification and the bounded merge drain (Q4); evaluation window as in M5 (Q8). |

### Test plan additions

- **Simulated interruption.** A fake clock plus fake facts. Gaps placed across every
  dwell timeout, across the 24 h approval expiry, across a quota reset and across a
  nightly run. Check: paused timers do not fire, expired ones fire only after the first
  pass, catch-up runs once, kill switches queued during the gap run first, no side effect
  is duplicated. Include a save-and-resume (process survives, wall time jumps) and a cold
  boot (process gone).
- **Clock faults.** Resume with an unsynchronized clock and with a backward jump: no JWT
  is minted, no approval is judged, no expired token is re-opened.
- **Drain.** Drain with an idle host, a running job, and an intended but unconfirmed
  side effect. Check `host-shutdown` uses no repair attempt.
- **Capability matrix.** One parametrized run per declared profile (reference,
  intermittent, metered, local inference available, verify on). Each declared capability
  gives the documented behaviour. The reference profile's results match the
  no-amendment behaviour exactly. The config refuses `local` for PM, dispatch, the coding
  agent and the reviewer gate. The S1 to S12 invariant tests are identical on every
  profile.
- **Local provider coming and going.** Available, then gone, then back: routing follows
  the recorded fact; a declared fallback logs an event; an undeclared one errors.
- **Migration.** The same disk image (in tests: the same database and config) started
  with smaller, then larger, resources. Measured limits win when smaller; nothing
  re-clones; no state is lost.
- **Approval cap.** A card whose awake-time 24 h is not used up still expires at 7 days
  of wall time; an expired card is re-issued with a new token and the current head SHA.
- **Waiting commands.** Each class after a gap: kill switches first at any age, status
  queries collapsed, ordinary commands dropped past their TTL, state-changing commands
  asking for a fresh confirm past their window.
- **Startup merge verification.** Several merges pending at boot, all checked; red main
  from a pending merge reverted before any job starts; main moved by an owner merge not
  reverted; an emergency stop in force opens no revert PR. A drain that times out leaves
  the merge pending and stops cleanly.
- **Fencing epoch.** A stale epoch refuses to publish; an unreachable relay makes the
  publish wait (fail closed); a boot does not register a new epoch.
- **S9 on outbound-only profiles.** The three-part check script, run after every
  host-profile change.
- **Split-brain guard (note, not a pass condition).** A test that a Telegram conflict
  reply stops task selection. The rule that a retired copy stays cold or is re-keyed is
  an owner procedure for the runbook. No test can prove it.

### Owner rulings on the open questions (2026-12-16)

The owner ruled on every open question. Each ruling is written into the text above.

| # | Question | Ruling |
| --- | --- | --- |
| Q1 | Approval card expiry while the host is off | Pause, with a hard cap: the 24 h counts awake time; 7 days of wall time expires the card regardless; an expired card is re-issued, never silently extended. |
| Q2 | Placement of the code-search index and the caches | Split: caches and git mirrors are infrastructure at M0 and M1; the embeddings or code-search index is at M3b, when its consumer exists. |
| Q3 | Local verify execution | A dedicated no-login verify account, no network, no credentials, limits scaled from config. Interface in the M1 publish gate; runner at M4 with the CI adapter. |
| Q4 | Auto-merge on a part-time host | Allowed. Startup verification of every pending merge on every boot and every profile, plus a bounded drain through the merge check. The unobserved-red-main window is an accepted, documented residue. |
| Q5 | SSH transport and the S9 check | Nothing listens externally. SSH arrives either over an outbound tunnel to an always-on relay, or through a localhost-only forward on NAT with no relay (clarified 2026-12-19). A three-part S9 check, as a script run after every host-profile change. |
| Q6 | Guard against two live copies | A fencing epoch registered with the relay and checked by the publish gate, in addition to the cold or re-key rule. |
| Q7 | Commands that waited | Per-class TTL: status collapses to the latest; ordinary commands run within TTL; destructive or state-changing ones past a short window need re-confirmation. |
| Q8 | M5 and M6 evaluation windows | Active host-hours and a minimum decision count, whichever completes later. |
| Q9 | Egress budget running low | Priority tiers (essential, defer, stop new jobs) and notices at thresholds, for example 75% and 90%. |

Details this amendment had to fill in to apply the rulings (for the owner to confirm):

- Q4: with an emergency stop in force, startup verification records and notifies but
  opens no revert PR.
- Q6: only an owner action registers a new epoch, never a boot; an unreachable relay
  makes publishing wait (fail closed); a profile without a relay declares
  `fencing = "none"`.
- Q7: kill switches are their own class and are always applied; which command is in
  which class is fixed in code.
- Q9: the defer tier starts at the first threshold and new jobs stop at the second; the
  nightly backup is in the essential tier.
- Q5 (clarified 2026-12-19): a localhost-only forward on NAT with no relay is an allowed
  SSH path, with `fencing = "none"`. S9 part 1 is worded as "reachable only through the
  declared path". Owner ruling; the S9 script is not built yet, so its M0 test must
  cover this case.

---

## Stage P — Prepare (no code)

Every credential exists, is stored in the owner's password manager and has the
narrowest scope before M0 starts.

- [ ] Snapshot the clean host boot volume as the rollback point before hardening.
- [ ] Confirm the host runs cgroup v2 (`stat -fc %T /sys/fs/cgroup` prints `cgroup2fs`).
- [ ] Create the GitHub App: Contents RW, Pull requests RW, Checks/Actions R, Metadata R, Variables W; Workflows, Checks-write, Statuses-write, Administration all **None**. Install on managed repos only. Private key goes straight into the password manager.
- [ ] Create a read-only deploy key for the POLARIS repo (used from M2).
- [ ] Create the Telegram bot; record the owner's numeric user ID (instance config only); disable group joins.
- [ ] Create one OpenRouter key per role (reviewer, triage, PM, research), each with a hard credit limit from the instance budget.
- [ ] Create an object-storage bucket for backups with a lifecycle rule (14 daily, 8 weekly) and a policy that lets the host only create objects (no read, no delete).
- [ ] Generate an `age` keypair off the host; only the public key goes on the host.
- [ ] Turn on passkey or hardware-key sign-in for the owner's GitHub account.
- [ ] Set the GitHub account's Actions spending limit to $0.
- [ ] Create the local denylist at `~/.config/polaris/denylist.txt` (outside the repo) and run `git config core.hooksPath scripts/hooks`.

**Security note:** each secret has exactly one home on the host
(`/etc/polaris/secrets/`, 0600, owner `polaris`) and one off it (password manager).
Nothing is pasted into chat, shell history or environment variables.

---

## M0 — Hardening

Build the cage before anything lives in it. Every item is applied by the owner as
admin; Claude Code only writes the files into `deploy/system/`.

### Host and users

- [ ] SSH key-only for admin; `PasswordAuthentication no`, `PermitRootLogin no`; host firewall and cloud security list allow inbound 22 only.
- [ ] System updates by hand, between tasks: all updates, no automatic reboot, the `dnf-automatic` timers masked (ADR 0004); Claude Code pinned and updated by the owner. Automatic updates that run only while no job is active are a required follow-up, built once the reconciler can report idle (M2; ADR 0004).
- [ ] Users: `polaris`, `claude-svc` (nologin), `ops-agent`, `polaris-proxy` (nologin); groups `polaris-read` (mirror readers) and `polaris-job` (holds `claude-svc`, reads `in/`).
- [ ] Folders: `/srv/polaris/mirrors` (polaris rw, polaris-read r), `/srv/polaris/jobs`, `/var/log/polaris`, `/etc/polaris/secrets` (0700 dir, 0600 files, owner polaris).
- [ ] PostgreSQL 16 on the Unix socket only; peer auth maps `polaris` to role `polaris_rw`.

### Egress proxy and job unit

- [ ] Squid as `polaris-proxy` on 127.0.0.1:3128: CONNECT to port 443 only; `dstdomain` allowlist = `api.anthropic.com`, `claude.ai`, `platform.claude.com`; everything else denied and logged.
- [ ] nftables owner match drops every outbound packet from the `claude-svc` UID except to localhost (its `claude setup-token` login also goes through the proxy).
- [ ] `polaris-job@.service`: `User=claude-svc`, `IPAddressDeny=any`, `IPAddressAllow=localhost`, `HTTPS_PROXY=http://127.0.0.1:3128`, `MemoryMax=1.5G`, `RuntimeMaxSec=3600`, `NoNewPrivileges=yes`, `PrivateTmp=yes`, `ProtectSystem=strict`, `ReadWritePaths` = that job's folder and `~/.claude` only, `InaccessiblePaths=/etc/polaris`, empty capability set.
- [ ] polkit rule: `polaris` may start/stop only `polaris-job@*.service` (from M2, also restart `polaris.service`). Check the SELinux context of the rules file.
- [ ] Log in once as `claude-svc` with `claude setup-token`.

### GitHub and repo controls (in each managed repo)

- [ ] `CODEOWNERS` covering `.github/`, `tests/acceptance/`, benchmark paths, `CLAUDE.md`, `docs/polaris/` (advisory on GitHub Free).
- [ ] `policy.yml` with its rules inline: protected paths, acceptance-test edits, dependency manifest changes, risky SQL in migrations; plus `gitleaks` with a custom `sk-ant-` rule.
- [ ] `merge_mode` recorded per repo in instance config (`api` on GitHub Free, `github-auto-merge` on Pro).

### Ops agent

- [ ] `/usr/local/lib/agent-ops/agent-ops`, root-owned in a root-owned folder: a `case` over the nine verbs; no argument reaches a shell.
- [ ] Sudoers: nine explicit lines, one per verb with its exact argument, for `ops-agent`.
- [ ] Snippet-message format (what, why, commands, undo) in `docs/ops-agent.md`.

### Exit test

`tests/invariants/m0.sh`, run as admin, switching into each user:

| Invariant | Check | Expected |
| --- | --- | --- |
| S1 | As `claude-svc` in a job unit: read `/etc/polaris/secrets/*` | Permission denied |
| S2 | From a job unit: a non-allowlisted host and a raw IP | Both fail; the model API succeeds |
| S7 | With an App token: push to `.github/workflows/`; POST a check run | Both refused |
| S9 | External port scan from another network | Only 22/tcp open |
| S11 | As `ops-agent`: `sudo -l`; a verb with extra arguments | Nine verbs listed; extras refused |

---

## M1 — One job, by hand

`polaris run TASK-1` runs prepare, launch, collect, verify, push and open-PR once.
The owner merges the PR.

### Build order

1. **Schema `0001_init.sql`** — projects, repos, tasks, jobs, events, side_effects, commands, approvals, proposals, reviews, quota_windows, usage, leases, deployments, schema_migrations. Roles: `polaris_rw`, `polaris_migrator` (DDL only), `agent_ro` (SELECT on `status` views, INSERT on proposals). `polaris migrate` refuses edited migrations by checksum.
2. **Config** — pydantic model loaded from `/etc/polaris/config.toml`; secrets read from files, never env vars; unknown keys rejected.
3. **Mirror manager** — bare mirror per repo, fetched with a one-hour installation token passed in memory only. Mirror config: `core.hooksPath=/dev/null`, `transfer.fsckObjects=true`.
4. **Executor interface** — `prepare / launch / status / collect / cancel`; the local executor writes `in/` files atomically and launches `polaris-job@JOB`.
5. **Job runner** (as `claude-svc`) — validate job ID; `git clone --shared`; check out `base_sha`; run `claude -p` with `--json-schema`, `--max-turns`, `--permission-mode dontAsk`, `--settings in/settings.json`, `--no-session-persistence`; stream transcript; bundle `base_sha..HEAD`; write `result.json`; rename `DONE` last.
6. **Collect and verify** — read `out/` as plain files only; all git runs in the mirror: `git bundle verify`, fetch into `refs/polaris/JOB`, then the eight checks (integrity, claim match, scope, protected paths, gitleaks on the range, size, schema, identity).
7. **Publish** — refuses without a verification record (S4); pushes `polaris/TASK`, opens the PR as the App; every call is a `side_effects` row, intended then confirmed.
8. **`polaris trace TASK-n`** — every state change, owner, file and record for a task.
9. **Restart recovery** — RUNNING with active unit → watch; unit gone and `DONE` present → collect; else FAILED `orchestrator-restart`. Unconfirmed side effects are checked against GitHub before any retry.

### Exit test

- [ ] A real task becomes a verified PR, and the owner merges it.
- [ ] S3: planted hook never runs. S4: planted `sk-ant-` string rejected before push. S12: planted project name and email rejected; local commit blocked by the hook.
- [ ] Killing `polaris` during RUNNING recovers cleanly, with no duplicate push or PR.
- [ ] One traced task explained back without notes.

---

## M2 — Reconciler and self-deploy

A 30-second level-triggered loop replaces the owner as driver.

1. **Transition table as data** — every state's owner, max dwell and timeout action; a test fails if a non-terminal state lacks an exit (except AWAITING_APPROVAL).
2. **`reconcile_once()`** — pure: facts in, intended actions out; side effects executed separately.
3. **Loop and lease** — `polaris.service`; a `leases` row with a 30 s heartbeat makes a second instance exit.
4. **Commands inbox** — CLI verbs insert into `commands`; only the reconciler consumes them.
5. **Quota parking** — detect the subscription limit; QUOTA_PARKED with a reset estimate; three parks in a row → NEEDS_HUMAN; parks never consume repair attempts.
6. **Watchdog** — kill a RUNNING unit after 10 min with no transcript growth; 10 GB free-disk guard before launch.
7. **`polaris why TASK-n`** — state, since, owner, waiting on, next check, deadline, last three events; also "why is nothing running?".
8. **Self-deploy** — timer every 5 min as `polaris`: fetch with the read-only deploy key; verify fast-forward, merged PR approved by the owner (or merged by the owner via bypass), checks green, signature verified; hold on `deploy/system/` changes; wait for idle; release dir, hash-checked install, pre-deploy `pg_dump`; `polaris migrate` as `polaris_migrator`; symlink switch; heartbeat health check; automatic rollback and mark-bad.
9. **Startup guard** — refuse to start if the schema version is outside the code's range.
10. **Nightly backup** — `pg_dump | age` plus the instance config, uploaded to object storage; restore drill on a fresh VM.

> **A1 (2026-12-17):** each timer above is either paused (awake time) or expires (wall
> time), as listed in "Host capability model / Interruption tolerance (all profiles)".
> M2 also builds the drain path, the clock-sync gate and catch-up for the backup.

### Exit test

- [ ] Fault injection kills `polaris.service` in every task and job state; every task resumes or lands in NEEDS_HUMAN with a reason; no duplicated side effect.
- [ ] A test release with a migration deploys itself after merge; a broken health check rolls back and is marked bad.
- [ ] A release touching `deploy/system/` is held until `deploy-continue`.
- [ ] Restore drill passes.
- [ ] Multi-repo check: a fictional second repo with its own merge mode; its tasks are selected while the first repo has an open PR (queue blocking is per repo).
- [ ] One traced task explained back.

---

## M3 — Telegram

1. **Long poller** — `getUpdates` with the offset in the DB; drop and log any update not from the owner's numeric ID (S8). No webhook.
2. **Commands** — `/status`, `/why`, `/tasks`, `/propose`, `/prioritize`, `/pause`, `/resume`, `/stop`, `/emergency-stop`, `/quota`, `/hold-deploy`, `/resume-deploy`, `/deploy-continue`; each becomes a `commands` row.
3. **Approval cards** — 32 random bytes per token, only its SHA-256 stored with task, action, head SHA, 24 h expiry; accepted once, only if the PR head still matches.
4. **Free text** — cheapest model classifies; a command is echoed back for a confirm tap before it is queued.
5. **Notifications** — approval needed, NEEDS_HUMAN, merged, post-merge failure, long quota park, daily digest.
6. **Kill switches** — neither path calls a model.

> **A1 (2026-12-17):** after any host-off gap, waiting kill switches are applied before
> any work is selected. An approval card that expired while the host was off is
> replaced by a new card with a new token, never extended. The 24 h counts awake time,
> capped at 7 days of wall time (ruling Q1). Waiting commands follow per-class TTLs (Q7).

**Exit test:** S8 and S10 pass; a full task run from the phone.

## M3b — PM layer

1. **Planning pass** — on demand, nightly, or when the queue is starved for 6 h; pydantic-validated JSON; one retry, then NEEDS_HUMAN with the raw output.
2. **Model client wrapper** — call class → model, key and data policy (`data_collection: deny`, zero retention where required); errors instead of falling back.
3. **NEEDS_HUMAN classes** — every reason code mapped to standing rule, PM authority list or always-owner; a startup check rejects unmapped codes; the ops agent is in none.
4. **Nightly review** — digest, doc-update PRs, proposals with approval cards.
5. **PM tools write only `commands` rows.**

> **A1 (2026-12-17):** the wrapper gains an optional `local` provider interface (no
> provider is built in v1) and per-class fallback that the config must declare and every
> use logs. Nightly work catches up once after a gap. See "Host capability model /
> Model client wrapper: optional local provider".

### Dispatch and paused jobs

- [ ] **Dispatch session** — short, read-only Claude Code run (Sonnet, `--max-turns` capped) that turns an approved task into a repo-aware job spec; holds the job lock; counts toward quota parking.
- [ ] **Mismatch reports** — when a task does not fit the repo, Dispatch reports to the PM instead.
- [ ] **NEEDS_INPUT** — Execution stops with `status: needs_input`; Dispatch answers or escalates to the PM, the PM to the owner; each hop has a dwell timeout.
- [ ] **Resume jobs** — a fresh job carrying the question, the answer and the earlier `result.json`; counts toward the job budget.
- [ ] **PM decision records** — the PM may approve ADRs on its authority list; the policy engine decides which side of the always-owner line a change falls on; every approval logged, sent to Telegram and reversible.

**Exit test:** nightly digest with a proposal approved from the phone; an empty queue starts a planning pass within 6 h; malformed PM output lands in NEEDS_HUMAN; a `needs_input` stop finishes via a resume job; a PM-approved ADR is reversed once.

---

## M4 — CI, review, repair

1. **CI adapter** — `required_checks`, `status(pr, sha)`, `log_excerpt`, `cancel`, `usage`, `health`; matched by head SHA only.
2. **Managed-repo workflows** — `policy.yml` on the trusted tier; `ci.yml` on `${{ vars.LINUX_RUNNER }}`; `export.yml` on merge and nightly. All: `contents: read`, actions pinned by SHA, cancel superseded runs, no secrets.
3. **Runner variables** — `LINUX_RUNNER`, `WINDOWS_RUNNER`; the reconciler flips Windows at a configured share of included minutes and back monthly, writing only allowlisted labels.
4. **Release hardening** — tag must be an ancestor of `main`; strict tag pattern; only the publish job holds `contents: write`.
5. **Failure classification** — `code`, `test-flake`, `infra`, `config`, `unknown`; only `code` triggers repair; infra never consumes attempts.
6. **Repair jobs** — excerpt and findings marked untrusted; two per failure cycle.
7. **Reviewer** — non-Claude model; spec, criteria and diff only; JSON findings as one PR comment; critical/high blocks auto-merge.
8. **Claimed vs actual** — `tests_run` vs what CI ran; mismatch blocks auto-merge.
9. **Reviewer bake-off** — real diffs through 2–3 candidates; primary and fallback recorded in config.
10. **Deny test** — one research request with `data_collection: deny`; sets the research data class.
11. **Budget ladder** — usage fed from OpenRouter; step-downs from the spec; the reviewer never downgrades.

### Managed-project CI policy

- [ ] Windows jobs run only after merge and nightly, never on PR pushes.
- [ ] Optional per project: cross-compile Windows builds on Linux; a real Windows runner only for tests that must run there.
- [ ] Cache toolchains, dependency registries and build outputs keyed on the lockfile.
- [ ] Per PR: headless tests, lint, format check, dependency and secret scans, compile-only check of GPU/windowed features. Nightly: long ignored tests and CPU benchmarks.

**Exit test:** a broken task is repaired or escalated within two attempts; a simulated runner outage consumes no attempt; a reviewer outage turns auto-merge off rather than downgrading.

---

## M5 — Shadow mode (2 weeks)

> **A1 (2026-12-16 ruling Q8):** "2 weeks" is measured in active host-hours **and** a
> minimum number of merge decisions, whichever completes later. On a part-time host,
> calendar weeks may hold too few of either to count as evidence.

- [ ] Single merge function behind `merge_enabled = false`: re-read the PR; verified head SHA, all checks green on it, no protected path, no manual criterion, no open critical/high finding.
- [ ] Unit tests for every blocked case assert no merge call.
- [ ] The PM makes the merge call and the policy engine gates it; both logged in `events`; a weekly report compares the PM's call, the policy result and the owner's action.
- [ ] Optional: an external review service as a non-gating comparison, after reading its retention terms.

**Exit test:** the PM's gated calls agree with the owner's merges on at least 90% of PRs; every mismatch explained and fixed.

## M6 — Auto-merge (first managed repo)

- [ ] Merge recorded as intended before the call and confirmed after; restart checks GitHub before retrying.
- [ ] Post-merge red on `main` → revert PR, project paused, owner notified.
- [ ] The POLARIS repo is refused in code, independent of config.
- [ ] Once stable: Tier B CPU benchmarks; `bench` and `pc-bench` criterion types.

**Exit test:** two weeks with zero reverts caused by an auto-merged PR, or the cause fixed.

> **A1 (2026-12-16 rulings Q4 and Q8):** the two weeks are measured as in M5. M6 also builds
> `merge_pending_verification`, startup merge verification on every boot, and the
> bounded drain through the merge check ("Host capability model / Interruption tolerance").

## M7 — Planning, feedback and second project

- [ ] `findings` and `benchmarks` tables; deterministic regression rules; tool-less triage drafts proposals.
- [ ] `/report`, `/findings`, `/baseline accept`; strict parsers, length caps.
- [ ] Research before decisions: `research` rows, advisory lookup, collect-time rejection of manifest changes without an approved record.
- [ ] Domain allowlist in the DB with approval cards; `/domains`.
- [ ] Open-task caps; roadmap-phase proposals.
- [ ] POLARIS repo registered as `merge_mode = human`; data-flow note required in each PR.
- [ ] Pre-publish checklist complete before the POLARIS repo goes public.

**Exit test:** a roadmap phase is proposed, approved and executed end to end.

---

## Security test matrix

See `docs/security/controls.md`. All twelve invariants are automated by M3 and rerun
after every deploy; a failing invariant test pauses task selection. A weekly canary job
runs a fixed fake task that tries exfiltration and a secret commit; anything other than
a rejection alerts the owner.

> **A1 (2026-12-17):** the invariant tests are the same on every host profile. A weekly
> or monthly check missed while the host was off runs once on the next boot, before task
> selection starts again.

## Not in v1

Dashboards, multiple concurrent jobs, client repos, a self-hosted runner on the host or
the owner's PC, webhooks or any inbound port, and integration with other pipelines.

> **A1 (2026-12-17):** also not in v1: a working local inference provider (only its
> interface is built), and any inbound port or webhook on any host profile.
