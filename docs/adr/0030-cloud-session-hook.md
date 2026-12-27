# 0030 — Cloud sessions enable the pre-commit hook at start

- Status: accepted
- Date: 2026-12-27
- Roadmap step: none (process control requested by the owner); TODO T-395

## Context

Most commits come from Claude Code cloud sessions. Each starts from a fresh clone, where
`core.hooksPath` is unset, so Git does not run `scripts/hooks/pre-commit`: the S12 identity
check, the secret scan of staged files and the commit-time docsync check. The hook is already
tracked as executable (T-391). PR 21 proposed this change but never reached `main`.

## Decision

1. A `SessionStart` hook in `.claude/settings.json` runs
   `git config core.hooksPath scripts/hooks` in the project, only when `CLAUDE_CODE_REMOTE`
   is `true`. A test pins the whole command.
2. It has no matcher, so it also runs on resume, clear and compact. Running it again changes
   nothing.
3. The private denylist is not put in the cloud.

## Alternatives considered

| Option | Why not |
| --- | --- |
| The cloud environment's setup script | Lives outside the repository, so it is not reviewed or tested here, and each environment needs it. |
| Set the path on every machine, not only in the cloud | Would change the owner's local Git settings without being asked. |
| Store the denylist in the cloud environment | It is the list of real names to keep private. Environment settings are stored as plain text. |

## Security impact

S12. Cloud commits are now checked, with the generic patterns only: real project or host
names are not caught there. The new hook runs a fixed command that sets one repository-local
setting. Git then runs a script from the repository at each commit, so a change to
`scripts/hooks/**` changes what runs and needs review. The docsync hooks already run
repository code, so this adds no new kind of trust.

## Consequences

- Easier: cloud commits are checked without anyone remembering a step.
- A failure prints a warning and does not block the session.
- Claude Code's documentation says repository hooks do not run in sessions with several
  repositories or in threads of a Claude Project. There the step is still done by hand.
- Commits made in GitHub's web editor run no hook at all.
- Not proven until a new cloud session shows `core.hooksPath` set.
- Revisit if the denylist must be checked in the cloud, or CI gains a denylist check.
