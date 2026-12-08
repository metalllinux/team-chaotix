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

**Attribution (operator, 2026-12-08, second brief).** All three improvements are to be credited
to the Open Source Summit Japan audience, with thanks for their feedback. This binds the release
notes: the PR body (this repo's release notes, WI-11) and the README's description of the three
features (WI-10) credit the Open Source Summit Japan audience and thank them for the feedback
that shaped these improvements. The wording is Vector's to draft and the operator's direction is
recorded here verbatim: "For all of the improvements listed, credit those to the Open Source
Summit Japan audience and thank them very much for their feedback! Put that in the release
notes!"

**Dispatch units (recorded before the first dispatch; each unit gets exactly one pass).** The
work breakdown's WI numbering is for the single-slot Team Chaotix host; this change is executed
by the operator's standing-team agents, so the dispatch units are: D1 = WI-1..WI-5 (the atomic
roster/toggle/omochao slice, selftest green at the end), D2 = WI-6..WI-8 (coordination), D3 =
WI-9 (review chain, one pass per reviewer), D4 = WI-10 (docs), D5 = WI-11 (push, PR, merge),
D6 = WI-12 (prune).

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
- [ ] The release notes (PR body) and the README credit the Open Source Summit Japan audience
      for the three improvements and thank them for their feedback (operator instruction,
      2026-12-08, recorded verbatim in `## Status`)

---

## Next Actions

*Owner: whoever wrote last. The future only — delete what has been done. The second of the two sections
the PM reads.*

- [x] `task-planner`: write `## Plan` with the work breakdown for all three features (done
      2026-12-08: 12 work items WI-1..WI-12, the two `## Status` unknowns closed, committed
      disable state and machine-local peers file, validation and rollback named)
- [ ] `Robotnik`: dispatch `Tails` on WI-1, then down the critical path one item per dispatch
      (see `## Plan`)

---

## Plan

*Owner: `Amy`.*

**Why this task exists.** Operator brief, 2026-12-08, three features. First, multiple deployed Team
Chaotix instances work different functions of one shared project, and the PMs must register and
see each other's claims so the teams do not collide. A2A (AGENTS.md section 15) is already the
protocol between team instances, so the coordination mechanism rides that surface; no second
service is added. Second, a compliance agent `omochao` (PCI DSS, HIPAA, SOC 2, GDPR, ISO 27001,
whichever others a task names) becomes a mandatory review stage, third in the chain
(Shadow → Omega → Omochao → Big → Charmy), owning `## Compliance (Omochao)` in the planning doc,
fail-closed like every review stage. Third, the operator can disable and re-enable any individual
agent; while disabled the agent is absent from the roster, the A2A card, the review chain, the
cycle graph, and the delegator's task allows, its gate condition is waived, and its doc section
stays template placeholder.

**What it unblocks / what blocks it.** Unblocks running several instances against one project
(the section-12 VM model without silent collisions), compliance review as a first-class chain
stage, and dropping unwanted stages per deployment without hand-editing four files. Blocked by
nothing inside this repo. Peer instances for live multi-team verification do not exist on this
host yet; the coordination layer is testable with the in-process fake A2A server (the
`tests/test_a2a.py` live_server pattern), and live verification is the operator's later
deployment, recorded when it happens.

**Two design decisions, closing the `## Status` unknowns.**

**Peer discovery:** a machine-local peers file rendered from an in-repo template
(`team/coord/peers.yaml.template`, rendered to `~/.config/team-chaotix/coordination/peers.yaml`,
the same convention as the agentgateway template in `team/gateway/`). Each entry names a peer
instance and its A2A base URL; the operator or the PM adds an entry when an instance is stood up.
Rejected: automatic discovery (broadcast, mDNS, a registry service). It adds a protocol surface
and a trust question the MVP does not need, the operator knows which instances exist, and a
static list fails visibly when stale. The registry (this instance's claims plus observed peer
activity) is live state under `.runs/coordination/` (already inside the existing `.runs/`
gitignore line). Both paths are env-overridable (`TEAM_COORD_DIR`, `TEAM_COORD_PEERS`) so tests
use tmp dirs, the same pattern `TEAM_RUNS_DIR` already follows.

