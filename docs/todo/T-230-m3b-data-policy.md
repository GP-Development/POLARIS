---
id: T-230
title: "Send data_collection deny and zero retention where required"
status: not_started
priority: P1
produces: [polaris/ai/client.py, tests/unit/test_ai_client.py, docs/security/controls.md]
blocked_by: [T-229]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-230 — Send data_collection deny and zero retention where required

## Goal

No prompt is kept by a provider where the policy forbids it.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Each call class's request carries the policy fields (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S12 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: (`data_collection: deny`, zero retention where required)
- Security invariant(s): S12.
