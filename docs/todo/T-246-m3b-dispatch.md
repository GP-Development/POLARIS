---
id: T-246
title: "Run Dispatch as a short read-only Claude Code session"
status: not_started
priority: P1
produces: [polaris/ai/dispatch.py, tests/unit/test_dispatch.py]
blocked_by: [T-229, T-105]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-246 — Run Dispatch as a short read-only Claude Code session

## Goal

An approved task becomes a repo-aware job spec.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Sonnet with `--max-turns` capped; output validated.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Dispatch session — short, read-only Claude Code run (Sonnet, `--max-turns` capped)
