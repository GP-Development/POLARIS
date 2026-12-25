# 0029 — How the M0 exit test proves each invariant

- Status: proposed
- Date: 2026-12-25
- Roadmap step: M0, "Exit test"; TODOs T-077 to T-083

## Context

The roadmap gives one table: five checks and their expected result, run by
`tests/invariants/m0.sh` as admin. T-083 adds an early S5 check. It does not say how to run
code inside a job unit whose command is a placeholder, how to tell a real refusal from a
timeout or a typo, how to read an empty secrets folder, how to scan from outside, or how a
token reaches the script before the token code exists (T-097).

## Decision

| Choice the roadmap did not make | Decision |
| --- | --- |
| Verdicts | Each line starts as FAIL. Exit 0 only if all six say PASS. SKIP fails the run. |
| S1 target | A planted dummy file (0600, `polaris`), every existing secret file, and the folder. Opened, never read. |
| S1 where | In the real job unit, and as `claude-svc` outside it: the unit hides `/etc/polaris`, which would mask wrong file modes. |
| Running in the unit | A drop-in in `/run` that sets only `ExecStart`, `StandardOutput` and `StandardError`. Any other drop-in or unit file fails the check. |
| S2 "refused" | Squid's 403 through the proxy, with 200 for the model API. Direct: root first reaches the address, then the job fails and the nftables drop counter rises. |
| S2 model call | `claude -p` with the smallest model, one turn, no tools. |
| S7 check run | POST naming a commit of all zeros. A token without the permission gets 403; one with it cannot create anything. |
| S7 workflow | A branch holding a workflow that can only be started by hand, does nothing and has no permissions. |
| S5 early | The App's repository list lacks the POLARIS repo, then a push of an empty commit to `main`. Owner's choice. |
| S9 | An `nmap -oG` file from a scan over a second, host-only adapter, checked against the machine's own addresses. Owner's choice. |
| Token | Made on the owner's computer by a runbook block, pasted at a hidden prompt, held in `/run`, revoked at the end. Owner's choice. This departs from "secrets live in `/etc/polaris/secrets/`" so that the token is never written to disk. |
| Instance values | `/etc/polaris/m0.conf`, root-owned, parsed as data. No config loader exists yet; M1 may move these keys into `config.toml`. |
| Least privilege | `git`, and `curl` whenever it carries the token, run as `polaris`, not root. S2's reachability check runs `curl` as root, with no token. |
| New host package | `git`, from the distribution (GPL-2.0). Owner approved. Needed again in M1. |
| New package on the owner's computer | Nmap, for S9. Owner approved by choosing this scan. |

## Alternatives considered

| Option | Why not |
| --- | --- |
| `systemd-run` with the unit's settings copied | Tests a copy, not the unit that will run jobs. |
| Treat any failed connection or push as "refused" | A typo, a dead proxy or an expired token would pass. |
| GitHub's REST API instead of `git push` | Not a push, and its refusal is less specific. |
| A token file in `/etc/polaris/secrets/` | Puts the token on disk and in any snapshot taken meanwhile. |
| Making the token on the host | The long-lived private key would touch the host. |
| Read-only proof for S5 | T-083 asks for a refused push. |
| Scanning the Windows or NAT side | Tests the network around the host, not its firewall. |

## Security impact

S1, S2, S5 (early), S7, S9, S11. The script is privileged code: root, plus a live App token.

- **It can write to GitHub if a control is broken:** a probe branch (removed by the script),
  and one empty commit on the POLARIS `main`. Both are chosen so nothing runs and no file
  changes. A check run cannot be created.
- **It touches the host:** a canary file, a drop-in under `/run`, a job folder, a `/run`
  folder, and `daemon-reload`. All are removed.
- **Token exposure:** a process already running as `polaris` or root could read it during the
  run. It lives one hour at most and is revoked.
- **Not proven by it:** the unit's `IPAddressDeny` on its own, DNS via `127.0.0.53`, IPv6,
  UDP, the networks around the host, or that a control stays in place afterwards.
- **Trust:** the S9 file is the owner's own record; a forged one is not detected.

## Consequences

Easier: one command shows whether the cage holds, and it can be rerun after every change.
Harder: each full run needs a fresh scan and a fresh token, so it cannot run unattended, which
the roadmap's "every deploy" and "weekly" reruns will need solved (M2 and later). GitHub's
refusal texts are matched exactly, so a wording change turns a PASS into a FAIL until updated.
Revisit when T-097 mints tokens, when M1 replaces the unit's placeholder command, and if the
model call shows that `~/.claude.json` must be writable.
