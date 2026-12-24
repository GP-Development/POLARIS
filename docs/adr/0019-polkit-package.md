# 0019 — Step 14 installs polkit and starts it

- Status: proposed
- Date: 2026-12-24
- Roadmap step: M0, "Egress proxy and job unit", fourth item; TODO T-390

## Context

Runbook step 14 failed on a new RHEL-compatible 9 host: `/etc/polkit-1/rules.d` did not exist.
No step installed polkit. CentOS Stream 9 lists the `polkit` package in its server,
workstation and desktop groups, not in `core`, which is what a Minimal Install uses
(`comps-centos-stream-9.xml.in`). The owner installed it by hand and step 14 then passed.

polkit is a privileged service and a new explicit dependency, so the owner decides. Its spec
(`polkit.spec`, CentOS Stream branch `c9s`) shows what it brings: `pkaction`, `pkcheck`,
`polkitd` (which drops to the account `polkitd`), the setuid-root programs `pkexec` and
`polkit-agent-helper-1`, and a `rules.d` folder owned by `polkitd` with mode 0700. Licence:
LGPLv2+ (`polkit-libs` also carries the licences of its JavaScript engine). Red Hat backports
security fixes; the newest when this was written was 0.117-16 (May 2026, CVE-2026-4897).

`polkit.service` has no `[Install]` section, so it cannot be enabled; D-Bus starts it on
demand. `polkitd` writes its messages to the system log only once it runs, and step 14 read
that log before anything had asked polkit a question.

## Decision

1. Step 14 runs `dnf -y --setopt=install_weak_deps=False install polkit` before anything
   uses it, then `systemctl start polkit`. Both are safe to repeat.
2. Verify checks `systemctl is-active polkit`, and reads the journal after Check A.
3. Missing journal lines are not a failure. Check A is the proof that the rule is loaded. A
   line with `Error` means stop.
4. The polkit rule does not change.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Default `dnf install` | Also installs `polkit-pkla-compat`, a reader for an old rule format that POLARIS does not use. More code that runs on each decision. |
| No polkit: give `polaris` `sudo` rules for `systemctl` | A wider right, matched on command text. ADR 0010 chose polkit. |
| Remove the setuid bit from `pkexec` | A package upgrade puts it back, and it is a change this project would have to watch. Not decided here. |
| Rely on D-Bus to start polkit | The journal stays empty until the first question, and a missing daemon shows only later. |
| Require the journal lines | Never seen on a host by the author. A check that can fail on a good host teaches the owner to ignore it. |

## Security impact

Touches S1 and S11: the rule that enforces them needs this package to have any effect. Nothing
is given to `polaris` or `claude-svc` beyond the rule of ADR 0010.

New risk: two setuid-root programs on the host. A flaw in one can give a local user root
(CVE-2021-4034 in `pkexec`, fixed in current packages). Job units set `NoNewPrivileges=yes`,
so setuid has no effect inside a job. Updates by hand (ADR 0004) are what keeps it patched.
The default policies that other packages ship also start to apply.

ADR 0010 says `polaris` can read the rule file. With the folder at 0700 `polkitd` it cannot.
That is stricter than described and changes no decision there.

## Consequences

- Easier: step 14 works on a Minimal Install.
- Harder: one more package and daemon to keep updated.
- A host where polkit is already installed keeps what it has, including
  `polkit-pkla-compat` if present.
- Not proven on a host: that `start` needs no reboot after the install, that the journal
  lines appear, and the package groups of other RHEL-compatible distributions.
- Revisit if the host target changes (ADR 0002) or polkit changes how it logs.
