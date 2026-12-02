# 0003 — Egress proxy and the egress firewall rule

- Status: accepted
- Date: 2026-12-02
- Roadmap step: M0, "Egress proxy and job unit", first two lines; build step `m0/01-host-runbook`

## Context

The coding agent runs as `claude-svc`. It must reach the model service and nothing else
(invariant S2). The roadmap asks for two walls: Squid as `polaris-proxy` with an exact
domain allowlist, and an nftables rule that drops every other outbound packet from the
`claude-svc` user "except to localhost". Several details were left open: how Squid runs,
what "localhost" means, how the rule is loaded at boot, and how it coexists with the host
firewall that guards inbound traffic.

## Decision

- **Squid runs entirely as `polaris-proxy`** through a systemd drop-in (`User=`,
  `Group=`, `RuntimeDirectory=squid`, `NoNewPrivileges=yes`). It never runs as root. The
  pid file moves to `/run/squid/`. The stock "prepare cache folders" step is cleared,
  because no disk cache exists.
- **Policy, in order:** only `CONNECT`; only port 443; never an IP literal (IPv4 or IPv6);
  only from `127.0.0.1`; only to `api.anthropic.com`, `claude.ai`, `platform.claude.com`
  (exact names, no wildcard, no sub-domain); deny everything else. Nothing is cached.
  Every request, including denials, is logged to `/var/log/squid/access.log`.
- **The firewall rule is narrower than "localhost".** From `claude-svc` the only thing
  allowed is TCP to `127.0.0.1` port 3128. Everything else is dropped, with a
  rate-limited log line first. The reason: `127.0.0.53`, the system DNS stub, is also
  localhost. Allowing all of loopback would let a job carry data out in DNS names.
- **Its own table.** The file declares, empties and rebuilds only `inet polaris_egress`.
  It never uses `flush ruleset`, so it cannot erase firewalld's inbound rules.
- **Its own loader unit,** `polaris-egress.service` (oneshot, before `network-pre`),
  because the distro's `nftables` service runs `flush ruleset` when it stops.
- **The user is matched by name** (`meta skuid "claude-svc"`). The runbook checks that the
  number nft stores equals `id -u claude-svc`.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Squid started as root, dropping to `polaris-proxy` | The master process stays root, which this step exists to avoid. |
| Allow all of loopback (the roadmap's literal words) | Leaves the DNS stub reachable as a data channel. |
| Allow all loopback but drop `127.0.0.53:53` | Misses any other local listener added later. |
| Use the distro `nftables.service` and `/etc/sysconfig/nftables.conf` | Its stop action flushes every rule on the host, including firewalld's. |
| One nftables ruleset for everything, firewalld off | Replaces the distro firewall manager; one mistake can open inbound or cut SSH. |
| Match the user by number | A number is correct only on this host; a name is readable. The runbook verifies the number. |
| Allowlist with `.anthropic.com` style wildcards | Any sub-domain, including one an attacker can register under a shared host, would pass. |

## Security impact

S2. Two independent walls: the proxy decides by name and port; the firewall rule makes
the proxy the only path. If the agent ignores `HTTPS_PROXY`, uses a raw socket or tries
DNS, the packet is dropped. Residual risk, not addressed here: the three allowed names
can themselves carry data (for example an account on the allowed service). That is
limited by S1 (the agent holds no credential and no secret) and by what each job's folder
contains. Behaviour on a real host is proven only by the M0 exit test (S2 row).

## Consequences

CI can prove the policy with a real Squid and the rule file with a real `nft -c`
(`tests/unit/test_host_config_parsers.py`). The job unit built later also sets
`IPAddressDeny=any` and `HTTPS_PROXY`; the firewall rule is a second layer under it.
Harder: if M1 finds the job needs another loopback port, it is added by a PR that changes
this file and its test. Revisit when a managed project needs a package registry (M7's
domain allowlist) or if Squid is replaced.
