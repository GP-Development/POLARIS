# 0020 — Cloud sessions enable the pre-commit hook at start

- Status: proposed
- Date: 2026-12-24
- Roadmap step: none (process control requested by the owner); TODO T-391

## Context

Most commits come from Claude Code cloud sessions. Each starts from a fresh clone.
`scripts/hooks/pre-commit` was committed as 100644 and nothing set `core.hooksPath`, so Git
did not run the S12 identity check or the commit-time docsync check. This was seen on a real
commit: Git printed that the hook was ignored.

## Decision

1. Commit the hook as executable.
2. A `SessionStart` hook in `.claude/settings.json` runs
   `git config core.hooksPath scripts/hooks` in the project, only when `CLAUDE_CODE_REMOTE`
   is `true`. A test pins the whole command.
3. The private denylist is not put in the cloud.

## Alternatives considered

| Option | Why not |
| --- | --- |
| The cloud environment's setup script | Lives outside the repository, so it is not reviewed or tested here, and each environment needs it. |
| Set the path on every machine, not only cloud | Would change the owner's local git settings without being asked. |
| Store the denylist in the cloud environment | It is the list of real names to keep private. Environment settings are stored as plain text. |

## Security impact

S12. The check now runs on cloud commits, with the generic patterns only. The new hook runs
a fixed command that sets one repository-local setting. Git then runs a script from the
repository at each commit, so a change to `scripts/hooks/**` changes what runs and needs
review. The docsync hooks already run repository code, so this adds no new kind of trust.

## Consequences

- Easier: cloud commits are checked without anyone remembering a step.
- `SessionStart` cannot block a session. A failure prints a warning only.
- Repository hooks do not run in sessions with several repositories
  (Claude Code docs, "Settings in cloud sessions").
- Not proven until a new cloud session shows `core.hooksPath` set.
- Revisit if the denylist must be checked in the cloud, or CI gains a denylist check.
