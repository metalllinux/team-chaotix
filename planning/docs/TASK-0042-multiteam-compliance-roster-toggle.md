# TASK-0042 — Multi-team coordination, Omochao compliance agent, per-agent enable/disable

> **Section order below is fixed.** Each agent writes to its own section and no other. `Robotnik`
> reads only `## Status` and `## Next Actions`. Do not reorder, rename, or remove sections.

- **Created:** 2026-12-08

---

## Status

*Owner: `Robotnik`. Keep this SHORT and CURRENT — it is one of only two sections the PM reads, so a
stale entry means the whole loop runs on bad information.*

**Now:** Operator-commissioned (direct brief, 2026-12-08, no GitHub issue). Three features:
(1) multiple deployed Team Chaotix instances interoperate on shared projects with PM-to-PM
awareness so teams do not step on each other's work; (2) a compliance agent `omochao` (PCI DSS,
HIPAA, etc) that all team work passes through; (3) any individual agent can be disabled and
re-enabled by the operator (e.g. disable compliance when not wanted). Branch
`feature/TASK-0042-multiteam-compliance-roster-toggle` cut from `origin/main` (29e7dba); the
stranded #cve-automation edits from a prior session landed first as 3746a68. Operator instruction:
push all commits and merge the PR.

**Environment / scope:**
- Files in scope: `.opencode/agents/` (new `omochao.md`, `robotnik.md`), `AGENTS.md`,
  `planning/templates/planning-doc.md`, `team/a2a/` (coordination), `team/graph/` (chain),
  `team/roster/` or equivalent (enable/disable), `scripts/` (new CLIs), `tests/` (config gate +
  new tests), `README.md`
- Touches the DB schema: no
- Graphical UI: no
- Rocky Linux target: yes (host scripts; pure python/bash, no OS-specific behaviour)

**Unknowns:** anything load-bearing that is not yet established. State it as a gap; never fill it in
with a guess.

- How instances discover each other (peer list source) is for `Amy` to settle in `## Plan`.
- Where disable state lives (committed vs machine-local) is for `Amy` to settle; the config gate,
  the cycle graph, the A2A card, and the planning template must all agree with the choice.

---

## Definition of Done

*Owner: `Robotnik`, and nobody else. Written **before** any work starts. Objectively checkable —
if a box cannot be verified by looking at something, rewrite it.*

- [ ] Multiple Team Chaotix instances interoperate: one instance can work on function A of a
      shared project while another works on function B, each instance's PM can register what its
      team is working on, and query what the other instances are working on, over the existing
      A2A surface, and the intake protocol records peer activity and conflicts before planning
- [ ] `omochao` exists in the roster as the Compliance agent (PCI DSS, HIPAA, and the other
      frameworks the task names), owns `## Compliance (Omochao)` in the planning doc, and is a
      mandatory stage of the review chain: every task passes through it while it is enabled
- [ ] The operator can disable and re-enable any individual agent (including `omochao`); while
      disabled, the agent is absent from the roster, the A2A card, the review chain, and the
      delegator's task allows, its gate condition is waived, and its doc section stays template
      placeholder; re-enabling restores all of it
- [ ] `tests/selftest.sh` green locally on the full suite (all checks pass, none silently
      dropped), including the config gate with and without a disabled agent
- [ ] Code compiles / linters pass
- [ ] `Shadow`: no unresolved blockers or should-fix findings in `## Review`
- [ ] `Omega`: no unresolved findings above `low` in `## Security`
- [ ] `Big`: all harness checks PASS, with no silently dropped checks
- [ ] `Charmy`: no unresolved findings in `## License (Charmy)`, and gate outcome `PASS` or a
      `POLICY_EXCEPTION` recorded in the same section
- [ ] `Vector`: documentation updated as affected
- [ ] All commits pushed to GitHub and the PR merged into `main` (operator instruction,
      2026-12-08: "Make sure you push all of your commits and merge")

---

## Next Actions

*Owner: whoever wrote last. The future only — delete what has been done. The second of the two sections
the PM reads.*

- [ ] `task-planner`: write `## Plan` with the work breakdown for all three features

---

## Plan

*Owner: `Amy`.*

**Why this task exists** — the user request or issue it serves.
**What this unblocks / what blocks it** — including dependencies outside this repo.
**MVP** — the smallest version that delivers value, and what is deferred.
**What this makes harder later.**

**Work breakdown** — decomposed until one agent finishes one item in one turn.

| # | Item | Owner agent | Acceptance criterion | Parallel with |
|---|---|---|---|---|
| 1 | | | | |

**Critical path:**
**Validation:** which files, which checks, which pages need a human look. Name them.
**Rollback:** how we detect failure, the exact revert, and where the point of no return is.

---

## Implementation

*Owner: `Tails`.*

**Alternatives considered**

### Problem: <what needed solving>
**Option A — <approach>** · How: · Pros: · Cons:
**Option B — <approach>** · How: · Pros: · Cons:
**Chosen:** , because .
**Competing priorities:** what was traded away, explicitly.

