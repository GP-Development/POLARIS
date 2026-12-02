---
id: T-214
title: "Classify free text with the cheapest model"
status: not_started
priority: P1
produces: [polaris/telegram/freetext.py, tests/unit/test_freetext.py, docs/security/controls.md]
blocked_by: [T-195, T-229, T-019]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-214 — Classify free text with the cheapest model

## Goal

The owner can type a plain sentence instead of a command.

## Who does it

**Both**

It calls a model, which needs an OpenRouter key on the host (the owner's) and the model wrapper listed under M3b.

- Claude Code: writes the classifier.
- Owner: places the classifier key on the host.

## Definition of done

- [ ] The classifier output is treated as untrusted and pydantic-validated (fake model in tests).
- [ ] It can only pick an intent from a fixed list; anything else is refused.
- [ ] Its output never triggers an action directly: it only proposes a command for the confirm tap.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S8 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Free text — cheapest model classifies
- Security invariant(s): S8.
- Owner decision 2026-12-02: free text is P1, blocked by the M3b wrapper; it uses a dedicated classifier key capped at about $1 a month; its output is untrusted, picks only from a fixed list of intents and never triggers an action directly (Q4).
