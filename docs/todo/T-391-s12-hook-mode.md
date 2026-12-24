---
id: T-391
title: "Track the pre-commit hook as executable (S12)"
status: done
priority: P1
produces: []
blocked_by: []
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-391 — Track the pre-commit hook as executable (S12)

## Goal

A new clone on Linux or macOS runs the S12 and docsync hook once `core.hooksPath` is set.
Before, the hook was tracked as 100644, so git skipped it with only a hint.

## Who does it

**AI only**

## Definition of done

- [x] `git ls-files -s scripts/hooks/pre-commit` shows 100755, and a unit test fails if it does not.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Security invariant(s): S12.
- Older clones with a hand-run `chmod +x`: see the pull note in `docs/process/session-loop.md`.