**Disable state:** committed. `scripts/agent-toggle <enable|disable> <name>` performs the whole
change and commits it: `git mv` of `.opencode/agents/<name>.md` into a tracked
`.opencode/agents.disabled/<name>.md`, removal of the `"name": allow` line from robotnik's task
block, rewrite of the AGENTS.md section-3 chain line and the section-18 cycle parenthetical to
the enabled chain, then the config gate runs before the commit is allowed (fail-closed). The
script refuses robotnik (the delegator), amy and tails (the cycle's spine), and any disable that
empties the review chain; everything else is the operator's call. Rejected: a machine-local
move. The roster is tracked, in-repo configuration that every consumer reads from the committed
tree (opencode's loader, the A2A card generated from `.opencode/agents/` at
`team/a2a/server.py:85-93`, CI's selftest on a fresh checkout, peer instances cloning this
repo). A machine-local disable leaves the public repo saying one thing while the running team
does another, makes CI test a state the operator is not running, and leaves the working tree
dirty. The committed move makes "absent from the roster, the card, the chain, and the allows"
true everywhere at once, and the disable is auditable as a signed commit. The planning template
keeps the section regardless of state (a disabled agent's doc section stays placeholder because
nobody fills it), so the toggle never touches the template.

The config gate becomes derived instead of static. Enabled agents are read from
`.opencode/agents/`, disabled from `.opencode/agents.disabled/`, and the union must equal the
KNOWN roster constant exactly (11 agents today, 12 once omochao lands). Robotnik's task allows
must equal the enabled worker set exactly, and the AGENTS.md section-3 chain (the line carrying
"fixed sequence", `AGENTS.md:117`) must equal the enabled review chain in the fixed order
shadow → omega → omochao → big → charmy. The gate therefore passes with zero disabled agents and
with any simulated disable, and fails on drift in either direction. The worker-shape checks
(`#low` model, `temperature: 0`, task deny, question deny) apply to files in both directories.
The cycle graph filters out every stage whose agent is disabled at build time, so
`team/graph/state.py` keeps the full stage constants and no per-disable hand edit of state.py
happens. The roster resolution follows the existing `TEAM_DIR` convention
(`team/a2a/server.py:42-48`, `OpencodeRunner` in `team/graph/cycle.py:68`).

**MVP.** Feature 1 is awareness only: a machine-local coordination registry, a claim/query CLI,
and an intake protocol in robotnik's task setup (claim in the registry, announce to peers, query
peers, record peer activity and conflicts into the planning doc's `## Status` before Amy is
dispatched). Exchanges are ordinary A2A tasks addressed to the peer's `@robotnik` over the
existing JSON-RPC surface; the agent card stays exactly the roster and the A2A server is not
modified. The local side of every exchange is a plain script with no model call; the peer side
runs one robotnik session per exchange (the single inference slot queues it). An unreachable or
unconfigured peer is recorded as such in the registry and never blocks a task; zero peers
configured must behave exactly like today's single-team operation. A conflict (same project plus
overlapping function paths) is recorded and the PM narrows the claim to the non-overlapping
remainder, or halts that intake and records it for the operator; the operator is never asked a
question. Feature 2 is the full omochao agent. Feature 3 is the toggle as above. Deferred, named
not planned: a model-free registry read over A2A (a server fast path or a dedicated skill, for
when exchange volume justifies it), automatic peer discovery, arbitration beyond recording, any
shared-checkout or file-locking mechanism (the section-12 VM isolation model owns that), metrics
or dashboards for multi-team state, and stale-claim reaping (entries carry a state field the PM
sets at task close).

**What this makes harder later.** The gate's roster and chain checks become derived, so every
future roster change must land the agent files, the `tests/config_gate.py` KNOWN constants, and
`team/graph/state.py` in one change (three places in lockstep, the same atomicity TASK-0041
recorded for the static gate). The cycle graph gains a build-time roster dependency; a toggle
during a live checkpointed run reshapes the graph on resume, so a resumed thread could skip a
reviewer that was enabled when the run started. Toggles are operator actions taken between
tasks, so this is a recorded limitation, not an engineered one. Every task's chain gains one
model turn while omochao is enabled. The section-3 anchor semantics stay fail-closed as recorded
in TASK-0041 `## Security`: a rewording that drops the "fixed sequence" phrase or the chain shape
turns the gate red until it is updated, maintenance friction by design.

