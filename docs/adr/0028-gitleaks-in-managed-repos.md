# 0028 — gitleaks in managed repos: pin and scan design

- Status: accepted
- Date: 2026-12-25
- Roadmap step: M0, "GitHub and repo controls" (T-066)

## Context

The roadmap asks for `gitleaks` with a custom `sk-ant-` rule in each managed repo (S4, S12).
ADR 0025 requires its own job and a ruleset with no bypass. The pull request must not be
able to loosen the scan, and the log is public. Tests with fake keys on 2026-12-25 showed
that the obvious setup is unsafe:

- `gitleaks git` exits 0, "no leaks found", when its own `git log` fails.
- Extending the default config also extends its path allowlists: a key in `node_modules/`,
  an `.svg`, a lock file or `gitleaks.toml` passed.
- A key after a NUL byte, or added in a merge commit, was missed with default git flags.
- A `gitleaks:allow` comment hides a key unless a flag turns that off.

## Decision

The owner approved gitleaks **8.30.1** (MIT) on 2026-12-25.

- **Pinned** by version and the SHA-256 of the linux x64 archive, checked before unpacking.
  No action is used. POLARIS's own `host-config-check` job installs the same release so the
  tests run the real scanner; a test keeps the pins equal.
- **Its own job, `gitleaks`**, required by a ruleset whose bypass list is empty.
- **Every commit of the pull request** is scanned, from a full-history fetch with no working
  tree. We run `git log -p -m --text` ourselves and pipe it to `gitleaks stdin`, so a git
  failure fails the job and no path allowlist can apply. Removed lines are dropped. Commit
  messages and file names are included.
- **The config is inline in the workflow.** `.gitleaks.toml` is a copy for local use. Allow
  comments are ignored, and there is no allowlist.
- **All scanner output is discarded.** The job prints one line of its own.

## Alternatives considered

| Option | Why not |
| --- | --- |
| `gitleaks-action` | Third-party code with the token, and more than a scan |
| `gitleaks git` on a checkout | Fails open, reads the pull request's ignore files and applies path allowlists |
| Betterleaks, the author's successor | Young, and not tested here. The obvious candidate if gitleaks stops getting fixes |
| Only an `sk-ant-` pattern with grep | Misses every other kind of secret, encoded ones included |
| Read the config from the base branch | A second source of rules; the workflow is already the trusted-enough copy |

## Security impact

S4 and S12, as support only. The real S4 gate is the collect-time check (M1), before
anything reaches GitHub. This scan runs **after** the push: on a public repository a key it
finds has already leaked and must be rotated.

New supply chain: one binary from the gitleaks release page, run in a job that holds a
read-only token in an earlier step. The checksum stops the file changing later. It does not
prove who built it: the value was taken from the same release page (trust on first use), and
no signature was checked.

Not stopped:

- The pull request edits `policy.yml`, or adds another job named `gitleaks` (ADR 0025).
- UTF-16 text, compressed or encrypted files, a key split into parts, unusual encodings,
  pull request titles and comments, pushes with no pull request.

## Consequences

A false positive cannot be excused. The way out is to rewrite the branch, or for the owner
to disable the ruleset for that merge. A new commit does not clear a finding. The same
pipeline found nothing in this repository's history. gitleaks is feature complete and gets
security fixes only; a version change means a new checksum and an owner decision. Full
history makes the job slower on a large repository.
