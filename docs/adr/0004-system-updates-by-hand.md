# 0004 — System updates: by hand, all updates, timers masked

- Status: proposed
- Date: 2026-12-02
- Roadmap step: M0, "Host and users", second line ("Automatic security updates"); build step `m0/01-host-runbook`

## Context

The roadmap says "Automatic security updates". Two facts make a plain automatic timer
unsafe at M0. First, an update can restart a service (the proxy, the database, SSH) in the
middle of a job and break it, or replace a package that the cage depends on. Second,
nothing at M0 knows whether a job is running: the reconciler that could know arrives in M2.
The owner chose to take **all** updates (not only security ones), with the safeguards
below. This **deviates from the roadmap's wording**, so it is recorded here and in the PR.

## Decision

- At M0 the owner updates by hand, between tasks, with `sudo dnf upgrade`. The runbook
  first checks that no `polaris-job@` unit is running.
- All updates are taken, **including the cage packages** (OpenSSH, Squid, nftables,
  firewalld, PostgreSQL, SELinux policy). The owner declined an exclusion list.
- The `dnf-automatic` package is installed only so its reviewed settings file
  (`deploy/system/dnf-automatic/automatic.conf`) is in place. All four of its timers are
  **masked**. The file says `apply_updates = no` and `reboot = never`, so unmasking a timer
  by habit would only download.
- Safeguards: the clean-boot snapshot must exist before the first upgrade; take a fresh
  one after the first successful update; check monthly that a snapshot exists and can be
  restored; after every upgrade run the Verify commands of runbook steps 7 to 12 again;
  never reboot automatically.

**Required follow-up (must be built; not optional).** Automatic updates that run only
when no job is active. It needs the idle signal from the reconciler, so the earliest
home is M2. Until then updates stay manual. The roadmap does not list it. **Proposed
roadmap line for the owner to decide on (not applied by this PR):**

> M2, step 6 (watchdog) or a new step: **Idle-gated updates** — a timer runs
> `dnf upgrade` only while no `polaris-job@*` unit is active and the reconciler reports
> idle; it never reboots; it logs to the journal; the masked `dnf-automatic` timer is
> replaced by this one. Test: with a fake active job unit the update refuses to run.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Security-only updates, applied automatically, no reboot | Matches the roadmap, but can still restart a service mid-job. Not chosen by the owner. |
| Security-only, download only; owner applies | Safe, but not automatic. Close to the chosen path. |
| All updates automatically at night | Nothing prevents a clash with a long job, and no one reads the result. |
| Timer with a systemd `ExecCondition` that skips while a job unit is active | No job units exist at M0, so the guard cannot be tested. Right idea for the follow-up. |
| Exclude cage packages from updates | Safest for the cage, but declined by the owner. |

## Security impact

No numbered invariant changes. Patching hygiene supports S9. The accepted risks: the host
is exactly as patched as the owner's habit, and an update done by hand can still replace a
cage package and silently change it (a new default, a changed unit). Mitigations are the
snapshot, the re-verify rule and no automatic reboot. A manual process is not a control
that a test can enforce; the runbook's Final check lists it so it is not forgotten.

## Consequences

Predictable: nothing changes the host while a job runs. Harder: the owner must remember;
an unpatched window can open after a missed month. Revisit when the idle-gated update is
built (M2), or immediately if a serious vulnerability lands in a cage package: update then,
by hand, between tasks.
