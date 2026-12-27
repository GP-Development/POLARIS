# 0032 — Public repository checklist, ahead of M7

- Status: accepted
- Date: 2026-12-27
- Roadmap step: M7, pre-publish checklist (T-360, T-361)

## Context

The roadmap wants a checklist completed in M7, **before** this repository goes public. It is
public already. So the check is overdue, not early: S12 has to hold now. T-360 was waiting for
M6 to be done (T-343), which is months away.

Most of S12 can be checked by anyone. Private names cannot: only the owner's denylist knows
them, and it stays on the owner's computer (ADR 0030). The pre-commit hook uses it on new
lines only, and only in clones that have it. Commits made in the cloud were never checked
against it.

## Decision

The owner approved this on 2026-12-27.

- **T-360 and T-361 are done now.** T-360 no longer waits for T-343. The roadmap text is
  unchanged. The other M7 work stays where it is.
- **A small script, `scripts/scan_history.py`, checks the denylist against everything** the
  repository has held. It runs on the owner's computer, has no network access, and prints
  places, never words. It tests itself on each run and fails closed.
- **The checklist is a runbook section** that is repeated before each milestone is marked done.
- **Older commits keep their author fields.** The history is not rewritten. New commits and
  pull requests leave the owner's name out.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Wait for M7 | The exposure exists today |
| Make the repository private until M7 | The owner's call. It does not undo copies, and rulesets and code owners need a paid plan on private repositories |
| `git log -p` piped to `grep -f denylist` | Prints the matches, says "clean" when git fails, skips binary files and merge changes, and finds nothing if the denylist has Windows line endings |
| Put the denylist in CI or the cloud | It is the list of names to keep private (ADR 0030) |
| Rewrite the history to remove author names | Needs the ruleset off and a force push, breaks every commit id cited in the docs, and cannot reach closed pull requests or copies |

## Security impact

S12. The script adds a detective control: it finds a leak after the fact and prevents nothing.
The pre-commit hook is still the only check before a push. The script reads the denylist, so
it must never gain network access or print a match; tests hold it to both.

## Consequences

- The owner learns about a leak of a private name, which no cloud or CI check can see.
- It is manual. A skipped run is silent.
- Not covered: check logs and review summaries, pictures and compressed files, commits that
  nothing points at any more, and other people's copies.
- Revisit if GitHub changes how pull request commits are published, or if the denylist check
  can run on the POLARIS host.
