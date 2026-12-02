# 0007 — docsync security baseline

- Status: accepted
- Date: 2026-12-02
- Roadmap step: none (out-of-band process step requested by the owner)

## Context

`scripts/docsync.py` reads every file in the repo and runs on every commit and in CI.
That makes it a good place for a mistake to spread, and a good place to catch one. It
parses untrusted text (front matter, links, globs, config), runs a subprocess, writes
files, and scans for secrets whose output ends up in logs. ADR 0006 adopts the tool;
this record fixes the security rules it must keep so each one can be tested.

## Decision

Each rule below is enforced by the engine and covered by a test in
`tests/unit/test_docsync.py` unless noted.

1. **Standard library only, no network.** The engine imports only the modules on an
   allowlist and no network, serialization or FFI module (`socket`, `urllib`, `pickle`,
   `ctypes`, `importlib` and others). `docsync.py self-test` parses the engine with `ast`
   and fails on a violation. CI runs it with nothing installed.
2. **No dynamic code.** No call to `eval`, `exec`, bare `compile` or `__import__`; no
   `os.system`, `os.popen`, `os.exec*` or `os.spawn*`. Checked by `self-test`.
3. **Only `git` runs, never through a shell.** Every subprocess call is a list that
   starts with `"git"`, has `shell=False`, passes `-c core.fsmonitor=false` (a hostile
   repo config cannot make git run a program), sets `GIT_TERMINAL_PROMPT=0` and a
   timeout. Checked by `self-test`.
4. **Paths are untrusted.** Absolute paths, `..`, backslashes and NUL are rejected;
   after joining to the repo root the resolved path must still be inside it. Symlinks
   are never followed when hashing; a Markdown symlink that leaves the repo is not read.
5. **Atomic writes, narrow targets.** Writes go to a temp file in the same directory,
   then `os.replace`. Only generated files, generated blocks, scaffolded ADRs and the
   ledger are written.
6. **Secret scan on every commit and in CI.** Every tracked or new non-ignored text file
   is scanned for private keys, cloud and provider tokens, JWTs and assigned secrets.
   Staged mode reads the index, not the working tree. Zero files scanned is a failure.
   Findings print `path:line`, the pattern name and a redaction, never the value.
   False positives need an entry keyed by value hash **and** path, with a reason; a
   stale entry fails. The hash helper is local only.
7. **Env files stay untracked.** A tracked `.env` or `.env.*` other than `*.example`
   fails, and `.gitignore` must keep the lines that ignore them.
8. **Workflows are least-privilege.** Every workflow needs a top-level `permissions:`
   block, may not use `pull_request_target`, and any action it uses must be pinned to a
   full commit SHA. (POLARIS workflows currently use no third-party actions.)
9. **The ledger is guarded.** Claude Code is denied `Edit`/`Write` on
   `docs/.docsync-state.json` in `.claude/settings.json`; the ledger changes only through
   `sync` and `review`. A review note must be at least 30 characters and name every
   stale dependency.
10. **S12 still applies.** Test fixtures and docs use the fictional names only. The
    existing identity pre-commit check keeps running in the same hook.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Use a YAML or TOML-writing library for front matter | New dependency; a hand-written subset that rejects unknown keys is smaller and catches typos |
| Rely on a hosted secret scanner only | Not available offline or on a pre-commit; it also would not enforce our allowlist rules |
| Scan the working tree in the hook | A staged blob can differ from the file on disk; the hook must check what is committed |
| Allow `actions/checkout` pinned by SHA | Reasonable, but a new third-party dependency is the owner's call (`CLAUDE.md`); the existing workflows fetch with the built-in token instead |

## Security impact

Touches S12 (no identifying data) by adding a second line of defence for secrets, and
supports S5 (owner reviews every repo change) by making review notes visible in diffs. It
changes nothing about who can reach what on the host. No privileged files are involved.

## Consequences

- Easier: a leaked key or an unpinned action fails the commit and CI, with no secret in
  the log.
- Harder: legitimate test fixtures that look like secrets need an allowlist entry or must
  be assembled at run time. The pattern list will miss secrets of unknown shape and flag
  some harmless strings; it supports, and does not replace, provider-side scanning and
  rotation.
- The hooks are local and optional (`--no-verify` skips them); CI is the floor, and the
  repo ruleset (M0) is what makes the floor binding.
- Revisit when: a new language or runtime joins the repo, or the engine needs a module
  that is not on the allowlist (that needs a new ADR).
