# 0026 — Matching and reporting of protected paths in policy.yml

- Status: accepted
- Date: 2026-12-25
- Roadmap step: M0, "GitHub and repo controls" (T-062)

## Context

The first `policy.yml` rule (S6, frame in ADR 0025) fails a pull request that changes a
protected path. The pull request's author chooses every file name and may be a stranger. The
log of a public repository is public. One ruleset bypass waves through every rule in the job.

## Decision

The owner approved these on 2026-12-24.

- **Same list as `CODEOWNERS`** (ADR 0024), written inline. A test keeps the two equal and
  refuses pattern forms the matcher cannot read.
- **Stricter matching than `CODEOWNERS`.** ASCII letter case is ignored. An entry that is
  itself a protected folder, or a parent of one, matches: that is a file, symlink or submodule
  put where a folder was.
- **Each rule runs in its own subshell** inside one step. Any non-zero result fails the job
  and the later rules still run. No `if:`.
- **A failure prints our own pattern and a count**, never a file name.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Match exactly as `CODEOWNERS` does | `claude.md` is read as `CLAUDE.md` where case is ignored, and a symlink named `.claude` is not "inside" `.claude/` |
| A path filter or a third-party "changed files" action | A filtered-out required check stays pending, and an action is new third-party code |
| One job per rule | Repeats the fetch, and each job must be required in the ruleset (changes ADR 0025) |
| Rules in one script, stopping at the first failure | One bypass would wave through rules nobody saw |
| Print cleaned-up file names | Still text the author chose, such as a name that reads as advice to bypass |

## Security impact

S6, and it supports S7. No new permission, action, secret or dependency. The job fails closed
on a crash, a missing list or a missing rule.

Not stopped:

- The pull request edits `policy.yml`, or another workflow reports a job named `policy`
  (ADR 0025).
- Indirection: an unprotected file that a protected one imports, links to or runs, such as a
  file pulled into `CLAUDE.md`, a script a hook calls, or a `conftest.py` above the
  acceptance tests.
- The gaps ADR 0024 lists: a nested `.mcp.json`, `CLAUDE.local.md`, other tools' files.
- Letter-case folding beyond ASCII that some filesystems apply.
- A symlink above a nested `.claude/`, pointing at a folder that holds one.

## Consequences

A harmless file named like a protected folder or its parent, or differing only in case, fails
and needs a bypass. A managed repository that keeps benchmarks elsewhere must add its path to
both templates' copies. Revisit if the agent starts reading another file as instructions, or
if a rule needs more than the list of changed paths.
