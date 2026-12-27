# 0031 — Shape of the per-repo merge_mode setting

- Status: accepted
- Date: 2026-12-27
- Roadmap step: M0, "GitHub and repo controls" (T-069)

## Context

The roadmap wants a `merge_mode` recorded for each managed repo in the instance config, but
does not say how the file is laid out. The owner writes the real values on the host (T-070)
before the loader exists (M1 step 2), so the layout has to be settled first.

The roadmap also names a third value, `human`, for the POLARIS repo in M7.

## Decision

The owner approved this on 2026-12-27.

- **One table per repo, named by its full GitHub name:** `[repos."owner/repo"]`, with
  `merge_mode` inside it.
- **Two values for now:** `api` and `github-auto-merge`. `human` is reserved for M7 (T-358).
- **No default.** A repo without a valid `merge_mode` must be an error when the loader exists.

## Alternatives considered

| Option | Why not |
| --- | --- |
| A list, `[[repos]]` with a `name` key | The same repo can be listed twice with two modes, and TOML accepts it |
| A flat map, `"owner/repo" = "api"` | No room for later per-repo settings such as `merge_enabled` |
| Add `human` now | Goes beyond T-069; its rules belong with the M7 work |
| Default to `api` when missing | Hides a forgotten or misspelled setting |

## Security impact

Supports S5 and S6 later, but **enforces nothing today**: no code reads the key, so no row is
added to the controls register. The key does not enable merging; `merge_enabled` (M5) does.
The POLARIS repo is refused in code whatever the config says (M6, T-336).

S12: the example holds fictional names only, and a test checks their pattern.

With `github-auto-merge`, GitHub waits only for checks the repo's rules require. Without
such rules, a failing check would not stop a merge. The comment beside the key says so.

## Consequences

- TOML itself refuses a file that has the same table twice.
- That check is exact, but GitHub names ignore case. The loader (T-092) must also refuse two
  names that differ only in case.
- The roadmap pairs `api` with GitHub Free and `github-auto-merge` with Pro. GitHub also
  offers auto-merge on public repos on Free, so the example's comment gives the fuller rule.
- Revisit when `human` is added, or if a repo ever needs settings that do not fit one table.
