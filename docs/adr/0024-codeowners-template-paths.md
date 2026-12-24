# 0024 — Protected paths in the managed-repo CODEOWNERS template

- Status: accepted
- Date: 2026-12-24
- Roadmap step: M0, "GitHub and repo controls" (T-060)

## Context

The roadmap asks for a `CODEOWNERS` covering `.github/`, `tests/acceptance/`, benchmark paths,
`CLAUDE.md` and `docs/polaris/` (S6). It names no benchmark path. It also leaves out files that
change what an agent may do, or what the secret scan ignores, so an agent could loosen its own
controls in a change nobody was asked to review.

## Decision

The template lists the roadmap paths, with `/benchmarks/` as the benchmark path, and adds
`.claude/` (at any depth), `/.mcp.json`, `/.gitleaks.toml` and `/.gitleaksignore`. Its only
owner is the placeholder `@example-owner`; a real handle goes into each managed repo's copy.
The owner approved these on 2026-12-24.

## Alternatives considered

| Option | Why not |
| --- | --- |
| The roadmap list only | An agent could add hooks or tools, or tell the secret scan to ignore a key, unreviewed |
| `/.claude/` (top level only) | Settings added in a subfolder such as `src/.claude/` would not ask for review |
| `*` (every file) | Every change would ask for the owner, so the protected ones no longer stand out |

## Security impact

S6 and S12. A change to a listed path asks the owner for review. **This is advisory.** It blocks
nothing until a ruleset in the managed repo requires code owner review, and that can only be
turned on once pull requests are opened by the POLARIS GitHub App, because an author cannot
approve their own. On GitHub Free, code owners work in public repositories only.

Not covered: `CLAUDE.local.md`, a `.mcp.json` below the top level, instruction files of other
tools, and any benchmark kept outside `/benchmarks/`. Dependency manifests and migrations are
left to the `policy.yml` rules (T-064, T-065).

## Consequences

A managed repo that keeps benchmarks elsewhere must add its own line above the block, since the
last matching line wins. Revisit if the agent starts reading another file as instructions or
settings, or if a private repository on GitHub Free becomes a managed repo.
