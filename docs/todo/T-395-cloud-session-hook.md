---
id: T-395
title: "Enable the pre-commit hook at cloud session start (redo PR 21)"
status: done
priority: P1
produces: [docs/adr/0030-cloud-session-hook.md, docs/security/controls.md, docs/documentation-system.md, docs/process/session-loop.md, tests/unit/test_repo_hygiene.py]
blocked_by: []
updated: 2026-12-27
roadmap: "Stage P — Prepare (no code)"
---

# T-395 — Enable the pre-commit hook at cloud session start (redo PR 21)

## Goal

A new cloud session runs the S12 identity check and docsync check on commit without anyone setting it up.

## Who does it

**Both**

- Claude Code: redoes the change from PR 21 on a fresh branch.
- Owner: reviews the ADR and merges.

## Definition of done

- [x] A `SessionStart` hook in `.claude/settings.json` sets `core.hooksPath` in cloud sessions only, and a test written first pins the command.
- [x] An ADR records the choice and a row in `docs/security/controls.md` names S12 and its test.
- [x] A new cloud session shows `core.hooksPath` set.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes
- 2026-12-27: PR 21 was merged into PR 20's branch after PR 20 had already merged, so its changes
  never reached `main`. The owner chose to redo it in its own PR. The old ADR number 0020 is
  now taken. The private denylist stays out of the cloud.
- 2026-12-27: built and tested; the tests failed first. The owner accepted ADR 0030.
  Open: a new cloud session after the merge must show `core.hooksPath` set.
- 2026-12-27: confirmed in a new cloud session (one repository, after PR 42 merged). The first
  command run, `git config --show-origin core.hooksPath`, printed (tab between the fields):
  `file:.git/config	scripts/hooks`
  `CLAUDE_CODE_REMOTE` was `true`. Nobody had set the path by hand, the environment had no
  setup script, no global or system value existed, and the older checkout the session started
  from (39ce7a4) had no `SessionStart` entry. So the hook set it.
