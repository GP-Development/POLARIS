---
doc_id: data-flow
title: "Data flow"
status: authoritative
owns: How tasks, jobs, files and records move, and which flows are actually built
update_when: A change alters how something moves, or a described network rule changes
depends_on: []
governs: [deploy/system/nftables/**, deploy/system/squid/**]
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
| Proxy to the model service | Yes, only `CONNECT` to port 443, only to the three allowlisted names, never to an IP address. | `deploy/system/squid/squid.conf` | First wall: an exact-name allowlist. |
| Proxy to anywhere else | No. Denied and logged. | The same Squid file | Nothing else is needed for a job to run. |

Trust boundary: the agent is untrusted. Everything it sends leaves through this one
path, and every attempt, allowed or denied, is logged.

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
