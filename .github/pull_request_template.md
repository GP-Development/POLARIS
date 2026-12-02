<!--
Title: start with [privileged] if this PR adds or changes anything under deploy/system/.
Fill EVERY section. Write for a reader who wants to understand the system fully: plain
words, short sentences, the reason behind each choice. Use only fictional values (S12):
example-project, example-repo, example-host, owner@example.com.
-->

## Summary

What changed and why, in a few sentences. Step: `mN/NN-short-name`. TODO: `T-NNN`.

## Roadmap step and invariants

- TODO(s) this serves, and the roadmap section each points to (quote the lines):
- Invariants (S1 to S12) this serves, or "none, because ...":
- TODO status changes: list them (`in_progress`, `done`, `dropped`). Roadmap boxes are
  frozen: do not tick any.

## Security, said out loud

For each control added or changed: what it protects, from whom, and what would happen
without it. Say which of its properties are proven by a test in this PR and which can
only be proven later (and by which test).

| Control | Protects | From whom | Without it | Proven by |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

Residual risks and accepted trade-offs:

## Identifying data check (S12)

- [ ] No real project, repo, host, IP, account, ID, email, phone, key or name in any file.
- [ ] No secret read, printed, logged or committed. Secrets are files, never env vars.
- [ ] The pre-commit hook ran (it needs your local denylist) and passed.

## Privileged files

- [ ] This PR touches `deploy/system/` (title starts with `[privileged]`): yes / no.
- [ ] Nothing here was applied to any host by Claude Code. The owner applies each file by
      hand, as admin, following the runbook.
- [ ] Files touched, and the runbook step that installs each:

## Documentation updated

| Change | Doc | Done |
| --- | --- | --- |
| Security control added or changed | `docs/security/controls.md` | |
| How a task, job, file or record moves | `docs/architecture/data-flow.md` (say "no change" and why) | |
| Design choice the roadmap did not make | `docs/adr/NNNN-title.md` | |
| Setup, recovery or operations | `docs/runbook.md` | |
| New config key | `config.example.toml`, with a comment | |
| Work started, finished or dropped | its `docs/todo/T-NNN-*.md` file | |

## Decisions the roadmap did not make

List each one and where it is recorded (ADR number). Say if any differs from the
roadmap's wording.

## Not in this step

What was left out on purpose, with a pointer to the roadmap line.

## Dependencies

- [ ] None added. Or: what, why, what it replaces, licence, maintenance state (the owner decides).

## How to verify

Commands the reviewer runs, with the expected result.

## Checks run

- [ ] `ruff check` and `ruff format --check`
- [ ] `mypy --strict` on the new Python
- [ ] `pytest` (and `python3 -m unittest discover tests/unit`)
- [ ] pre-commit hook
- [ ] Anything skipped, and why (say so plainly):
