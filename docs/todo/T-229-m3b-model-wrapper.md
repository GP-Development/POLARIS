---
id: T-229
title: "Build the model client wrapper: call class to model, key and data policy"
status: not_started
priority: P1
produces: [polaris/ai/client.py, tests/unit/test_ai_client.py, config.example.toml]
blocked_by: [T-189]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-229 — Build the model client wrapper: call class to model, key and data policy

## Goal

Every model call names a call class, which fixes the model, the key and the data policy.

## Who does it

**Both**

The code is repo work; the role keys are credentials the owner places on the host.

- Claude Code: writes the wrapper.
- Owner: places the role keys.

## Definition of done

- [ ] One HTTP wrapper with explicit timeouts; keys read from files.
- [ ] Fake OpenRouter in tests.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Model client wrapper — call class → model, key and data policy
