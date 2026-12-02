---
doc_id: session-loop
title: "Working with Claude Code"
status: authoritative
owns: How each build step goes from roadmap checkbox to merged PR
update_when: The review, hook or pull request process changes
depends_on: []
governs: [scripts/hooks/**]
---

# Working with Claude Code on POLARIS

How each build step goes from roadmap checkbox to merged PR. The aim is a system the
owner understands completely, so the owner reviews every plan and merges every PR.

## Where Claude Code runs

On the owner's own machine, against a clone of this repo. **Never on the POLARIS host as
the admin user.** Privileged files are written into `deploy/system/` in a PR and applied
by the owner over SSH. An agent with a sudo shell on the host could undo the controls it
is building.

## One-time setup per clone

```bash
git config core.hooksPath scripts/hooks          # S12 identity check
chmod +x scripts/hooks/pre-commit                 # needed on Linux/macOS
mkdir -p ~/.config/polaris
$EDITOR ~/.config/polaris/denylist.txt            # real names, hosts, IDs; one per line
```

The denylist lives outside the repo on purpose: it is a list of exactly the things that
must never be committed.

## The loop, per build step

1. **Plan** — start Claude Code in plan mode with the prompt below. Read its plan. Push
   back on anything you cannot explain.
2. **Test first** — it writes the exit or invariant test for the step, then the code.
3. **PR** — branch `mN/NN-short-name`, PR template filled in, docs updated.
4. **Review and merge** — you read the diff and the security section, run the "How to
   verify" commands, and merge. Claude Code never merges.
5. **Privileged files** — if the PR touched `deploy/system/`, apply it by hand as admin.

Every commit also runs the documentation check (`scripts/docsync.py check --staged`,
from the same hook). If it says a doc is STALE, re-read the doc and review it with a note;
the rules are in `docs/documentation-system.md` and `CLAUDE.md` section 6.

At the end of a milestone: run its exit test, then `polaris trace` one real task and
explain every handoff without notes. Anything you cannot explain is a defect; fix it
before moving on.

## Prompt templates

**Start a step**

```text
Read CLAUDE.md, then docs/plan/roadmap.md section "<M1>" and the docs it points to.
We are doing <M1 step 3: mirror manager> only.
Plan mode: propose the files, the tests you will write first, the security controls
involved (with invariant numbers), and any choice the roadmap does not make.
Do not write code until I approve.
```

**After approval**

```text
Approved. Write the tests first, then the implementation. Update the docs listed in
CLAUDE.md section 4. Run ruff, mypy and pytest. Open a PR with the template filled in.
```

**Understanding check**

```text
Explain how <a task> moves through what we built so far: each file and record, who
writes it, who reads it, and what happens if the process dies at each point.
Use only what is in the code, and point to the file and line for each claim.
```

Compare its answer with your own; differences are either your gap or a bug.

## Keeping the plan in sync

The private plan (with real instance details) is the source for decisions. This repo's
`docs/plan/roadmap.md` is the generic working copy. When a decision changes, update the
private plan first, then the roadmap in a PR, with an ADR if it is a design choice.

**Staleness date.** The roadmap's first lines hold `Last reconciled with private plan:
YYYY-MM-DD`. You (not Claude Code) set it to today whenever you compare the two and
they agree. `scripts/check_roadmap.py` warns after 30 days and fails if the line is
missing or in the future.

**Ticking a box.** A ticked box needs `(test: tests/...::name)` or, for things only you
can verify, `(human: ...)`; see the roadmap's "Checkbox rule" and ADR 0001. The same
script runs in the pre-commit hook and in CI. Never tick a box with a `human:` marker
on the owner's behalf.
