# 0027 — Content rules of the managed-repo policy.yml

- Status: accepted
- Date: 2026-12-25
- Roadmap step: M0, "GitHub and repo controls" (T-063, T-064, T-065)

## Context

The roadmap names three more rules for `policy.yml` (S6): acceptance-test edits, dependency
manifest changes and risky SQL in migrations. It does not say which files or statements
count. Acceptance-test edits already fail the protected-paths rule (ADR 0026). The rules run
on changes an agent or a stranger wrote, and the log is public.

## Decision

The owner approved these on 2026-12-25. Three more functions in the `policy` job, so one
bypass still covers them (ADR 0025). Each prints only its own labels and counts.

- **`rule_test_harness`** fails on `conftest.py`, `pytest.ini`, `.pytest.ini`, `tox.ini` or
  `noxfile.py` at any depth. This is T-063's distinct part: config outside
  `tests/acceptance/` that can switch those tests off.
- **`rule_dependency_manifests`** fails on a list of manifest, lockfile, container and
  registry-config names, matched on the file name. The list is in the workflow.
- **`rule_risky_sql`** looks at everything under a folder named `migrations` or `migration`.
  It fails when an existing file there is changed or deleted (forward-only), when a new
  `.sql` file holds a risky word or phrase anywhere, comments included, when a new migration
  is `.py`, `.js`, `.ts`, `.rb` or `.go` code, and when an entry cannot be read as a plain
  file without NUL bytes. Content is read from git objects; nothing is checked out.
- All three ignore ASCII letter case.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Drop T-063 as covered | Leaves the `conftest.py` gap that ADR 0026 lists |
| Strip SQL comments and strings before matching | A small parser in shell is where a statement can be hidden |
| Parse SQL with a library | A new dependency, and code from the internet in the job |
| Let code migrations pass | A destructive Django or Alembic migration would pass without a word |
| Match manifests only at the root | Monorepos keep them deeper |

## Security impact

S6. No new permission, action, secret or dependency. A rule that crashes counts as failed.

These are tripwires that ask a human to look. They are not proof. Not caught:

- Installs written into scripts or Makefiles, vendored code, `curl | sh`, a submodule
  pointer bump, ecosystems not on the list.
- SQL outside migration folders; SQL assembled from strings; a psql `\i` include; a comment
  placed inside a two-word phrase (`set /**/ not null`); XML or YAML migrations; other
  suffixes (`.psql`, `.mjs`, `.java`, `.cs`, `.php`); slow or locking but non-destructive
  changes.
- Test config of other languages, and test helpers or code under test.
- Everything in ADR 0025: the pull request runs its own copy of the workflow.

## Consequences

Expect harmless failures: `ON DELETE CASCADE`, `EXECUTE FUNCTION` in a trigger, a keyword in
a comment, a new Django `__init__.py`, a tool setting in `pyproject.toml`, an ordinary
`conftest.py` fixture. Each needs a bypass. A rule that fires so often that the owner stops
reading is worse than none, so revisit the lists if that happens.
