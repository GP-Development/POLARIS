# 0022 — Log claude-svc in with claude auth login

- Status: accepted
- Date: 2026-12-24
- Roadmap step: M0, "Egress proxy and job unit" (the one-time login); TODOs T-058, T-059

## Context

Agent jobs run as `claude-svc` and call the model with the owner's Claude subscription, so
that account needs a login on the host. The roadmap says to use `claude setup-token`. That
command only prints a long-lived token, which would then have to be stored and passed to
each job in an environment variable. CLAUDE.md says secrets are never read from environment
variables.

## Decision

Log in once with `claude auth login`, run as `claude-svc` through the egress proxy (runbook
step 16). Claude Code writes the login to
`/var/lib/claude-svc/.claude/.credentials.json`, mode `0600`, in a folder with mode `0700`,
both owned by `claude-svc`. The owner never sees or copies the token. The block starts
nothing unless the proxy and the egress rule are active.

## Alternatives considered

| Option | Why not |
| --- | --- |
| `claude setup-token`, as the roadmap says | The owner would handle a long-lived token, and a job would receive it in an environment variable. |

## Security impact

S2: the login and every later call go through the proxy. This is the first POLARIS secret on
the host.

It is kept outside `/etc/polaris/secrets/`, unlike other secrets: Claude Code manages its own
file, and the job unit hides `/etc/polaris`.

Residual risk: a job runs as `claude-svc`, so a tricked agent can read this file. The proxy
limits where it could send it, but the model service is on the allowlist. A snapshot or copy
of the host also holds the login.

**Planned mitigation, not built.** The job's settings (T-106) should deny the agent's tools
this file, with a `Read` deny rule and the sandbox's credential deny
(`sandbox.credentials.files`), and refuse to run without the sandbox. This needs `bubblewrap`
and `socat` on the host (new dependencies, the owner's call) and is unproven under the job
unit. Hooks and local MCP servers run outside the sandbox. Until it is built and tested, the
residual risk above stands in full.

## Consequences

- Easier: no token is typed, pasted or put in a job's environment.
- Harder: the owner approves the login in a browser, and a lost host or snapshot means
  ending the session from the account settings and logging in again.
- The owner reported that step 16's Verify output matched on a host on 2026-12-24.
- Revisit if Claude Code changes where or how it stores the login, or if jobs stop using a
  subscription login.
