# 0025 — Frame of the managed-repo policy.yml and how the owner signs off

- Status: accepted
- Date: 2026-12-24
- Roadmap step: M0, "GitHub and repo controls" (T-061)

## Context

The roadmap asks for a `policy.yml` in each managed repo with its rules inline (S6).
T-062 to T-065 say a pull request fails "unless the owner signs off", and neither they nor
the roadmap say how. The workflow runs on pull requests written by an agent or, on a public
repository, by a stranger. Managed repositories are assumed public.

## Decision

The workflow runs on `pull_request` only, with `contents: read`, no actions and no secrets.
It fetches the merge commit without checking out a working tree, and lists the changed
files for the rules to read. It has no sign-off code.

The owner signs off with a **ruleset bypass**. In each managed repo, one ruleset on the
default branch requires only the `policy` check, with Repository admin as a bypass actor
"for pull requests only". Tests and secret scans are required by another ruleset with no
bypass. The owner approved this on 2026-12-24.

## Alternatives considered

| Option | Why not |
| --- | --- |
| The owner approves the head commit; the workflow checks for it | An author cannot approve their own pull request, so it cannot work until the POLARIS App opens them. Needs `pull-requests: read` and the owner's handle in each copy |
| The owner comments with the head SHA | Custom parsing that decides a security question, plus a manual re-run |
| A sign-off label | Any identity with pull request write access, the bot included, can add a label |
| `pull_request_target`, so the base branch's copy runs | Gives a job that handles untrusted changes a stronger token and secrets. Forbidden here |
| `actions/checkout` pinned to a SHA | Third-party code for one fetch, and it writes the pull request's files to disk |

## Security impact

S6, and it supports S7. A fork pull request gets a read-only token and no secrets, and this
workflow asks for no more.

**A pull request can change its own check.** `pull_request` runs the pull request's copy of
the file, so a change to it can report a pass.

What limits this:

- The POLARIS App has no `Workflows` permission, so GitHub should refuse the agent's push to
  `.github/workflows/` (S7). **Not yet proven**: that is the M0 exit test.
- The `CODEOWNERS` template lists `/.github/` (ADR 0024). Advisory.
- The owner reads the diff before merging.

What it does not stop:

- A fork pull request, or any credential with `Workflows` permission, can rewrite the file.
- A required check is matched by name, so another workflow with a job named `policy` can
  report it. Requiring it from GitHub Actions does not help, because both are Actions.
- GitHub's push rulesets, which can block file paths, do not cover public repositories.
- The merge function that will refuse protected paths (M5) does not exist yet.

So the owner reads every pull request that touches `.github/`, whatever the check says.

## Consequences

- A bypass is per pull request, not per rule: it waves through every rule in the `policy`
  job. So a check that must never be bypassed, the secret scan first (T-066), goes in its
  own job and ruleset.
- Anything signed in as the owner can use the bypass, an assistant session included. The
  bot must never be a bypass actor.
- The setup is by hand in each repo (T-067), and nothing here can check it was done.
- A pull request with merge conflicts does not run the check, and an unapproved run from a
  first-time contributor waits. A required check then stays pending, which blocks.
- Revisit when the POLARIS App opens pull requests (an approving review becomes possible),
  or when the merge function exists.