**Work breakdown.** One agent finishes one item in one turn. Every item lands as its own
conventional, GPG-signed commit on the existing branch
(`feature/TASK-0042-multiteam-compliance-roster-toggle`); the single inference slot makes all
dispatch sequential regardless of content independence.

| # | Item | Owner agent | Acceptance criterion | Parallel with |
|---|---|---|---|---|
| WI-1 | `team/roster/` status module (enabled/disabled/known sets, `TEAM_DIR`-aware) + rework `tests/config_gate.py` to the derived checks + new `tests/test_toggle.py` gate simulations in tmp case trees | Tails | `python3 tests/config_gate.py` exits 0 on the unchanged 11-agent tree; a tmp tree with one worker moved to `.opencode/agents.disabled/` (TASK-0041 case-tree method, minimal input set copied out) passes the gate with the derived roster; unknown agent, missing-from-both-dirs agent, chain drift, and dead allow each exit 1; `bash tests/selftest.sh` green | none |
| WI-2 | `scripts/agent-toggle` (enable/disable, dry-run mode, gate-before-commit, refusals for robotnik/amy/tails/empty chain) + cycle-graph build-time filtering in `team/graph/cycle.py` + disabled-stage test + AGENTS.md section-18 toggle documentation | Tails | `--dry-run` on the real tree prints the plan and changes nothing; a full disable/enable round trip in a tmp clone leaves the gate green at both ends; `run_cycle` with a fake runner and a tmp `TEAM_DIR` tree missing one reviewer omits its stage from `stage_history`; verify opencode does not load `.opencode/agents.disabled/` (loader docs or source; if it globs wider, relocate the dir and record it); selftest green | none |
| WI-3 | `.opencode/agents/omochao.md` (exact worker shape per `charmy.md`: `#low` model, `temperature: 0`, `task: deny`, `question: deny`, compliance role, VERDICT contract) + robotnik allow line + `review_omochao` in `team/graph/state.py` STAGES/REVIEW_STAGES/STAGE_AGENT + KNOWN/chain constants in the gate | Tails | Gate constants name omochao; `state.py` carries the five-stage chain between omega and big. Known red window until WI-5: the gate's AGENTS.md chain check fails against the unchanged 4-chain, recorded, not debugged (pre-push hook fires at push time; push is Release) | none |
| WI-4 | Test updates for the 12-roster, 5-chain: `tests/test_cycle.py` (stage histories, FakeRunner gains omochao), `tests/test_a2a.py` (card count 12, omochao spot-check), `tests/test_toggle.py` (simulated omochao disable passes gate and cycle) | Tails | All three suites green against the WI-3 tree (pytest green; only the gate's AGENTS.md check stays red until WI-5) | none |
| WI-5 | AGENTS.md full contract (roster counts at `:4`/`:111`, section-2 doc-contract block gains `## Compliance (Omochao)`, section-3 chain gains Omochao at `:117`, section-18 parenthetical, compliance ownership paragraph) + `planning/templates/planning-doc.md` Compliance section and DoD item + gate's template assertion | Tails | `bash tests/selftest.sh` fully green; the gate prints the derived-roster OK line; template carries the section after `## Security` in the fixed order | none |
| WI-6 | `team/coord/` package: registry (claims, releases, peer activity, conflict detection, atomic writes), peers loader, announce/query helpers over the existing `A2AClient` + `tests/test_coord.py` (tmp dirs, in-process fake A2A server) | Tails | Claim/release/query/record-peer tested with no model; conflict rule (same project plus overlapping function paths) tested; unreachable peer recorded, never raised; stdlib plus PyYAML only, `team/requirements.txt` untouched; registry and peers paths under `TEAM_COORD_DIR`/`TEAM_COORD_PEERS` only | none (content-independent of WI-1..5) |
| WI-7 | `scripts/coord` CLI (claim, release, announce, query, record-peer, peers) + `team/coord/peers.yaml.template` | Tails | Every subcommand exercises only `team/coord/`; selftest's shebang syntax gate covers the script; no registry or rendered peers file appears in `git status` | none |
| WI-8 | `.opencode/agents/robotnik.md` intake protocol (claim, announce, query, record peer activity and conflicts in `## Status` before dispatching Amy; incoming peer claims recorded via `record-peer`) + AGENTS.md section-15 coordination subsection | Tails | The protocol steps live in "Setting up a task"; zero configured peers leaves the flow identical to today; the section names the machine-local peers path and the deferred items | none |
| WI-9 | Review chain on the full change, then Tails fix rounds until clean | Shadow, then Omega, then Omochao, then Big, then Charmy (Robotnik dispatches five sequential task calls) | Each verdict in its own section, fail-closed; no unresolved blocker or should-fix (Shadow), nothing above low (Omega), all checks PASS with none dropped (Big), gate outcome PASS or recorded POLICY_EXCEPTION (Charmy); Omochao's verdict lands in `## Compliance (Omochao)`, its own introduction being its first case | none |
| WI-10 | `README.md`: 12-agent counts and diagram, omochao catalogue row, chain prose, `team/roster/` and `team/coord/` platform-table rows, `scripts/` entries, multi-team coordination and toggle sections | Vector | No stale eleven/twelve counts anywhere (the TASK-0041 stale-count sweep rerun); house style clean | none |
| WI-11 | Push the branch, open the PR, merge into `main` (operator instruction, 2026-12-08) | Knuckles | DONE checklist verified first; commits GPG-signed; pre-push selftest green; PR merged | none |
| WI-12 | Prune this doc (superseded plan detail to `## Archive`) | Espio | Section order intact; decisions, verified facts, and the two recorded design choices survive | none |

**Critical path.** WI-1 → WI-2 → WI-3 → WI-4 → WI-5 (the roster slice goes green at WI-5, the
gate stays atomic with the roster per the TASK-0041 precedent) → WI-6 → WI-7 → WI-8 → WI-9
(fix rounds as needed) → WI-10 → WI-11 → WI-12. The only true ordering constraints are the
gate's atomicity inside the roster slice and the doc's one-writer-per-section rule; the single
inference slot serializes everything else by itself.

**Validation.** Baseline before any change, on this Mac
(`PATH=/var/folders/wy/sq1d76dx3zn4lmx3vkxt8hym0000gn/T/opencode/team-chaotix-venv/bin:$PATH bash tests/selftest.sh`):
55 checks, 28 tests, green. After each WI, the same command green, with the check count only
growing (the CI min-count assertion is 40 and stays satisfied). Files checked by name:
`tests/config_gate.py` (derived roster, allows, chain, template assertions, direct
`python3 tests/config_gate.py` run), `tests/test_toggle.py` and `tests/test_coord.py` (new),
`tests/test_cycle.py`, `tests/test_a2a.py` (updated counts), `scripts/agent-toggle --dry-run`
on the real tree, a disable/enable round trip in a tmp clone, `scripts/coord` subcommands
against tmp state, `scripts/licence-check` on this repo (selftest runs it; no new imports, no
new dependencies, `team/requirements.txt` untouched). Grep sweeps: no stale eleven/ten counts
after omochao (AGENTS.md, README, `.opencode/opencode.json` comment), no machine-local
coordination state in `git status`. Human look: the operator reads the README coordination and
toggle sections (WI-10) and the two design decisions above; live multi-instance behaviour is
verified when he deploys a second instance, and the record of it lands in this doc's `## Status`.
Note for Robotnik at dispatch time: the DoD lists four review boxes as written at intake; once
WI-5 lands, the operative chain is five and omochao's verdict is the fifth, recorded in this
doc's own `## Compliance (Omochao)` section, per DoD box 2 (every task passes through omochao
while enabled).

**Rollback.** Failure is detected by the fail-closed gates themselves: the config gate at any WI
boundary (a derived check that cannot read its inputs exits 1), selftest red, the pre-push hook
blocking a red push (verify `core.hooksPath` is set on this checkout; if it is not, the local
gate is the explicit selftest run before WI-11), and the review chain's fail-closed verdicts.
The branch is unmerged until WI-11, so the exact revert is dropping the branch
(`git branch -D feature/TASK-0042-multiteam-compliance-roster-toggle`, plus deleting the remote
branch if pushed); `main` is untouched throughout, and machine-local coordination state
(`.runs/coordination/`, the rendered peers file under `~/.config/`) is outside git entirely.
Point of no return is the merge at WI-11; after that, the revert is reverting the merge commit
(the TASK-0037 rollback shape) plus re-running `scripts/agent-toggle enable` for any agent
disabled on the branch, and no coordination state survives a dropped branch because none of it
was ever committed.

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
