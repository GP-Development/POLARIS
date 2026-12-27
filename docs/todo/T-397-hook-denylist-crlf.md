---
id: T-397
title: "Make the pre-commit hook read a denylist with Windows line endings"
status: not_started
priority: P1
produces: [scripts/hooks/pre-commit, tests/unit/test_repo_hygiene.py, docs/security/controls.md]
blocked_by: []
updated: 2026-12-27
roadmap: none
---

# T-397 — Make the pre-commit hook read a denylist with Windows line endings

## Goal

A denylist saved by a Windows editor blocks a commit, as one with Unix line endings does.

## Who does it

**AI only**

A change to the hook and its test in a PR.

## Definition of done

- [ ] A test written first shows that a denylist with CRLF endings, or a UTF-8 byte order mark, lets a listed word through; then the hook blocks it.
- [ ] The hook warns when a denylist exists but holds no words.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Found 2026-12-27 while building T-360. The hook passes the file to `grep -iFf`. With GNU
  grep on Linux, a line ending in CR never matches normal text, so the check passes without a
  word. Not tested in Git for Windows, whose grep may differ.
- Security invariant(s): S12. Until this is done, save the denylist with Unix (LF) endings.
  `scripts/scan_history.py` reads both kinds.
