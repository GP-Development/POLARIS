---
id: T-352
title: "Look up security advisories for dependency changes"
status: not_started
priority: P2
produces: [polaris/ai/advisory.py, tests/unit/test_advisory.py]
blocked_by: [T-351]
updated: 2026-12-02
roadmap: "M7 — Planning, feedback and second project"
---

# T-352 — Look up security advisories for dependency changes

## Goal

Dependency changes are checked against known advisories.

## Who does it

**Both**

The advisory source is a new outbound host, which changes the egress allowlist the owner applies.

- Claude Code: writes the lookup.
- Owner: approves the source and its host.

## Definition of done

- [ ] One HTTP wrapper with timeouts; fake source in tests.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: advisory lookup
