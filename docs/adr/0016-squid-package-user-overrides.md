# 0016 — Replace the Squid package's folder and log rotation rules

- Status: proposed
- Date: 2026-12-24
- Roadmap step: M0, "Egress proxy and job unit" (T-386)

## Context

POLARIS runs Squid as `polaris-proxy` (ADR 0003). The distro package assumes its own user,
`squid`. On the owner's host Squid ran until a restart, then failed with "Cannot open
'/var/log/squid/access.log' for writing": the package's `/usr/lib/tmpfiles.d/squid.conf`
had given the log folder back to `squid`. The package also, on upgrade, runs
`chown -R squid:squid` on the log and cache folders, and its logrotate file runs
`squid -k rotate`.

## Decision

- Replace the package's tmpfiles file with `/etc/tmpfiles.d/squid.conf`: the log and cache
  folders belong to `polaris-proxy`, and recursive lines repair the files inside. The log
  folder keeps the package's shape, group `root` and mode 0770, so logrotate can rename files.
- Replace `/etc/logrotate.d/squid`: rotation signals the service with `systemctl kill -s USR1`.
  Squid's own rotation count is pinned to 0.
- Runbook step 8 creates the folders from that same file, and is verified after a restart.
- `setup-host.sh` stops after step 8's commands for the restart, and takes `--from N` to
  carry on. This adds to ADR 0011; its guards and confirmations are unchanged.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Run Squid as `squid` | Gives up the separate, empty account of ADR 0003 and the roadmap. |
| `LogsDirectory=` in the service drop-in | Fixes ownership at start only, leaves the package's boot rule fighting it, and does not repair the files after an upgrade. |
| Fix ownership in an `ExecStartPre=` that runs as root | Adds a root command to every start of the proxy. |
| Keep `squid -k rotate` with `cache_effective_user polaris-proxy` | Still depends on a second program finding the PID file and hides its errors. |
| Folder owned `polaris-proxy:polaris-proxy` 0750 | logrotate would need to override file permissions to rename files there. |

## Security impact

S2. The `squid` account loses all access to the logs and cache. Only `polaris-proxy` and root
can enter the log folder. systemd-tmpfiles changes owners as root inside a folder the proxy
can write: it does not follow symbolic links, and `fs.protected_hardlinks=1` (the RHEL
default, not set by this repo) stops the proxy planting a hard link to another file.

## Consequences

- Two more files to keep in step with the package. A new release that adds a folder or a
  log path needs a change here.
- After a Squid package upgrade the host is restarted and step 8 verified. Between the
  upgrade and that restart the proxy may be down. It fails closed: the agent has no other
  way out.
- **Unproven on a host:** the restart, the upgrade path, and whether SELinux lets the
  weekly logrotate timer signal the service.
