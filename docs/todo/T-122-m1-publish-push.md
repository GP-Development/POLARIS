---
id: T-122
title: "Push polaris/TASK from the mirror"
status: not_started
priority: P0
produces: [polaris/github/publish.py, tests/integration/test_publish.py]
blocked_by: [T-121, T-098]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-122 — Push polaris/TASK from the mirror

## Goal

The verified commits reach GitHub on a predictable branch.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The push comes from the mirror with an in-memory token (fake GitHub).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: pushes `polaris/TASK`
