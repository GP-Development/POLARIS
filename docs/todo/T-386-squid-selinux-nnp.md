---
id: T-386
title: "Let Squid enter its SELinux domain under NoNewPrivileges"
status: in_review
priority: P0
produces: [deploy/system/selinux/polaris_squid_nnp.cil, docs/adr/0015-squid-selinux-nnp-transition.md, docs/adr/0016-squid-package-user-overrides.md, deploy/system/tmpfiles.d/squid.conf, deploy/system/logrotate/squid, docs/runbook.md, docs/security/controls.md]
blocked_by: []
updated: 2026-12-24
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-386 — Let Squid enter its SELinux domain under NoNewPrivileges

## Goal

Squid starts on an Enforcing RHEL-compatible 9 host, runs in the `squid_t` SELinux domain, and keeps `NoNewPrivileges=yes`.

## Who does it

**Both**

- Claude Code: writes the tests, the policy module, the ADR, the controls row and the runbook text.
- Owner: copies the files to the host, applies them by hand, runs Verify and merges.

## Definition of done

- [x] A policy module allows only `init_t` to `squid_t` `process2 nnp_transition`, with tests.
- [x] The runbook installs, verifies and undoes it, and says how to recover a half-done step 8.
- [x] The package's boot, upgrade and rotation rules no longer assume the `squid` user (tests only).
- [ ] On the host, step 8 Verify matches after a restart.
- [ ] On the host, the running Squid process is in `squid_t` and step 8 Verify matches.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Found 2026-12-24 at runbook step 8: `NoNewPrivileges=yes` blocked the SELinux transition, so Squid stayed in `init_t`, could not create its PID file and exited.
- Owner decision: keep `NoNewPrivileges=yes`; add a narrow module; never disable or set permissive.
- Security invariant(s): S2.
- Related: T-047 (the files), T-048 (the host apply).
- Host run, 2026-12-24 (reported by the owner): the module works (`squid_t`, allowed 200, denials 403, no AVC). After a restart Squid could not open `access.log`, because the package's tmpfiles rule gave the folder back to `squid`. Fixed in the same PR (ADR 0016).
