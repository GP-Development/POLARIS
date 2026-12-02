---
id: T-346
title: "Draft proposals with tool-less triage"
status: not_started
priority: P2
produces: [polaris/ai/triage.py, tests/unit/test_triage.py]
blocked_by: [T-345, T-229]
updated: 2026-12-02
roadmap: "M7 — Planning, feedback and second project"
---

# T-346 — Draft proposals with tool-less triage

## Goal

Findings become proposals without the model having any tools.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Triage has no tools; output validated.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: tool-less triage drafts proposals.
