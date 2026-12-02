# 0011 — Host setup script, kept identical to the runbook

- Status: proposed
- Date: 2026-12-02
- Roadmap step: M0, "Host and users" and the runbook "Host hardening (M0)"; TODO T-382

## Context

The runbook (`docs/runbook.md`) is written for a person who types each command. The owner
wants to run the same steps with less retyping, and wants the runbook and any script to
stay in step. The roadmap does not say whether a script may exist, where it lives, or how
it relates to the runbook. Constraints that still hold: an agent never holds a sudo shell on
the host (`docs/process/session-loop.md`); the owner applies `deploy/system/` files by
hand, as admin; SELinux stays Enforcing; the owner must understand every step.

`docsync` can say that a file changed (the runbook `governs` `deploy/system/**`), but not
that two texts agree (`docs/documentation-system.md`, section 15). Agreement needs a test.

## Decision

1. **Location.** `deploy/system/bootstrap/setup-host.sh`. It sits under `deploy/system/`, so
   the runbook's existing `governs` edge flags the runbook STALE when the script changes,
   the runbook's existing `scp -r deploy/system` and checksum list already carry it to the
   host, and a PR touching it is `[privileged]`.
2. **The runbook stays the authority.** The script never explains a step and never restates
   a fact. It prints each block, asks, runs it, and sends the owner to the runbook's
   "Expected output" to compare.
3. **Identical text, enforced.** Every command block and every Verify block of every runbook
   step appears in the script **byte for byte**, as a quoted here-document, and the script
   has no block the runbook lacks. `tests/unit/test_setup_script_sync.py` fails on any
   difference, in either direction. This is the sync guarantee; `docsync` staleness is the
   reminder to re-read.
4. **Owner-run, one block at a time.** There is no fully automatic mode. Default mode shows
   a block and asks (run, skip, quit) before it runs. `--dry-run` prints everything and runs
   nothing. `--verify` runs only the Verify blocks (the runbook's "Final check").
   `--only N` works on one step.
5. **Refusals before anything runs.** Not as root; needs a terminal; RHEL-compatible 9 only;
   SELinux must read `Enforcing` (the script never changes it); it must be the copy under
   `$D/bootstrap/` and the files must match `polaris-system.sha256`.
6. **Blocks that are not for this host are never executed.** A block that makes keys on the
   owner's computer, or needs a key line only the owner holds, is printed (`show_manual`) and
   the owner presses Enter when done. The test requires every block containing `ssh-keygen`,
   `scp`, a `<...-public-key>` placeholder or an owner key file name to be print-only.
7. **STOP AND CHECK is kept.** Every step the runbook marks STOP AND CHECK makes the owner
   type `second-session-ok` immediately before each command block. Step 1 needs
   `snapshot-ready`. The phrases send the owner to the runbook; they do not copy its text.
8. **No new surface.** The script fetches nothing, reads no secret, writes no secret and
   adds no dependency. Instance values are not in it: it uses the runbook's fictional
   values, and the owner substitutes the real ones, as the runbook says today.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Script generated from the runbook | A generated file the owner cannot read as written is harder to review, and a generator is more code to trust. A test that compares the two says the same thing with less. |
| Fully automatic run | Removes the per-block review that the owner relies on to understand each step, and a mistake in a lockout step (firewall, nftables, sshd) would run unattended. |
| Step markers checked by a new `docsync` check | Changes `scripts/docsync.py` and its spec for something one unit test covers. The runbook's shape is already tested in `tests/unit/test_runbook_structure.py`. |
| Script outside `deploy/system/` plus a new `governs` glob | Needs a second copy step to reach the host, and the file would miss the checksum list. |
| `shellcheck` in CI | A new dependency, which is the owner's call (`CLAUDE.md` section 2). `bash -n` and static tests are used now. |

## Security impact

Touches the controls the runbook steps build: S1 (users and folders), S2 (proxy and nftables),
S9 (firewall, sshd), S11 (ops-agent account). The script must not weaken any of them, because
it runs the runbook's own commands unchanged. New risk: a root-capable script that the owner
runs. Mitigations are the refusals and prompts above, the exact-text test, and that Claude
Code never runs it. Not proven by CI: a real run on a RHEL-compatible 9 host, because CI
cannot run privileged steps. Only the owner proves that, on a snapshot (runbook step 1).
Residual: a tampered script could skip its own checksum check, so the runbook tells the owner
to run the checksum command by hand first; the checksum list itself comes from the owner's
own checkout.

## Consequences

- Easier: fewer typing mistakes, the same reviewed text is run, and drift fails a test.
- Harder: every runbook edit to a command or Verify block also needs the same edit in the
  script, in the same PR. That is the price of "identical", and the test makes it visible.
- A block that partly fails in the middle can leave a step half done. The script stops at the
  first failing command in a block and asks; it does not roll back (the runbook's Undo does).
- Revisit if the runbook changes to steps that need values typed in (the script would need a
  validated input step), or if the owner wants shell checking in CI.
