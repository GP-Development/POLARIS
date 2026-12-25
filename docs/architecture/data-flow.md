---
doc_id: data-flow
title: "Data flow"
status: authoritative
owns: How tasks, jobs, files and records move, and which flows are actually built
update_when: A change alters how something moves, or a described network rule changes
depends_on: []
governs: [deploy/system/nftables/**, deploy/system/polkit/**, deploy/system/squid/**, deploy/system/systemd/**]
---

# Data flow

How a task, job, file or record moves through POLARIS, and where it crosses a trust
boundary. Each PR that changes one of those movements updates this file in the same PR
(`CLAUDE.md`, section 4). The full design is in `docs/plan/roadmap.md`; this file records
what is actually built, so it never claims more than the code does.

## Flows built so far

No application flow exists yet: there is no orchestrator, job runner or database schema
in the repo. What exists is host configuration that the owner applies by hand
(`docs/runbook.md`, "Host hardening (M0)"). It already fixes one network path.

### Agent egress (S2)

The coding agent runs as the `claude-svc` user. It may open one outbound connection: TCP
to the local proxy on `127.0.0.1` port 3128. The proxy then decides where traffic may go.

| Hop | Allowed | Enforced by | Why |
| --- | --- | --- | --- |
| `claude-svc` to anything but the proxy | No. Dropped, with a rate-limited log line. | `deploy/system/nftables/polaris-egress.nft` | Second wall: stops a job that ignores the proxy setting or opens a raw socket. |
| `claude-svc` to the local proxy | Yes, TCP port 3128 only. | The same nftables rule | Narrower than "all of localhost", so the system DNS stub cannot carry data out in DNS names (ADR 0003). |
| A job unit to anything but this machine | No. The unit denies every address except localhost, and sets `HTTPS_PROXY` so the agent's tools use the proxy. | `deploy/system/systemd/polaris-job@.service` (`IPAddressDeny=any`, `IPAddressAllow=localhost`) | Third layer. Coarse: it allows all of localhost on any port, including the DNS stub, so it does not close the DNS channel alone (ADR 0009). The nftables rows above are the narrow ones. |
| Proxy to the model service | Yes, only `CONNECT` to port 443, only to the three allowlisted names, never to an IP address. | `deploy/system/squid/squid.conf` | First wall: an exact-name allowlist. |
| Proxy to anywhere else | No. Denied and logged. | The same Squid file | Nothing else is needed for a job to run. |

Trust boundary: the agent is untrusted. Everything it sends leaves through this one
path, and every attempt, allowed or denied, is logged.

### The agent's model login (runbook step 16)

Once, by hand: the owner runs `claude auth login` as `claude-svc`. Claude Code prints an
address, the owner approves it in a browser on their own computer and pastes a one-time
code back over SSH. Claude Code trades the code for a login through the proxy and writes
it to `/var/lib/claude-svc/.claude/.credentials.json` (mode 0600). Jobs run as
`claude-svc` and use that file, and Claude Code renews it in place. If the process dies
before the file is written, nothing is stored and the owner starts again. The owner
reported this working on a host on 2026-12-24; renewal has not been seen.

### Job sandbox (S1)

A job runs as the unit `polaris-job@<job-id>`, as `claude-svc`. What the unit lets it
touch is fixed in `deploy/system/systemd/polaris-job@.service`. Nothing starts the unit
yet: its `ExecStart` is a placeholder until the job runner (M1 step 5), so this is the
rule set a job will run under, not a flow that moves data today.

| What | Allowed for a job | Enforced by | Why |
| --- | --- | --- | --- |
| Write | Only its own folder, `/srv/polaris/jobs/<job-id>`, and `/var/lib/claude-svc/.claude` (plus its private `/tmp`, below). A missing folder stops the unit. | `ProtectSystem=strict`, `ReadWritePaths=` | Everything else on the file system is read-only to the job. |
| See `/etc/polaris` (config and secrets) | No. The folder is invisible to the job. | `InaccessiblePaths=/etc/polaris` | The agent holds no secret (S1). This is in addition to the folder modes of runbook step 6. |
| `/tmp` | Its own private one. | `PrivateTmp=yes` | A job cannot read or plant files in another job's `/tmp`. |
| Gain rights | No capability, no new privileges. | `CapabilityBoundingSet=` and `AmbientCapabilities=` (both empty), `NoNewPrivileges=yes` | A compromised job cannot become root or use a root-only power. |
| Memory and time | Memory is capped at 1.5 GB (the kernel kills the job's processes past it). The unit is stopped after one hour. | `MemoryMax=`, `RuntimeMaxSec=` | A runaway job cannot starve the host or run for ever. |

### Who may start a job unit (S1, S11)

Starting or stopping a job unit is a request from `polaris` to systemd, and polkit decides it.
The rule, `deploy/system/polkit/50-polaris-jobs.rules`, answers yes for exactly one kind of
request: user `polaris`, action "manage units", verb `start` or `stop`, and a unit named
`polaris-job@<job-id>.service` with a job ID of 1 to 64 characters of `a-z`, `0-9` and `-`
(not starting with `-`). Every other request gets no answer from the rule and falls to polkit's
default, which is expected to refuse a service account with no login session (the owner checks
that on the host, runbook step 14). Nothing built so far makes that request: the executor (M1 step 4)
will. The rule is written and tested here; installing it is the owner's step (runbook step 14,
T-057). The owner reported its host checks matching on 2026-12-24 (ADR 0010).

| Request | Answer | Enforced by |
| --- | --- | --- |
| `polaris` starts or stops `polaris-job@<job-id>.service` with a strict job ID | Yes | `50-polaris-jobs.rules` |
| `polaris` restarts, reloads or kills it; any other unit; a job ID with `.`, `/`, capitals or more than 64 characters | No answer, then the default refusal | `50-polaris-jobs.rules` (returns `null`) |
| `claude-svc` or any other account, any request | No answer, then the default refusal | the rule names `polaris` only |

Trust boundary: the job and everything it writes are untrusted. Unix permissions on the
job folder (set by M1's executor, ADR 0002) still decide whether `claude-svc` may write
there; the unit only makes the mount writable. Known gaps are in ADR 0009.

### Ops agent commands (S11)

The ops agent, an AI, logs in as `ops-agent` over SSH. It sends the owner a message (what,
why, commands, undo: `docs/ops-agent.md`). To act as root it runs
`sudo /usr/local/lib/agent-ops/agent-ops <verb>`. `sudo` checks the exact line, then the
script runs its fixed commands (ADR 0023). Built and tested in the repo. The owner reported it
installed (runbook steps 17 and 18, 2026-12-24); the M0 exit test has not run.

| What crosses | Direction | Limit |
| --- | --- | --- |
| One verb | `ops-agent` to root | Nine exact lines in `sudoers/polaris-ops-agent`; nothing else is read from the caller. |
| Update permit | Owner to the script, a file in `/etc/polaris` | Only root can create it. One run, 60 minutes. |
| Unit states, sizes, counts | Root to `ops-agent` | No log lines and no names found on disk from `status`, `disk-report` or `clean-jobs`. |
| Anything else | `ops-agent` to the network | **Not limited.** Its shell and outbound traffic are open (ADR 0023). |

If the process dies: a restart or a log rotation can be run again. `clean-jobs` may leave
some folders, and the next run takes them. `security-updates` runs as its own unit, so it
continues if the SSH session drops; its permit is already used.

### M0 exit test (S1, S2, S5 early, S7, S9, S11)

Run by the owner, as root, by hand (`tests/invariants/m0.sh`, ADR 0029). Two things enter
the host from outside:

| Thing | Path | Stored | Gone when |
| --- | --- | --- | --- |
| App installation token (1 hour) | Made on the owner's computer from the private key, pasted at a hidden prompt | A shell variable, and two `polaris`-only files in `/run` (memory) that `curl` and `git` read | The run ends: files removed, token revoked |
| Port-scan result | `nmap` on the owner's computer, copied over SSH | A file in the admin's home | The owner deletes it |

The token goes only to `api.github.com` and `github.com`, from the `polaris` user. The job
unit never sees it. Probe results travel from the unit to the script through a file in `/run`
that systemd writes. The script prints verdicts only: no repository names, addresses or file
contents.

## Flows planned

Not built yet, so not described here. They arrive with the roadmap steps that build them
(job files and results at M1, the Telegram path at M3, CI and review at M4). Add each one
here, with its trust boundary, in the PR that builds it.

## How to update this file

1. Describe only what the PR actually builds. Do not describe plans as facts.
2. For each new hop, name where it is enforced (file or setting) and the invariant it
   serves (S1 to S12, `docs/security/controls.md`).
3. Use fictional fixtures only (`example-project`, `example-host`, `owner@example.com`).
4. If a flow changes, edit its row. Do not leave the old row beside a new one.