**Changes**

| File | What changed |
|---|---|
| | |

**Checks run:** compile · linter · harness

---

## Review

*Owner: `Shadow`. Read-only — findings only, no edits. Severity order, blockers first.*

### <short claim>
**Severity:** blocker | should-fix | nit
**Where:** `path/to/file:123`
**Problem:** one sentence.
**Failure scenario:** concrete inputs or state → the wrong outcome.
**Suggested direction:** what to do instead.
**Resolution:** *(filled by `Tails`)* fixed in `<sha>` | disputed, because

---

## Security

*Owner: `Omega`. Read-only. Severity order.*

### <short claim>
**Severity:** critical | high | medium | low
**Vector:** injection | authz | secrets | input-validation | crypto | supply-chain | actions | license
**Where:** `path/to/file:123`
**Attack:** who the attacker is, what they control, the concrete steps.
**Impact:** what they get.
**Fix:** the specific change.
**Resolution:** *(filled by `Tails`)*

---

## Compliance (Omochao)

*Owner: `Omochao`. In the review chain after `Omega`, before `Big`, while enabled. Every task passes through this gate:
the change is assessed against the compliance frameworks the task names (PCI DSS, HIPAA, SOC 2,
GDPR, and whichever others apply), findings are recorded here with the control cited, and the
verdict is fail-closed like every other review stage. A disabled compliance agent (operator
disable) leaves this section as template placeholder and waives its gate condition.*

**Frameworks in scope:** PCI DSS | HIPAA | SOC 2 | GDPR | ISO 27001 | other (named by the task)

**Findings**

| Framework | Control | Where | Gap | Severity | Status |
|---|---|---|---|---|---|
| | | | | | |

**Data inventory:** what personal, regulated, or cardholder data the change touches, moves, stores,
or logs, and where it lives. "None" is a claim that gets verified, not assumed.

**Verdict:** pass | findings *(fail-closed: a review that cannot be read is FAIL; Tails fixes, and
the chain re-runs until clean)*

---

## License (Charmy)

*Owner: `Charmy`. Fourth in the review chain (last). Every licence is verified at the upstream
source repository and the ref used, never from a copy in this repo. Runs the machine gate; the
gate is evidence, and this section records it. Never grants or refuses an exception.*

**Project license:** <license> — appropriate | finding

**Imported code**

| Component | Source (repo @ ref) | License (verified at) | Obligations met | Status |
|---|---|---|---|---|
| | | | yes/no + what | pass/finding |

**Machine gate:** `scripts/licence-check <project-root>` (exit 0 `PASS` · 6 `POLICY_EXCEPTION` ·
7 `BLOCK` · 8 `HARD_STOP`)

**Outcome:** PASS | POLICY_EXCEPTION | BLOCK | HARD_STOP *(state the exit code that produced it)*

**Declarations**

| File / component | Declared | Verified at (upstream @ ref) |
|---|---|---|
| | | |

**Exceptions recorded:** *(each POLICY_EXCEPTION with the clause quoted and why it is lawful,
or "none")*

**Verdict:** pass | findings *(fail-closed: a gate run that cannot be read is FAIL; Tails fixes,
and the chain re-runs until clean)*

---

## Test Results

*Owner: `Big`. Verdicts, never raw log dumps.*

**Workflow run:**

| Check | What it exercises | Result | Notes |
|---|---|---|---|
| compile | changed files | PASS/FAIL | |
| linter | style and correctness | PASS/FAIL | |
| unit tests | individual functions | PASS/FAIL | |
| integration tests | end-to-end flows | PASS/FAIL | |
| Sparky tests | Rocky Linux UI (if applicable) | PASS/FAIL | |

**Checks requested vs run:** N requested, N executed. *If any were dropped or skipped, say so here
explicitly — a truncated run reporting green reads as full coverage.*

**Verdict:** prose. For each FAIL: the failing check, the evidence, and whether it is a code bug (goes
to `Tails`) or a harness bug (stays with `Big`).

---

## Docs

*Owner: `Vector`.*

| File | Sections touched | What changed |
|---|---|---|
| `README.md` | | |
| `CHANGELOG.md` | | |

**Checked and needed no change:** listing these saves the next person re-checking.
**Could not verify:** what, and what would settle it.

---

## Release

*Owner: `Knuckles`.*

**DONE checklist verified:** yes / no — if no, what is missing and this stops here.

- **Branch:**
- **Commits:** GPG-signed
- **PR:** opened ✅ | human reviewed ✅ (if external)
- **Deploy:** dispatched workflow run <id>, result

---

## Archive

*Owner: `Espio`, the only agent that deletes. Superseded detail lands here rather than being
lost. Decisions, verified facts, rejected options with their reasons, known traps, and anything the
user said are never deleted.*

**Pruning log**

| Date | What was pruned or compressed | Rough size |
|---|---|---|
| | | |
