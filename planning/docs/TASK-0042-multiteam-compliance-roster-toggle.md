# TASK-0042 — Multi-team coordination, Omochao compliance agent, per-agent enable/disable

> **Section order below is fixed.** Each agent writes to its own section and no other. `Robotnik`
> reads only `## Status` and `## Next Actions`. Do not reorder, rename, or remove sections.

- **Created:** 2026-12-08

---

## Status

*Owner: `Robotnik`. Keep this SHORT and CURRENT — it is one of only two sections the PM reads, so a
stale entry means the whole loop runs on bad information.*

**Now:** Complete. Merged to `main` as `fdb73f0` via PR #5 on 2026-12-08, all 32 branch commits
pushed. Selftest 103 checks / 73 tests green; the review chain re-ran clean (Shadow, Omega,
Omochao, Big, Charmy all PASS). The three improvements (multi-team coordination, the Omochao
compliance agent, per-agent enable/disable) are credited to the Open Source Summit Japan audience
in the README and the PR #5 release notes, per the operator's direction. Follow-ups recorded
elsewhere in this doc: live multi-instance verification (the operator's later deployment), the
pre-existing gateway template drift, and full A2A authentication (an operator protocol change).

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

- [x] Multiple Team Chaotix instances interoperate: one instance can work on function A of a
      shared project while another works on function B, each instance's PM can register what its
      team is working on, and query what the other instances are working on, over the existing
      A2A surface, and the intake protocol records peer activity and conflicts before planning
      (team/coord/, scripts/coord, the robotnik intake step; live second-instance verification is
      the operator's later deployment, per ## Plan)
- [x] `omochao` exists in the roster as the Compliance agent (PCI DSS, HIPAA, and the other
      frameworks the task names), owns `## Compliance (Omochao)` in the planning doc, and is a
      mandatory stage of the review chain: every task passes through it while it is enabled
- [x] The operator can disable and re-enable any individual agent (including `omochao`); while
      disabled, the agent is absent from the roster, the A2A card, the review chain, and the
      delegator's task allows, its gate condition is waived, and its doc section stays template
      placeholder; re-enabling restores all of it (scripts/agent-toggle; round trip verified in a
      tmp clone; disable scenarios machine-verified in the suite)
- [x] `tests/selftest.sh` green locally on the full suite (all checks pass, none silently
      dropped), including the config gate with and without a disabled agent (103 checks, 73
      tests; the with-a-disabled-agent path machine-verified in simulation, plus the tmp-tree
      scenarios in ## Test Results)
- [x] Code compiles / linters pass
- [x] `Shadow`: no unresolved blockers or should-fix findings in `## Review` (re-run PASS; five
      nits recorded, none blocking)
- [x] `Omega`: no unresolved findings above `low` in `## Security` (re-run PASS; two lows and one
      nit recorded; full A2A authentication recorded as an operator protocol change)
- [x] `Big`: all harness checks PASS, with no silently dropped checks (re-run PASS at 103 checks,
      73 tests; the gateway leg is the suite's own declared skip on this machine, pre-existing
      drift recorded as a follow-up)
- [x] `Charmy`: no unresolved findings in `## License (Charmy)`, and gate outcome `PASS` or a
      `POLICY_EXCEPTION` recorded in the same section (re-run PASS; machine gate PASS exit 0,
      twice-recorded)
- [x] `Vector`: documentation updated as affected (README landed ffbcea8 with the credit)
- [x] All commits pushed to GitHub and the PR merged into `main` (operator instruction,
      2026-12-08: "Make sure you push all of your commits and merge") (PR #5 squash-merged as
      fdb73f0, all 32 branch commits pushed)
- [x] The release notes (PR body) and the README credit the Open Source Summit Japan audience
      for the three improvements and thank them for their feedback (operator instruction,
      2026-12-08, recorded verbatim in `## Status`) (PR #5 body and README both carry the credit)

---

## Next Actions

*Owner: whoever wrote last. The future only — delete what has been done. The second of the two sections
the PM reads.*

- [x] `task-planner`: write `## Plan` with the work breakdown for all three features (done
      2026-12-08: 12 work items WI-1..WI-12, the two `## Status` unknowns closed, committed
      disable state and machine-local peers file, validation and rollback named)
- [x] `Robotnik`: dispatch down the critical path one item per dispatch (done 2026-12-08: all
      work items landed; WI-12 prune pending this row)

*(Task complete: PR #5 merged as fdb73f0. No open actions. The only named follow-ups live outside
this task: live multi-instance verification on the operator's deployment, the gateway template
drift, and full A2A authentication, all recorded in their sections.)*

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

### Problem: where the KNOWN roster constant lives (WI-1)
**Option A — a second KNOWN list inside tests/config_gate.py** · How: copy the constant into the
gate so it stays standalone · Pros: the gate runs with no repo-root import path fiddling · Cons:
two lists to keep in lockstep; the plan's "three places" becomes four and the gate can disagree
with `team/roster/`, which the cycle graph and `scripts/agent-toggle` also read
**Option B — one canonical constant in `team/roster/`, imported by the gate** · How: the gate
puts its own repo root on `sys.path` and imports `KNOWN_ROSTER`/`REVIEW_CHAIN` from
`team.roster` · Pros: one list; gate, graph, and toggle cannot disagree; a roster change lands
in two places (roster module + state.py) instead of three · Cons: the gate is no longer
import-free (stdlib-only import, still self-contained as a script)
**Chosen:** B, because every roster consumer sharing one constant is the point of the derived
gate. The plan's "the `tests/config_gate.py` KNOWN constants" is satisfied by the import: the
gate's constants are `team.roster`'s.
**Competing priorities:** a slightly less standalone gate traded for one source of truth.

### Problem: making the gate testable against case trees (WI-1)
**Option A — a --root flag on the gate** · How: argparse in the gate · Pros: explicit · Cons:
every caller changes; the selftest invocation and the toggle would both need the flag, and a
bare `python3 tests/config_gate.py` would silently check a default
**Option B — the gate root resolves from `TEAM_DIR`, like `team/roster` and the A2A server** ·
How: root = TEAM_DIR when set, else the gate file's own repo root; case-tree tests pass the env
var to a gate subprocess · Pros: one convention across the whole platform; the real-tree default
is unchanged; the toggle pins TEAM_DIR explicitly so an operator-exported value cannot misdirect
it · Cons: the gate's target is env-dependent, so the toggle must set the env deliberately
(accepted and done)
**Chosen:** B. The tmp-tree tests in `tests/test_toggle.py` run the gate as a subprocess with
TEAM_DIR, the TASK-0041 case-tree method with a minimal input set (both agents directories,
AGENTS.md, the planning template, team/a2a/server.py).
**Competing priorities:** uniform env convention over per-tool flags.

### Problem: how the toggle rewrites the AGENTS.md chain (WI-2)
**Option A — line-targeted rewrites of the two named constructs** · How: edit only the
section-3 fixed-sequence line and the section-18 parenthetical, as the plan names them · Pros:
exactly the plan's letter · Cons: the section-3 single-chain line (`Amy` → `Tails` → ... →
`Charmy`) would still name a disabled reviewer, doc drift inside the same section the plan
targets
**Option B — whole-file replace of the backticked chain string** · How: compute the old and new
chain from `team.roster`, assert the old string is present (a missing string is drift and the
toggle refuses), replace every occurrence · Pros: hits all three chain lines (fixed-sequence,
single-chain, section-18 parenthetical) with no line-parsing fragility; missing-chain is
fail-closed · Cons: one more construct than the plan names, recorded here
**Chosen:** B. The rewrite covers the third line deliberately; the plan's intent ("AGENTS.md
shows the enabled chain") is served and the gate anchors the fixed-sequence line as before.
**Competing priorities:** plan-letter fidelity vs. doc consistency; consistency won, recorded.

### Problem: cycle-graph filtering (WI-2)
**Option A — filter stages inside `state.py`** · How: compute the active stages in the constants
module · Pros: one place · Cons: the constants module would read the roster at import time, so
TEAM_DIR set later (per test) would not retarget it
**Option B — filter at graph build in `cycle.py` (`_active_review_stages`)** · How:
`REVIEW_STAGES` filtered to the enabled roster once per `_wire()` call, env read at call time ·
Pros: `state.py` keeps the full constants exactly as the plan directs; a checkpointer-resumed
graph rebuilds from the current roster (the recorded limitation, visible in one function) ·
Cons: the wiring function gains a roster dependency
**Chosen:** B. An empty chain raises a named ValueError; `scripts/agent-toggle` refuses to
produce that state, so the error names an operator fix rather than a code path.
**Competing priorities:** import-time simplicity vs. call-time retargetability for tests.

### Problem: how a peer answers an announce or query (D2/WI-6)
**Option A — the sender waits for the peer's reply task to complete and parses it** · How:
`client.wait()` on the task each exchange returns, then parse the reply text · Pros: one
round trip, the caller holds the answer · Cons: the reply is the peer robotnik session's
model output, so the local side would have to parse free text deterministically, and every
exchange would block on the peer's single inference slot for minutes
**Option B — exchanges are fire-and-forget; replies arrive as incoming A2A tasks to this
instance's `@robotnik` and are recorded with `record-peer`** · How: `send` only, record the
task id, the PM records the reply when it lands · Pros: no local parsing of model text, no
blocking wait, the PM (a model session) interprets the reply where interpretation belongs ·
Cons: awareness is eventual, one exchange later
**Chosen:** B, which is also the plan's letter ("the local side of every exchange is plain
python"; the reply path was already specified as incoming A2A tasks to `@robotnik`).
`record-peer` accepts `--project`/`--paths` so a reply the PM has read can be recorded as a
structured claim that `detect_conflicts` sees, not just prose.
**Competing priorities:** immediacy vs. no model text crossing the local code path.

**Changes**

| File | What changed |
|---|---|
| `team/roster/__init__.py` | new: enabled/disabled/known sets, fixed review order, `TEAM_DIR`-aware, stdlib only, `chain_str` shared by gate and toggle |
| `tests/config_gate.py` | derived roster (union = KNOWN exactly), robotnik allows = enabled workers exactly, AGENTS.md chain = enabled chain in fixed order, worker-shape checks in both directories (temperature 0 added), static Compliance doc-contract and template checks |
| `tests/test_toggle.py` | new: case-tree gate simulations (unchanged tree, worker/reviewer/omochao disables pass; unknown, missing, chain drift, dead allow exit 1) plus the omochao cycle omission |
| `scripts/agent-toggle` | new: enable/disable with git mv, allow-line edit, AGENTS.md chain rewrite, gate-before-commit (fail-closed reset), refusals, `--dry-run`, `--reason` in the commit body |
| `team/graph/cycle.py` | review chain filtered from the enabled roster at graph build time |
| `tests/test_cycle.py` | five-stage histories, reviewer set derived from state constants, disabled-reviewer tmp-tree test |
| `tests/test_a2a.py` | card 12 skills, omochao spot-check |
| `.opencode/agents/omochao.md` | new: compliance reviewer, exact worker shape, VERDICT contract, data-inventory discipline |
| `.opencode/agents/robotnik.md` | omochao allow line, chain row, five-angle cycle block |
| `.opencode/agents/{charmy,omega,tails}.md` | chain-position prose corrected (Charmy fifth and last) |
| `team/graph/state.py` | `review_omochao` between `review_omega` and `review_big` in STAGES/REVIEW_STAGES/STAGE_AGENT |
| `AGENTS.md` | twelve-agent counts, doc contract + five-chain in section 3, section-9 Charmy-fifth + compliance-ownership paragraph, section-18 roster/toggle documentation |
| `planning/templates/planning-doc.md` | `## Compliance (Omochao)` between Security and License, DoD item |
| `team/coord/` | new (D2/WI-6): `registry.py` (claims with state + narrowing by re-claim, releases, peer activity, conflict detection = same project + overlapping path where overlap is equality or directory prefix, atomic write tmp + `os.replace`, stdlib only), `peers.py` (rendered machine-local peers.yaml loader, absent/empty = zero peers, malformed = a real error, PyYAML), `__init__.py` (`claim`, `release`, `query_peers`, `announce_to_peers`, `record_peer_activity`, `detect_conflicts`; exchanges ride `team.a2a.client.A2AClient` as `@robotnik` tasks, 10s wire timeout, unreachable recorded never raised, zero peers no-op, no model anywhere local) |
| `tests/test_coord.py` | new (D2/WI-6): 15 tests on tmp `TEAM_COORD_DIR`/`TEAM_COORD_PEERS` (the `TEAM_RUNS_DIR` pattern), one in-process fake A2A server as the peer (`srv.start(port=0, runner=...)`), claim/release/narrowing/idempotent release, conflict rule all three ways plus own-claim and peer-claim cases, peers loader, live query/announce, unreachable recorded, zero peers no-op; no model |
| `scripts/coord` | new (D2/WI-7): claim (prints detected conflicts), release, announce, query, record-peer (`--unreachable`, `--project`, `--paths` for incoming peer claims), peers; unreachable peer prints as a recorded observation and exits 0, real errors (release of an unknown task, announce without a claim, malformed peers file) exit 1; shebang so the selftest syntax gate covers it |
| `team/coord/peers.yaml.template` | new (D2/WI-7): commented example entries (name + A2A base URL), rendered-copy instructions in the header, `peers: {}` body; valid YAML |
| `tests/selftest.sh` | the coordination template joins `team/gateway/agentgateway.yaml.template` in the YAML parse loop (D2/WI-7) |
| `.opencode/agents/robotnik.md` | coordination steps as step 4 of "Setting up a task", before Amy is dispatched: claim, announce, query, peer activity and conflicts recorded into `## Status`; a conflict narrows the claim or halts the intake, never a question to the operator; incoming peer claims (A2A tasks to `@robotnik`) recorded via `record-peer`; zero peers leaves the flow identical to today (D2/WI-8) |
| `AGENTS.md` | "Multi-team coordination" subsection at the end of section 15 (D2/WI-8): the rendered peers file, the `.runs/coordination/` registry, the claim/announce/query protocol as ordinary A2A tasks to the peer's `@robotnik`, the peer-side cost (one robotnik session on its single inference slot), unreachable peers recorded never blocking, and the deferred items named (model-free registry read over A2A, automatic discovery, arbitration, stale-claim reaping) |

Commits (D1, one per work item, all GPG-signed on the feature branch):
`6348ae3` WI-1, `62ebe89` WI-2, `3341432` WI-3, `ce05bce` WI-4, `5a6a5d7` WI-5.
Commits (D2, one per work item, GPG-signed on the same branch):
`611c7fa` WI-6, `32cb834` WI-7, `82eccbe` WI-8.

**Verified beyond the plan's letter (recorded):**
- opencode's loader does not read `.opencode/agents.disabled/`: the documented agent locations
  are `.opencode/agents/<name>.md` and `~/.config/opencode/agents/<name>.md` only (fetched
  from https://opencode.ai/docs/agents/ on 2026-12-08; "Locations" section; nested paths under
  `.opencode/agents/` become agent IDs, a sibling directory is not a load path). The disabled
  directory stays where the plan put it; no relocation needed. Not verified against loader
  source, only the published docs.
- The toggle also rewrites the section-3 single-chain line (see the alternative above); the
  plan named two constructs, the implementation covers three so AGENTS.md cannot disagree with
  itself mid-disable.

**Checks run:** selftest 65 checks, 37 tests, fully green (baseline 55/28, only growing) ·
`python3 tests/config_gate.py` exit 0 on the 12-agent tree · toggle round trip in a
`git clone --no-local` tmp clone: `disable omochao --reason "D1 round-trip verification"` gate
green (11 enabled, 1 disabled) then `enable omochao` gate green (12 enabled, 0 disabled),
tree restored exactly (0 porcelain changes, 0 diff against the pre-round-trip commit), both
commits GPG-verified · `scripts/agent-toggle disable omega --dry-run` and the four refusals
(omochao-before-WI-3, amy, robotnik, unknown) behave as designed · commit signatures verified
with `git verify-commit` on all five WI commits.

**Checks run (D2):** selftest 82 checks, 52 tests, fully green (65/37 at the end of D1, only
growing) · `tests/test_coord.py` 15 passed standalone before integration · `scripts/coord`
smoke on a tmp `TEAM_COORD_DIR`: claim prints the claim and "no conflicts", query and peers
print "no peers configured" (this Mac has no rendered peers file, the default single-team
path), release prints "released", all exit 0 · no registry or rendered peers file in
`git status` (registry under tmp, `.runs/` already gitignored) · `team/requirements.txt`
untouched · no `[m]axTurns`/`[m]ax_turns` string anywhere in the D2 files (selftest gate
green).

**WI-9F fix round (Tails, one pass, 2026-12-08).** Every recorded finding from `## Review`,
`## Security` and the two cheap Charmy nits is fixed; nothing was disputed. One residue beyond
the digest: Big's empirical scenario re-run with a non-reviewer parked (vector) caught that
the blocker fix had derived the review chain but left the non-review stage names hardcoded in
the clean-cycle test, fixed as its own commit and recorded under Review finding 1's Resolution.
Left untouched on purpose: `team/gateway/` (Big's observation 2, the `bindAddress` template
drift against agentgateway 1.5.0, is pre-existing and the dispatch named it the operator's
follow-up, not this round's), and Charmy's finding 1 (the machine gate's execution route in
that role's harness, not a code fix; the gate itself runs green in selftest and Big's direct
run, both recorded in `## Test Results`).

**Alternatives considered (WI-9F)**

### Problem: how the toggle restores a failed run (Review 4, Security 13)
**Option A — one shared `git reset --hard HEAD` routine on every die path** · How: extend the
existing gate-red reset to the rewrite/insert/commit die paths · Pros: one git call, the tree
was clean at the start so HEAD is the pre-state · Cons: the clean check ran once, at the start,
so a concurrent operator edit made mid-run (the exact loss Security 13 names) is destroyed by
the reset, and the whole-tree scope cannot be narrowed per-path
**Option B — snapshot the touched files, restore only those** · How: bytes of robotnik.md and
AGENTS.md before the first mutation, a plain `git reset` (mixed, which unstages but never
touches file contents) to undo the toggle's own staged rename, and a plain move of the agent
file back · Pros: the restore cannot touch a file the toggle did not touch, so a concurrent
edit anywhere else survives every failure path; no `--hard` exists in the script at all ·
Cons: more code than one git call, and a concurrent edit to one of the toggle's own two files
is still lost (unclosable: same path, recorded in the script's docstring)
**Chosen:** B, plus the pre-commit porcelain re-check (every line must name only the toggle's
own paths) and a commit that stages exactly those paths, so a concurrent edit is neither
swept into the signed chore commit nor destroyed by a rollback.
**Competing priorities:** operator-edit safety over restoration simplicity.

### Problem: coherent record-peer conflict checking (Review 2)
**Option A — check conflicts before saving the peer claim** · How: run `detect_conflicts`
first, then record · Pros: no new API surface · Cons: the printed conflicts then describe a
registry state the record has not landed in yet (a failed save misleads), and the ordering
that produced the bug (save, then check) is the same one the PM protocol describes
**Option B — an `exclude_peer` argument to `detect_conflicts`, used by the CLI** · How: skip
every entry from that peer during the peer scan · Pros: the entry is durable before any
check, the exclusion is explicit and unit-testable, and other peers' claims plus this
instance's own claims remain visible (the real conflicts) · Cons: one more argument on the
library API
**Chosen:** B.
**Competing priorities:** durability and explicitness over API minimalism.

### Problem: the chain spelled without backticks in robotnik.md (Review 7)
**Option A — the toggle rewrites every chain spelling in robotnik.md** · How: the diagram
runs, the "then"-spelled dispatch sequence, and the subagents table's ordinals, all
regenerated per toggle · Pros: the file keeps its original shape · Cons: three fragile
constructs in the rewrite forever, and ordinal regeneration still leaves a disabled
reviewer's table row claiming a position
**Option B — rewrite the diagram's plain chain runs, remove the other hardcoded spellings** ·
How: the dispatch prose points at AGENTS.md section 3 instead of naming the sequence, and
the table rows drop first-through-fifth for "review chain (AGENTS.md section 3)" · Pros: the
chain is spelled in exactly one place per file (the diagram, which the toggle rewrites),
nothing else can drift, and AGENTS.md section 3 stays the single source of the order ·
Cons: robotnik.md loses its inline name-by-name dispatch sentence (a readability cost,
traded for never disagreeing with the gate-held chain)
**Chosen:** B.
**Competing priorities:** permanent drift-elimination over per-toggle rewrite coverage.

**Changes (WI-9F)**

| File | What changed |
|---|---|
| `tests/test_a2a.py` (`aafffc3`) | card count equals the enabled set, roster union still checked against `KNOWN_ROSTER`, omochao spot-check follows the roster, tmp-tree committed-disable test |
| `tests/test_cycle.py` (`aafffc3`, `e05feab`) | stage history derived from the enabled roster: the review chain first, then (the residue) every non-review stage through `STAGE_AGENT`, final-stage assertion follows the derived history |
| `team/graph/cycle.py` (`aafffc3`) | every stage roster-filtered at graph build (intake/docs/release/archive included), router continue target derived (END when no post-review stage exists), cycle-without-stages behaviour documented in the module docstring |
| `team/roster/__init__.py` + `tests/config_gate.py` (`aafffc3`) | `enabled_workers` is the single worker-set spelling, and the gate calls it |
| `scripts/coord` | record-peer excludes the peer it just recorded, labels unverified peer claims with a fixed preamble, conflict lines carry the verified flag |
| `team/coord/registry.py` | `WHOLE_PROJECT` marker (`.`, `""`, `/` conflict with every path on the project), leading `./` stripped, case-folded comparison (rule stated in the docstring), absolute/`~` paths refused at record time, `verified` flag on peer entries, `exclude_peer` on `detect_conflicts` |
| `team/coord/__init__.py` | `self_name()` reads the server's `TEAM_NAME` (lazily imported, so the docstring's claim is true); exchange entries are `verified=True` by construction (locally witnessed) |
| `scripts/agent-toggle` | snapshot/restore of the touched files on any failure after the first mutation, no `git reset --hard` anywhere, pre-commit porcelain re-check listing only the toggle's paths, explicit-path staging (never `-a`), robotnik.md diagram chain rewrite (fail-closed on a missing run), emptied parking-directory cleanup on enable |
| `.opencode/agents/robotnik.md` | intake step 4: public-safe digest boundary into `## Status` (no peer names/URLs/claim text in committed docs) and unverified peer claims recorded and surfaced but never narrowed or halted on; dispatch prose points at section 3; table ordinals dropped |
| `AGENTS.md` | section 15: digest boundary, unverified-peer-claim rule, unverified marker in the registry description; section 18: widened rewrite scope, restore behaviour, explicit-path commit |
| `tests/test_cli.py` | new: both real CLIs as subprocesses — `scripts/coord` on tmp `TEAM_COORD_DIR`/`TEAM_COORD_PEERS` (claim/release, absolute-path refusal, peers, record-peer real-vs-self conflict, clean claim), `scripts/agent-toggle` in a tmp `git clone --no-local` with identity and `commit.gpgsign=false` inside the clone only (round trip, rollback, refusals, dry run) |
| `tests/test_coord.py` | whole-tree, `./`/case-variant, absolute-path-refusal, verified-flag and exclude-peer tests |
| `tests/selftest.sh` + `team/licenses/policy.yaml` | the stale Apache-2.0 prose corrected to the MIT root (Charmy finding 2; prose only, no scanner or policy semantics touched) |

Commits (WI-9F, all GPG-signed on the feature branch, signatures verified with
`git verify-commit`): `aafffc3` tests-blocker/cycle-filtering/gate-spelling (Review 1, 3, 9),
`2cc5aff` coord fixes (Review 2, 5, 8; Security 12; Security 10's data model; the coord half
of Review 6), `4337586` toggle hardening (Review 4, 13; Review 7's mechanism; the toggle half
of Review 6; the AGENTS.md section-15/18 text), `8a0a237` boundary/protocol docs (Security 10,
11; Review 7's de-drift), `f902ed7` licence prose (Charmy finding 2), `e05feab` the
whole-cycle-history residue (Review 1/3, found by the empirical re-run).
`aafffc3` was present in the checkout when this round started — the dispatch said the
cancelled prior attempt had touched nothing, and it had — and was verified this pass (its
tests green, its behaviour confirmed by the empirical scenarios) rather than redone.

**Checks run (WI-9F):** `PATH=<venv> bash tests/selftest.sh` fully green, 103 checks, 73
tests, exit 0 (82/52 at the end of D2; growth only, the CI min-count assertion of 40 stays
satisfied; the gateway leg is skipped by the suite itself on this machine, the binary absent
at the selftest's default path — pre-existing, Big's observation 2, untouched) · Big's
empirical scenario re-run: tmp `TEAM_DIR` tree with omochao parked in
`.opencode/agents.disabled/` → `pytest tests/test_a2a.py -k card` 2 passed and
`pytest tests/test_cycle.py` 9 passed; the same with vector parked → cycle suite 9 passed
(this run caught the `e05feab` residue: the first re-run failed the clean-cycle test) and
with knuckles parked → 9 passed; card test 2 passed under both non-reviewer trees · toggle
round trip in a tmp `--no-local` clone via the new CLI test: disable omochao green (gate
green, committed, AGENTS.md and robotnik.md chains rewritten, allow line dropped), enable
omochao green, `git diff` against the pre-round-trip commit empty, `git status --porcelain`
clean · rollback pinned: drifted AGENTS.md chain → disable dies mid-mutation with nothing
staged, nothing committed, tree clean · refusal matrix and dry run green · all six commits
verified with `git verify-commit`.

**Code state of this branch at the end of the WI-9F round: `e05feab`** (the planning-doc
commit recording this entry follows it; no code changes after `e05feab`).

---

## Review

*Owner: `Shadow`. Read-only — findings only, no edits. Severity order, blockers first.*

### The committed disable state fails selftest, so the toggle cannot ship its own state
**Severity:** blocker
**Where:** `tests/test_a2a.py:72`, `tests/test_cycle.py:78-83`, with `tests/conftest.py:13` and `scripts/hooks/pre-push:13`
**Problem:** The config gate was made roster-derived, but the pytest layer was pinned to the all-enabled state (a literal 12-agent card count and a hardcoded full five-reviewer stage history), and both read the real checkout through conftest's `TEAM_DIR`, so any sanctioned disable turns selftest red.
**Failure scenario:** Operator runs `scripts/agent-toggle disable omochao --reason "x"`; the gate is green (roster-derived) and the commit lands; the next `git push` fires `scripts/hooks/pre-push`, which runs `tests/selftest.sh`; `test_agent_card_matches_roster_files` reads the card from the now 11-file `.opencode/agents/` and fails `assert len(skill_ids) == 12` (any agent's disable hits this; a reviewer's disable also fails `test_cycle_runs_start_to_archive_with_clean_reviews`, which expects all five review stages in `stage_history`). The push is blocked, and the Team Selftest workflow fails the same way on a PR carrying the disable. DoD box 4 (selftest green with and without a disabled agent) is unmet at the pytest layer, and the state the feature exists to produce can never pass the team's standing push gate.
**Suggested direction:** Derive both assertions from `team.roster` the way the gate now does; the card count from the enabled set (with the omochao spot-check conditioned on omochao being enabled), and the full-chain history from `enabled_review_chain()` mapped to stage names, so the suite is green in both roster states.
**Resolution:** *(filled by `Tails`)* fixed in `aafffc3` and `e05feab`: the card count equals the enabled set with the roster union still checked against `KNOWN_ROSTER`, and the clean-cycle history derives from the enabled roster. `aafffc3` was present in the checkout when this fix round started (the dispatch said the cancelled prior attempt touched nothing; it had, and that commit fixes findings 1, 3 and 9) and was verified this pass rather than redone; the empirical re-run below then caught its residue, fixed in `e05feab`: the review chain was derived but `expected_history` still hardcoded intake/docs/release/archive, so a committed non-reviewer disable failed the clean-cycle test the same way. Both are pinned by tests (`test_agent_card_matches_roster_files`, `test_agent_card_shrinks_with_a_committed_disable`, `test_disabled_non_reviewer_stage_is_skipped`) and by the empirical scenario runs recorded in `## Implementation` (omochao, vector and knuckles each parked in a tmp `TEAM_DIR`, all green).

### record-peer always reports a conflict with the peer it just recorded
**Severity:** should-fix
**Where:** `scripts/coord:113-119` with `team/coord/registry.py:213-231`
**Problem:** `cmd_record_peer` saves the peer claim first and then runs `detect_conflicts` with that same peer's project and paths, and the peer loop takes the newest paths-carrying entry per peer (which is now the entry just written), so the peer's claim is reported as conflicting with itself.
**Failure scenario:** Registry empty; `scripts/coord record-peer other-instance "TASK-0050 on proj-x" --project proj-x --paths team/a2a/` prints `conflict with peer other-instance (same project, overlapping paths: team/a2a/)` and then `conflicts recorded above: narrow the claim or halt the intake`; robotnik.md step 4 (`.opencode/agents/robotnik.md:111-120`) tells the PM to act on exactly that output, so a clean intake gets narrowed or halted over a conflict that does not exist. Real conflicts are still found, nothing is missed, but every structured record-peer run adds the false one.
**Suggested direction:** Exclude the just-recorded entry from the check (an `exclude` argument to `detect_conflicts`, or check against `active_claims` only when recording a peer claim), and add a CLI-level test for `record-peer` output.
**Resolution:** *(filled by `Tails`)* fixed in `2cc5aff`: `detect_conflicts` gained an `exclude_peer` argument (skipping every entry from that peer) and `scripts/coord record-peer` passes the peer it just recorded, so the check sees this instance's own claims and other peers' claims, never the claim against itself. Pinned by `tests/test_cli.py::test_coord_cli_record_peer_reports_real_conflicts_not_itself` (the self-conflict string is asserted absent, the real one present) and `tests/test_coord.py::test_detect_conflicts_excludes_a_named_peer`.

### Disabling a non-reviewer leaves cycle stages wired to an agent that no longer exists
**Severity:** should-fix
**Where:** `team/graph/cycle.py:160-192` with `scripts/agent-toggle:161-166`
**Problem:** `_active_review_stages` filters only the review stages at build time, while `agent-toggle` refuses only robotnik, amy and tails, so a sanctioned disable of sonic, vector, knuckles or espio produces a graph whose intake, docs, release or archive stage still dispatches to an agent with no file.
**Failure scenario:** `scripts/agent-toggle disable knuckles` passes the gate and commits; the next `run_cycle` wires `release` as before; `OpencodeRunner` runs `opencode run --standalone --agent knuckles`, opencode cannot find the agent, the error text is recorded as the stage's output, and since `release` is not a review stage no verdict is read and the run continues to `archive`; the cycle completes and reports success with a dead release stage. Nothing filters, refuses, or halts, and no test covers a non-reviewer disable (the cycle tests disable reviewers only).
**Suggested direction:** Either filter every stage against the enabled roster in `_wire` (refusing to build when a non-review stage's agent is disabled, the way the empty chain is refused), or extend the toggle's refusals to the four non-review cycle agents so the state cannot be produced.
**Resolution:** *(filled by `Tails`)* fixed in `aafffc3`: `_active_stages` filters every stage whose agent is disabled at graph build (intake/docs/release/archive included), the router's continue target is the derived first post-review stage or END when none exist, and the module docstring records what a cycle without those stages does (it starts at plan and ends on a clean review round). Pinned by `test_disabled_non_reviewer_stage_is_skipped` and `test_cycle_without_intake_or_post_review_stages_ends_cleanly`, and by the vector and knuckles empirical runs recorded in `## Implementation`.

### Rollback exists only for a red gate; every other mid-toggle failure strands a half-applied tree
**Severity:** should-fix
**Where:** `scripts/agent-toggle:117-158`
**Problem:** `run_gate` is the only failure path that resets (`git reset --hard HEAD`), while `rewrite_agents_md_chains` (`scripts/agent-toggle:125-127`), `insert_allow_line` (`scripts/agent-toggle:107-108`) and `commit` (`scripts/agent-toggle:157-158`) all `die()` after the `git mv` and file edits have already happened, leaving the tree dirty with nothing committed.
**Failure scenario:** AGENTS.md's fixed-sequence line was hand-edited; `scripts/agent-toggle disable omega` stages the `git mv`, drops the allow line, then `rewrite_agents_md_chains` dies with "AGENTS.md does not carry the current enabled chain"; the tree now holds a staged rename plus an edited robotnik.md, no commit, no reset, and the next toggle refuses with "the working tree is dirty" without naming a restore step. A `git commit` failure after a green gate (signing agent down) strands the same half-applied state.
**Suggested direction:** Wrap the mutation sequence so every exit after the first mutation restores HEAD (one reset routine shared by the gate-red path and the die paths), and pin it with an end-to-end test in a tmp clone.
**Resolution:** *(filled by `Tails`)* fixed in `4337586`: the whole mutation sequence is wrapped so any failure after the first mutation (red gate, missing chain string, failed commit, Ctrl-C) restores exactly the files the toggle touched, from a snapshot taken before the first mutation plus a plain `git reset` (mixed, unstages only) and a move of the agent file back. `git reset --hard` is gone entirely, per the finding's own caveat that it can destroy unrelated operator edits. Pinned end-to-end by `tests/test_cli.py::test_toggle_rollback_restores_the_tree` (a drifted AGENTS.md chain makes the disable die mid-mutation; nothing staged, nothing committed, tree clean).

### Whole-project claim paths never conflict with anything
**Severity:** should-fix
**Where:** `team/coord/registry.py:175-189`
**Problem:** `_paths_overlap` is equality or slash-prefixed directory containment, and `_norm` leaves `.`, the empty string and `/` unchanged, so a path that means "the whole tree" overlaps nothing but its own spelling.
**Failure scenario:** The PM runs `scripts/coord claim TASK-A proj-x .` (the CLI help at `scripts/coord:146` says "file or directory paths this claim covers", and `.` is the natural whole-checkout spelling); a peer claim on proj-x over `team/a2a/` is on record; `detect_conflicts` returns [] because `team/a2a` does not start with `./`; both teams work team/a2a concurrently, the exact collision the feature exists to prevent, and the registry records nothing.
**Suggested direction:** Normalize `.` and the empty string (and a bare `/`) to a root sentinel that contains every path, or refuse such paths at claim time with a message telling the PM to name real function paths.
**Resolution:** *(filled by `Tails`)* fixed in `2cc5aff`: `.`, the empty string and a bare `/` normalize to a `WHOLE_PROJECT` marker that overlaps every path on the same project, so a whole-tree claim conflicts with everything, never nothing (refusing was rejected: `.` is the natural whole-checkout spelling the CLI help invites, and a peer's whole-tree claim still arrives over A2A and needs somewhere to land). Pinned both directions by `test_whole_tree_claim_conflicts_with_every_path`.

### The two new CLIs have no automated coverage
**Severity:** should-fix
**Where:** `tests/test_toggle.py:79-102`, and the absence of any test invoking `scripts/coord`
**Problem:** `test_toggle.py` re-implements the toggle's steps by hand (move, drop, rewrite) instead of running `scripts/agent-toggle`, and nothing in the suite runs `scripts/coord`, so the riskiest new code (git mutation plus rollback in the toggle; argv handling and conflict output in the coord CLI) is exercised only by the manual runs recorded in `## Implementation`.
**Failure scenario:** Both the record-peer self-conflict and the stranded-tree rollback gap above pass selftest green, because no test executes the real CLIs; a future edit to `insert_allow_line` or `cmd_record_peer` that breaks them keeps the suite green too.
**Suggested direction:** Add an end-to-end toggle test in a tmp clone (the round-trip recipe already recorded in `## Implementation`) and CLI-level tests for `scripts/coord` against tmp `TEAM_COORD_DIR`/`TEAM_COORD_PEERS`, so the shipped commands rather than simulations of them are what the suite pins.
**Resolution:** *(filled by `Tails`)* fixed in `2cc5aff` and `4337586`: `tests/test_cli.py` runs both real CLIs as subprocesses. `scripts/coord` runs against tmp `TEAM_COORD_DIR`/`TEAM_COORD_PEERS` (claim/release, absolute-path refusal, peers, record-peer's real-vs-self conflict output, clean-claim output); `scripts/agent-toggle` runs the clone's own copy of the script inside a tmp `git clone --no-local` of the repository with a local identity and `commit.gpgsign=false` set inside the clone only (the real checkout's global signing untouched): round trip green at both ends with the tree restored exactly, rollback leaving nothing staged or committed, the refusal matrix, and dry-run mutating nothing.

### The toggle rewrites AGENTS.md's chain but not the same chain spelled without backticks in robotnik.md
**Severity:** nit
**Where:** `scripts/agent-toggle:117-128` against `.opencode/agents/robotnik.md:83-85` and `:150-154`
**Problem:** `rewrite_agents_md_chains` replaces the backticked chain string, while robotnik.md's cycle diagram and subagents table write the chain without backticks, so a reviewer disable leaves the delegator's own instructions naming the disabled reviewer.
**Failure scenario:** `scripts/agent-toggle disable charmy` lands; AGENTS.md shows the four-chain while robotnik.md still ends its cycle diagram at Charmy and lists her fifth in the table; a dispatch attempt is refused at the task-allow level (safe), but the delegator's primary instruction file disagrees with the gate-held chain until someone hand-edits it.
**Suggested direction:** Extend the rewrite to robotnik.md's two un-backticked chain runs, or record in AGENTS.md section 18 that only AGENTS.md is rewritten and that robotnik.md's "skipped without comment" sentence is the operative rule.
**Resolution:** *(filled by `Tails`)* fixed in `4337586` and `8a0a237`: the toggle rewrites robotnik.md's cycle-diagram chain runs (fail-closed on a missing run, like the AGENTS.md rewrite), and `8a0a237` removed the other hardcoded chain spellings so there is nothing left to drift: the dispatch prose now points at AGENTS.md section 3 instead of naming the reviewers in sequence, and the subagents table rows dropped the first-through-fifth ordinals. The chain is now spelled in exactly one place per file (the diagram, which the toggle rewrites), pinned by the round-trip test's assertion that the diagram no longer names the disabled reviewer.

### self_name()'s docstring claims a read of the A2A server's advertised name that the code does not do
**Severity:** nit
**Where:** `team/coord/__init__.py:43-47`
**Problem:** The docstring says the fallback is "the team name the A2A server advertises", but the function returns the literal `team-chaotix` and never reads `team.a2a.server`.
**Failure scenario:** `team/a2a/server.py:59` (`TEAM_NAME`) is changed for a second deployment; announce and query briefs still say `team-chaotix` because the literal never followed the server, and a reader trusting the docstring would not expect that.
**Suggested direction:** Delete the claim and state it is a fixed literal, or read the server's constant if the dependency direction allows.
**Resolution:** *(filled by `Tails`)* fixed in `2cc5aff`: `self_name()` now actually reads `team.a2a.server.TEAM_NAME` (imported lazily inside the function, so importing `team.coord` still does not pull the HTTP server), so the docstring's claim is true of the code and a deployment that renames the team changes the coordination name with it.

### enabled_workers is dead code whose docstring says the config gate calls it
**Severity:** nit
**Where:** `team/roster/__init__.py:94-97` against `tests/config_gate.py:125`
**Problem:** No consumer imports `enabled_workers`; the gate recomputes the worker set inline (`expected = set(a for a in enabled if a != DELEGATOR)`), while the docstring says "the config gate checks it", which is not true of the code.
**Failure scenario:** A future edit changes one spelling (the gate's inline comprehension or the function) and not the other; the module whose stated purpose is that consumers cannot disagree carries two spellings of the worker set, and a reader following the docstring audits the wrong place.
**Suggested direction:** Have the gate call `enabled_workers(root)` so there is one source of truth, or delete the function.
**Resolution:** *(filled by `Tails`)* fixed in `aafffc3`: the gate's robotnik-allows check takes the expected worker set from `team.roster.enabled_workers(root)` (the single spelling), so the function has a caller and its docstring is true of the code.

**Verified clean, recorded so the next pass does not redo it.** Every check in the old static gate survives in the derived gate (roster equality in both directions via the union check, allows equality, mode primary, `#low`, question deny, turn caps, the chain pinned to the section-3 fixed-sequence line with the trailing-arrow lookahead, the template checks, and the A2A static-roster check; `temperature: 0` is new), so nothing was silently weakened. `--dry-run` prints exactly the steps the real run performs and mutates nothing. The router rewires correctly around the last enabled review stage and `fix` loops back to the first enabled one; `max_revisions` semantics are unchanged by a shorter chain. The AGENTS.md counts (twelve agents at `AGENTS.md:4`, eleven workers at `AGENTS.md:112`), the template's Compliance placement, this doc's own section order, and robotnik.md's step-4 commands against the real `scripts/coord` argv all agree. No pre-existing issue outside this branch's diff was examined.

VERDICT: FAIL one blocker (the committed disable state fails selftest and therefore the pre-push gate), plus five should-fix and three nit findings, all recorded above

**Re-run pass (Shadow, 2026-12-08, WI-9F fix round at branch tip `b04ce8b`, read-only).** Every
prior finding above was re-verified against the code in this session, not against the fix-round
report, and every Resolution line was checked against the commit it names. The originals above
stand as written; this block records the verified state and the fix round's own new findings.

- **Blocker (roster-derived card count and stage histories): verified resolved.**
  `tests/test_a2a.py:79-93` derives the card from `enabled_agents()` with the roster union still
  checked against `KNOWN_ROSTER` and the omochao spot-check conditioned on the roster;
  `tests/test_cycle.py:38-54` (`expected_history`) derives every stage through `STAGE_AGENT`
  against the enabled roster, and `e05feab`'s diff is exactly the residue the Resolution
  describes (the final-stage assertion follows the derived history, `tests/test_cycle.py:106`).
  Both roster states are pinned by the tmp-tree tests (`test_agent_card_shrinks_with_a_committed_disable`,
  `test_disabled_non_reviewer_stage_is_skipped`,
  `test_cycle_without_intake_or_post_review_stages_ends_cleanly`). No hardcoded 12-count or
  five-stage history remains in the suite (the literal 11 in `tests/test_a2a.py:119` is inside a
  test that itself parks omochao, so it is a derived count of the tree that test builds).
- **record-peer self-conflict (should-fix): verified resolved.** `detect_conflicts` takes
  `exclude_peer` and skips the whole peer (`team/coord/registry.py:257-312`), and
  `scripts/coord`'s `cmd_record_peer` passes the peer it just recorded, so the check sees this
  instance's own claims and other peers' claims only. Pinned by
  `tests/test_cli.py::test_coord_cli_record_peer_reports_real_conflicts_not_itself` (the
  self-conflict string asserted absent, the real one present) and
  `tests/test_coord.py::test_detect_conflicts_excludes_a_named_peer`.
- **Non-reviewer dead stages (should-fix): verified resolved.** `_active_stages`
  (`team/graph/cycle.py:166-190`) filters every stage by the enabled agent at build
  (intake/docs/release/archive included, verified against `STAGE_AGENT` in `team/graph/state.py`),
  the router's continue target is the derived first post-review stage or END
  (`cycle.py:252-256`), and the module docstring records the without-intake/without-tail
  behaviour, matching the two pinning tests.
- **Toggle rollback (should-fix): verified resolved.** The whole mutation sequence is wrapped
  (`scripts/agent-toggle:337-374`), every `die` path and Ctrl-C runs the restore
  (`restore`, `:235-267`: snapshot of the touched files, plain `git reset`, move back, parking-dir
  cleanup), `git reset --hard` appears nowhere in the script (checked by search; only the
  docstrings say it is gone), and the pre-commit porcelain re-check plus explicit-path commit
  (`verify_touched_only`, `commit`) behave as the AGENTS.md section 18 text records. Pinned by
  `tests/test_cli.py::test_toggle_rollback_restores_the_tree`.
- **Whole-project claim paths (should-fix): verified resolved.** `WHOLE_PROJECT`
  (`team/coord/registry.py:63`) with `_norm` mapping `.`, the empty string and a bare `/`
  (`:227-241`) and `_paths_overlap` treating the marker as overlapping every path on the same
  project (`:244-250`), pinned both directions by
  `tests/test_coord.py::test_whole_tree_claim_conflicts_with_every_path`. One rarer spelling of
  the same class survives; new finding N2 below.
- **CLI subprocess tests (should-fix): verified resolved.** `tests/test_cli.py` runs both shipped
  CLIs as subprocesses: `scripts/coord` against tmp `TEAM_COORD_DIR`/`TEAM_COORD_PEERS` (no
  machine-local state touched, no network) and `scripts/agent-toggle` inside a tmp
  `git clone --no-local` (local transport, no network) with identity and `commit.gpgsign=false`
  set inside the clone only, so signing is not needed and the real checkout's global config is
  not modified. No leaks found; one machine-config portability gap remains, new finding N5 below.
- **robotnik.md chain rewrites (nit): verified resolved.** `rewrite_robotnik_chains`
  (`scripts/agent-toggle:155-168`) replaces the un-backticked diagram runs fail-closed, and both
  runs the file carries (`robotnik.md:83` and `:85`) are covered by the one replace. `8a0a237`
  de-drifted the rest as claimed: the dispatch prose points at AGENTS.md section 3
  (`robotnik.md:93-94`), the subagents table carries no ordinals (`:157-161`). Pinned by the
  round-trip test's `Omochao → Big` assertion.
- **self_name docstring (nit): verified resolved.** `team/coord/__init__.py:43-54` lazily imports
  `TEAM_NAME` from `team.a2a.server` (the constant exists, `team/a2a/server.py:59`), so the
  docstring is true of the code.
- **enabled_workers (nit): verified resolved.** The gate takes the expected worker set from
  `team.roster.enabled_workers(root)` (`tests/config_gate.py:128`, landed in `aafffc3`), the only
  spelling in the codebase, and the docstring is true of the code.

New findings from the fix round's own code, severity order; all are nits, none blocks the merge
conditions this section gates.

### The roster module's spine comment claims intake cannot be filtered, which this round's own filtering falsifies
**Severity:** nit
**Where:** `team/roster/__init__.py:37-40` against `team/graph/state.py:52` and `team/graph/cycle.py:13-15`
**Problem:** The `CYCLE_SPINE` comment says "intake -> plan -> implement -> fix are wired on them, so their stages cannot be filtered out of the graph. Never disableable", but intake's stage is wired on sonic (`STAGE_AGENT["intake"] = "sonic"`), sonic is disableable, and since `aafffc3` every stage is roster-filtered, so a disabled sonic removes the intake stage, exactly as `cycle.py`'s own docstring records ("a cycle without an intake stage starts at plan").
**Failure scenario:** An operator reads the roster module to see what a disable of sonic does, concludes the intake stage "cannot be filtered out", and disables sonic; the cycle starts at plan, no intake ever runs, and the roster module's comment assures them that could not happen.
**Suggested direction:** Correct the comment to name plan/implement/fix (the amy/tails stages) and record that intake is wired on sonic, whose disable skips the stage.
**Resolution:** *(filled by `Tails`)*

### `..` claims escape the whole-project mapping and conflict with nothing
**Severity:** nit
**Where:** `team/coord/registry.py:121-131` with `:227-241`
**Problem:** `_validate_paths` refuses only absolute and `~`-prefixed paths, and `_norm` maps only the empty string, `.` and `/` to `WHOLE_PROJECT`, so a claim on `..` (or `../`) is accepted and normalizes to the literal `..`, which overlaps nothing but itself, the same failure class as the whole-tree finding above with a rarer spelling.
**Failure scenario:** `scripts/coord claim TASK-A proj-x ..` records a claim the PM means as the whole checkout and prints "no conflicts in the local registry" while a peer claim on proj-x over `team/a2a/` is on record; both teams work the same paths and the registry records nothing.
**Suggested direction:** Map `..`-rooted spellings to `WHOLE_PROJECT` or refuse them at record time with the same repo-relative message as absolute paths.
**Resolution:** *(filled by `Tails`)*

### The documented operator-corroboration route has no CLI surface, so a corroborated peer claim can never be recorded verified
**Severity:** nit
**Where:** `scripts/coord:107-136` against `team/coord/registry.py:197-202` and AGENTS.md section 15
**Problem:** The registry's `verified` flag and AGENTS.md section 15 both describe operator corroboration as a route to a verified peer claim, but `cmd_record_peer` never passes `verified`, so every CLI-recorded peer claim lands `verified=False` and its conflicts always print "(unverified peer claim)".
**Failure scenario:** The operator corroborates a peer's claim on proj-x and tells the PM to respect it; the PM records it with `scripts/coord record-peer`, the entry stays unverified, and per the intake protocol the PM still never narrows or halts on it, so the documented "operator's call" outcome is reachable only as `## Status` prose, never in the data the conflict check reads.
**Suggested direction:** A `--corroborated` flag on record-peer used only on an explicit operator instruction, or a note in the registry docstring and section 15 that the corroborated state is library-only until such a flag exists.
**Resolution:** *(filled by `Tails`)*

### `_active_stages` silently drops any non-review stage placed inside the review span
**Severity:** nit
**Where:** `team/graph/cycle.py:183-190`
**Problem:** The head/tail partition assigns every non-review stage to before or after the review span computed from `STAGES`; a non-review stage that `STAGES` ever positions inside the review span appears in neither list and vanishes from the graph even with its agent enabled, with no error. Not triggerable today (the review stages are contiguous in `STAGES`, verified), so this is a latent guard, not a live bug.
**Failure scenario:** A future edit inserts a stage between `review_omega` and `review_omochao` in `team/graph/state.py`; `_active_stages` drops it, the cycle never runs it, and nothing fails or names the loss.
**Suggested direction:** Fail closed on a non-review stage that lands inside the span (assert the partition covers `STAGES` minus the review stages), or splice each stage by its own position.
**Resolution:** *(filled by `Tails`)*

### The tmp-clone toggle tests inherit the machine's global git config beyond the three pinned keys
**Severity:** nit
**Where:** `tests/test_cli.py:101-119`
**Problem:** `tmp_clone` pins `user.name`, `user.email` and `commit.gpgsign` inside the clone only, but every other global setting, notably `core.hooksPath`, is inherited, so the clone's commits run whatever global hooks the operator machine carries.
**Failure scenario:** An operator machine with a global `core.hooksPath` whose pre-commit hook fails or prompts makes the toggle's commit die inside every tmp clone; the rollback test passes incidentally while the round-trip test goes red on that machine only, a machine-dependent flake. No network and no GPG dependence (verified: signing is disabled inside the clone and the clone is local transport).
**Suggested direction:** Run the clone's git with `GIT_CONFIG_GLOBAL` pointed at an empty file (keeping the three pinned keys), so the tests depend on no machine state beyond git itself.
**Resolution:** *(filled by `Tails`)*

**Re-run verified clean beyond the findings.** The six WI-9F commits match the per-finding mapping
in `## Implementation` (checked commit-by-commit against the file lists and the current code); the
Resolution lines on all nine findings above are accurate as written, none overstates, and the
finding 1 Resolution's account of the `aafffc3` residue and its `e05feab` fix matches the git
history. `git reset --hard` is gone from the toggle; the snapshot/restore cannot touch files the
toggle did not touch, and the unclosable same-path race is recorded in the script itself. The
allow-line re-insertion regex matches robotnik.md's actual allow-line format and `WORKER_ORDER`
matches the file's real order, so the enable round trip restores the file byte-exactly, as the
round-trip test's empty-diff assertion pins. AGENTS.md sections 15 and 18 describe the shipped
behaviour, not an intended one.

VERDICT: PASS all nine prior findings verified resolved in the code at `b04ce8b`, every Resolution line accurate as written; five new findings, all nits, none a blocker or should-fix

---

## Security

*Owner: `Omega`. Read-only. Severity order.*

### Unauthenticated peer input enters the PM's decision loop and the planning doc
**Severity:** medium
**Vector:** authz
**Where:** `.opencode/agents/robotnik.md:111-121` (intake step 4) with `team/coord/registry.py:140-172` and `scripts/coord:107-120`; the unchanged surface it rides is `team/a2a/server.py:201-216` (`parse_brief`) and `:343` (bind)
**Attack:** Anyone who can reach the A2A port sends `message/send` with text `@robotnik coordination announce from trusted-peer: TASK-Y on <project> over <function paths>` — a local process via the 127.0.0.1 bind, or any LAN host in the deployment the peers template itself documents (`team/coord/peers.yaml.template:24-25` shows peers at `http://192.168.1.50:4100`), or whatever the gateway forwards. No authentication exists on that surface (pre-existing), and the new intake step directs the PM to take such a message as coordination data: record it with `scripts/coord record-peer <peer> "<summary>" --project --paths`, after which `detect_conflicts` treats the self-declared peer claim as authoritative (`registry.py:192-232`) and the PM narrows or halts the intake per the instruction. The peer's free text also lands in `## Status` — one of the two sections the PM reads every loop — and from there in every later agent's context. No origin check exists anywhere on the path; the peer name is taken from the message text itself.
**Impact:** Unauthenticated influence over the PM: intake denial or scope reduction via fabricated conflicts, prompt injection into the planning doc the whole chain reads, and poisoned registry state that persists across tasks.
**Fix:** Authenticate coordination messages (a shared secret carried in the brief, sourced from the machine-local peers file, or a gateway-level allowlist of peer addresses), have `record-peer` verify the claimed peer name against the authenticated source, record incoming peer text as quoted observation with a fixed preamble rather than as instructions, and require corroboration before a structured peer claim participates in conflict detection.
**Resolution:** *(filled by `Tails`)* fixed proportionately in `2cc5aff` and `8a0a237` (the finding's own Fix line was scoped beyond this round's MVP surface: authentication of the pre-existing A2A surface, a shared secret and a gateway allowlist change the deployment protocol, which is the operator's call, not a fix round's). What landed, matching the dispatch's recorded Fix direction: the registry's data model carries an explicit `verified` flag (`record_peer_activity`, default False for self-declared peer input, True only for exchanges this instance witnessed itself or operator-corroborated claims), `detect_conflicts` reports peer-source conflicts with that flag, the CLI prints a fixed preamble labelling unverified peer claims as recorded-for-awareness and never authoritative, and the robotnik.md intake protocol (step 4) directs that unverified peer claims are recorded and surfaced but narrowing or halting happens only on verified facts (a locally recorded claim) or the operator's call. A fabricated conflict can therefore no longer narrow or halt an intake on its own.

### Coordination activity is instructed into committed, public planning docs with no boundary named
**Severity:** medium
**Vector:** secrets (disclosure)
**Where:** `.opencode/agents/robotnik.md:114` with `AGENTS.md:482-484` (the section-15 protocol: "recording peer activity and conflicts into the planning doc's `## Status`")
**Attack:** No attacker needed; the protocol's own step is the path. The PM follows step 4 on a shared project and writes peer names, the peer's claims (task ids, project identifiers, function/scope paths), and potentially peer URLs (the peers file's entries are LAN addresses) into `## Status` of a planning doc. Planning docs are committed and pushed — this very doc is +615 lines on this branch — to the public repo.
**Impact:** Irreversible publication of facts this repo never published before: which peer instances exist, what other teams are working, and the function-path structure of shared projects that may themselves be private. A force-push does not un-publish; forks and caches keep it.
**Fix:** Name the boundary in step 4 and in AGENTS.md section 15: `## Status` carries the coordination outcome only (claimed, announced, queried, conflicts found or none, narrowed or halted), while peer names, URLs, and the peer's own project/path claims stay in the machine-local registry; the doc never quotes peer text verbatim.
**Resolution:** *(filled by `Tails`)* fixed in `8a0a237` (the AGENTS.md section-15 boundary sentences landed with `4337586`, which carried the file): robotnik.md intake step 4 and the section-15 protocol bullet both name the boundary — `## Status` carries a public-safe digest of the coordination outcome only (claimed, announced, queried, conflicts found or none, narrowed or halted), peer names, peer URLs and claim text stay in the machine-local registry, and the doc never quotes peer text. The planning template's `## Status` block is unchanged (it is state-independent by design). This is also the fix the Omochao stand-in's low data-minimization finding rides, as its own row records.

### Path-overlap normalization misses `./`-prefixed, absolute, and case-variant spellings, so identical locations never conflict
**Severity:** low
**Vector:** input-validation
**Where:** `team/coord/registry.py:175-189` (`_norm`, `_paths_overlap`, `_overlap`)
**Attack:** A peer (or a careless PM) records a claim with `--paths ./team/a2a`, or `/home/<user>/AI/projects/<repo>/team/a2a`, or `Team/A2A/` on a case-insensitive checkout, while the local claim reads `team/a2a/`. `_norm` strips only trailing slashes and `_paths_overlap` compares strings, so no overlap is found and both teams work the same tree concurrently — the exact collision the feature exists to prevent — with nothing recorded. This extends Shadow's whole-tree-path finding (a `.` or empty path never conflicts) to a second spelling class rather than duplicating it.
**Impact:** Silent coordination failure, not a system break.
**Fix:** Normalize at entry in both `claim` and `record_peer_activity` (strip a leading `./`, refuse absolute paths, compare case-folded or reject mixed-case spellings), or refuse paths that do not start with a known repo-relative shape.
**Resolution:** *(filled by `Tails`)* fixed in `2cc5aff`, merged with Shadow's whole-tree finding into one normalization function (`_norm`, module docstring records the rules): leading `./` stripped, comparison case-folded (chosen over rejecting mixed-case because a missed conflict is worse than a rare false positive on a case-sensitive checkout, stated in the docstring), absolute and `~`-relative paths refused at record time in both `claim` and `record_peer_activity`. Pinned by `test_leading_dot_slash_and_case_variants_still_conflict`, `test_absolute_and_home_paths_are_refused` and the CLI-level `test_coord_cli_refuses_absolute_paths`.

### The toggle's clean-tree check races its commit: `git commit -a` sweeps concurrent edits in, `git reset --hard` destroys them
**Severity:** low
**Vector:** authz (integrity race in an operator tool)
**Where:** `scripts/agent-toggle:206` (the clean check) → `:224` (the gate) → `:138` (the reset) / `:155` (`commit -a`)
**Attack:** No attacker; the window is the toggle's own run. The operator saves an edit to any tracked file while the toggle is executing (the gate subprocess takes seconds). If the gate is green, `git commit -a` stages and commits the edit under `chore(agents): disable <name>` — a message that does not describe it, carrying the operator's signature. If the gate is red, `git reset --hard HEAD` deletes the edit silently. The tree was verified clean only once, at the start.
**Impact:** Silent loss of uncommitted operator work, or unrelated content published inside a mislabelled signed commit.
**Fix:** After the gate, verify `git status --porcelain` lists exactly the toggle's own expected paths (the moved file pair, robotnik.md, AGENTS.md) and die without committing otherwise; on a red gate restore only those paths instead of a whole-tree `--hard`.
**Resolution:** *(filled by `Tails`)* fixed in `4337586`, riding the snapshot/restore work as predicted: right before the commit the porcelain status is re-checked and every line must name only the toggle's own paths (both sides of a rename included) or the toggle dies with nothing committed, the commit stages exactly those paths (never `-a`), and the restore (red gate or any other failure) touches only the files the toggle touched, with no `git reset --hard` anywhere. A concurrent edit anywhere else is neither committed nor destroyed; the one unclosable race is a concurrent edit to one of the toggle's own two files, recorded in the script's docstring.

**Verified clean, recorded so the next pass does not redo it.**
- The A2A server surface is unchanged by this branch: `git diff origin/main...HEAD -- team/a2a/` is empty; `parse_brief`, task addressing, and the `127.0.0.1` bind (`team/a2a/server.py:343`) are pre-existing, and only `tests/test_a2a.py`'s card count moved (11 → 12). Finding 1 above is what this change adds on top of that surface, not the surface itself.
- No path traversal and no shell or git injection in `scripts/agent-toggle`: the agent name is checked for exact membership in the fixed `KNOWN_ROSTER` tuple (`scripts/agent-toggle:162-163`, `team/roster/__init__.py:47-50`) before any path is built, so `../` spellings die there; every git and gate invocation is a list-argv `subprocess.run` with no shell (`:67-69`, `:133-134`); `--reason` travels as a single argv element after `-m` and cannot smuggle git options or shell metacharacters (`:155-156`).
- Symlink planting is blocked upstream by the same gate: an untracked symlink under `.opencode/agents/` appears in `git status --porcelain` and `tree_is_clean` refuses (`:72-73`, `:206-208`); a committed symlink means the repository is already hostile.
- The AGENTS.md chain rewrite is a fail-closed whole-string replace that refuses when the old chain is missing (`:117-128`), and the string is built from the fixed roster order, so the global replace cannot corrupt unrelated text.
- `omochao.md`'s frontmatter is token-identical to `charmy.md` and `omega.md` — same allows, `task: deny`, `question: deny`, `#low` model, `temperature: 0` — no permission widening, and the config gate enforces the worker shape in both directories (`tests/config_gate.py:110-148`).
- Registry writes are atomic and injection-safe: `json.dumps` serialization, tmp file plus `os.replace` (`team/coord/registry.py:80-91`), so peer-supplied text cannot escape the JSON value; the default registry path sits inside the already-gitignored `.runs/` (`.gitignore:40`), so no coordination state can be committed by accident.
- `TEAM_COORD_DIR`, `TEAM_COORD_PEERS` and `TEAM_COORD_NAME` follow the pre-existing `TEAM_DIR`/`TEAM_RUNS_DIR` convention and redirect only the calling process's own state; the toggle pins `TEAM_DIR=ROOT` for its gate run so an operator-exported value cannot misdirect it (`:132`); tests pin all of them to tmp paths (`tests/test_coord.py:33-38`). Nothing lets a non-operator process redirect where writes land without already controlling the session.
- No secret shapes in the branch diff: sweeps for token, key, password and private-key shapes match only pre-existing planning-doc prose and the pre-existing gitleaks canary (`.github/actions/gitleaks-action/run.sh:21`); the pre-task commit `3746a68` is three agent-doc files of #cve-automation prose and carries no secret.
- No CVE is involved in this change, so no #cve-automation query is owed: the channel rule fires on CVE work, and neither the plan nor the implementation names a CVE id.

VERDICT: FAIL two medium findings (unauthenticated peer input into the PM's decision loop and the planning doc; coordination activity instructed into committed public planning docs with no boundary), plus two low findings, all recorded above

**Re-run pass (Omega, 2026-12-08, WI-9F fix round at branch tip `430ed7b`, read-only on code).** Every
prior finding above was re-verified against the current code with this session's own tool output, not
against the fix-round report or the Resolution lines. The originals stand as written; this block
records the verified state and the fix round's own new findings.

- **Unverified peer claims (medium, authz): verified resolved as scoped.** The data model carries
  the `verified` flag with a False default (`team/coord/registry.py:189`, `:213`), every peer-source
  conflict carries it out of `detect_conflicts` (`:310`), and the full production caller inventory
  this session (rg over the whole tree) is `scripts/coord`'s `cmd_record_peer`, which never passes
  `verified` so a CLI-recorded peer claim always lands False, and `team/coord/__init__.py`'s
  `_exchange`, whose `verified=True` entries are this instance's own sends carrying no
  project/paths, so they never participate in conflict detection at all (`registry.py:297` requires
  paths). No path marks peer claim data verified without local witnessing or operator
  corroboration; the corroborated route being library-only is Shadow's re-run nit, not duplicated
  here. The intake protocol narrows or halts on verified facts or the operator's call only, in both
  places it lives (`robotnik.md:122-127`, AGENTS.md section 15 at `:493-501`), and the CLI labels
  unverified peer claims in the record-peer output (`scripts/coord:119-121`, `:130-133`). Pinned by
  `test_peer_claims_default_unverified_and_carry_the_flag` and
  `test_coord_cli_record_peer_reports_real_conflicts_not_itself`. The deferred-authentication
  characterization is honest: `git diff origin/main...HEAD -- team/a2a/ team/gateway/` is empty this
  session, so the unauthenticated surface including the `127.0.0.1` bind
  (`team/a2a/server.py:325`, `:343`) predates this change and its authentication is genuinely a
  deployment-protocol decision, not a fix a code round could land. One residual on the claim
  subcommand is new finding N1 below.
- **Public/internal boundary (medium, disclosure): verified resolved.** `robotnik.md:115-119`
  directs a public-safe digest into `## Status` only, with peer names, peer URLs and claim text kept
  in the machine-local registry and out of committed docs; AGENTS.md section 15 (`:485-490`) carries
  the same boundary with the publication-is-irreversible rationale. The machine-local side holds:
  the registry default sits inside the gitignored `.runs/` (`.gitignore:40`), the rendered peers
  file lives outside the repository, and the committed template carries only commented
  private-range example entries (read this session). The commit attribution in the Resolution
  matches the history: `8a0a237` carries only `robotnik.md` and `4337586` carries AGENTS.md
  (`git show --stat`, both this session). This is also the fix the Omochao stand-in's
  data-minimization row rides, as that section's re-run records.
- **Path normalization (low, input-validation): verified resolved for the spellings it names.**
  `_norm` strips one leading `./` and casefolds (`registry.py:234-241`), `_validate_paths` refuses
  absolute and `~`-prefixed paths at record time in both `claim` and `record_peer_activity`
  (`:126-131`, `:141`, `:205-206`), pinned by `test_leading_dot_slash_and_case_variants_still_conflict`,
  `test_absolute_and_home_paths_are_refused` and `test_coord_cli_refuses_absolute_paths`.
  Interior-component spellings still escape and are new finding N2 below, a different input set
  from Shadow's `..` nit.
- **Toggle race (low, integrity): verified resolved.** The pre-commit porcelain re-check
  (`scripts/agent-toggle:184-200`, called at `:360`) dies the toggle unless every line names only
  the toggle's own paths; the commit stages exactly the on-disk touched paths with `git add --`
  and never `-a` (`:225-230`); the restore is a snapshot of the two edited files, a plain
  `git reset`, a move of the agent file back, and empty-parking-dir cleanup (`:235-267`), and
  `git reset --hard` appears nowhere as a command (rg over `scripts/` and `tests/` matched only
  docstrings and a test comment). Pinned by `test_toggle_rollback_restores_the_tree`. One
  index-level residual is new finding N3 below.

All four Resolution lines are accurate as written for what they name; none overstates. The one
incompleteness, not an overstatement: Security 1's Resolution describes the unverified labelling
in the record-peer output, and the claim subcommand's own output drops the label, recorded as N1
below rather than read back into the Resolution.

New findings from the fix round's own code, severity order.

### `scripts/coord claim` prints peer conflicts without the verified label and directs the PM to act on them
**Severity:** low
**Vector:** authz
**Where:** `scripts/coord:66-76` against `team/coord/registry.py:304-311` and `.opencode/agents/robotnik.md:112-127`
**Attack:** A prior intake recorded a fabricated peer claim (unverified input, the exact scenario of the first pass's medium finding). At the next intake the PM runs `scripts/coord claim`, the first step-4 command; `cmd_claim`'s conflict loop drops the `verified` key that `detect_conflicts` puts in every peer-source conflict, prints `conflict with peer <name> (same project, overlapping paths: ...)` with no label, and then unconditionally prints `conflicts recorded above: narrow the claim or halt the intake (AGENTS.md section 15)`. A PM that follows the printed directive rather than the section-15 rule narrows or halts on an unverified peer claim, the exact influence the verified-flag fix exists to block.
**Impact:** The proportionate fix for the unauthenticated-peer-input finding is bypassable at the claim subcommand's output layer: the data model and the record-peer subcommand label unverified conflicts, but the subcommand the PM runs first prints the same conflicts unlabeled with an imperative to act.
**Fix:** Print the same `(verified)` / `(unverified peer claim)` suffix `cmd_record_peer` prints (`scripts/coord:130-133`), and qualify the closing line to act only on a verified conflict.
**Resolution:** *(filled by `Tails`)*

### Interior `./` and `//` spellings still escape the normalization and conflict with nothing
**Severity:** low
**Vector:** input-validation
**Where:** `team/coord/registry.py:227-250` (`_norm`, `_paths_overlap`)
**Attack:** Record a claim with `--paths team/./a2a` (or `team//a2a`, or `././team/a2a`, since only one leading `./` is stripped). `_norm` strips exactly one leading `./` and casefolds but never collapses an interior `.` component or a doubled slash, so `team/./a2a` and `team/a2a` neither compare equal nor prefix-contain each other in `_paths_overlap`, and `detect_conflicts` reports nothing while both sides mean the same directory. Traced this session from the two functions; the pinned tests cover the leading `./`, whole-tree and case spellings, not these.
**Impact:** The same silent coordination failure as the first pass's normalization finding on rarer spellings: a locally recorded claim, the verified fact the protocol does narrow and halt on, misses a real conflict. Same family as Shadow's re-run nit on `..`-rooted spellings, a different input set; fixing both in one normalization pass would close the class.
**Fix:** Collapse interior `.` components and repeated slashes inside `_norm`, and pin it alongside `test_leading_dot_slash_and_case_variants_still_conflict`.
**Resolution:** *(filled by `Tails`)*

### The failure-path `git reset` also unstages a concurrently staged operator edit
**Severity:** nit
**Vector:** authz (integrity race in an operator tool, the same class the first pass's toggle-race finding closed)
**Where:** `scripts/agent-toggle:245` with the docstring claim at `:243`
**Attack:** No attacker; the window is the toggle's own run. The tree was clean when the toggle began; mid-run the operator stages an edit to an unrelated file; the toggle then fails (red gate or failed commit) and the restore runs a bare `git reset`, which resets the whole index and unstages the operator's edit along with the toggle's own staged rename. File contents are preserved everywhere (the snapshot restore never touches files outside its two), so no work is lost; only the staged state is, and the docstring's "only unstages what this toggle staged" leans on the once-at-start clean check this fix round itself showed is not a live guarantee.
**Impact:** An operator finds a mid-run `git add` silently unstaged. `verify_touched_only` dies on such a staged path before any commit, so no mislabelled commit can result; the exposure is the failure path only.
**Fix:** `git reset -- <the toggle's own staged paths>`, path-scoped the same way the commit's staging already is, so the rollback leaves the index of unrelated files untouched too.
**Resolution:** *(filled by `Tails`)*

VERDICT: PASS all four prior findings verified resolved in the code at `430ed7b`, every Resolution line accurate for what it names; three new findings (two low, one nit), none above low

---

## Compliance (Omochao)

*Owner: `Omochao`. In the review chain after `Omega`, before `Big`, while enabled. Every task passes through this gate:
the change is assessed against the compliance frameworks the task names (PCI DSS, HIPAA, SOC 2,
GDPR, and whichever others apply), findings are recorded here with the control cited, and the
verdict is fail-closed like every other review stage. A disabled compliance agent (operator
disable) leaves this section as template placeholder and waives its gate condition.*

**Stand-in mapping (recorded per `## Plan` WI-9 and `## Status`).** This first compliance pass
was performed by `Omega` (the security reviewer) standing in for `Omochao`: this change is the
one that introduces the compliance agent, so it cannot review its own introduction, and the
plan names that introduction as Omochao's own first case. The two roles' boundaries were kept
(`## Security` holds the attack-surface findings; this section holds the compliance assessment),
and the one overlap is recorded once in each section with the other named, per Omochao's
boundary rule.

**Frameworks in scope:** none named by the task. `## Status` and `## Plan` name the frameworks
Omochao covers as the agent's remit (PCI DSS, HIPAA, SOC 2, GDPR, ISO 27001), not as frameworks
governing this change, so each is assessed for applicability below rather than asserted.

**Applicability, assessed honestly.** PCI DSS: no cardholder data environment exists in or is
created by this change (inventory below); not applicable. HIPAA: no protected health
information anywhere in the change; not applicable. SOC 2: the repository processes no customer
data and this change adds machine-local coordination state and agent configuration only; the
security-relevant observations are recorded in `## Security` per the boundary rule; not
applicable as a control scope. GDPR: no personal data is processed (inventory below); not
applicable. ISO 27001: no certified scope names this repository; not applicable. The change is
a python/bash agent-team configuration change; no application data flows.

**Findings**

| Framework | Control | Where | Gap | Severity | Status |
|---|---|---|---|---|---|
| none named (Omochao's standing general obligations, `.opencode/agents/omochao.md:53-55`: storage and publication) | data minimization on publication | `.opencode/agents/robotnik.md:114` with `AGENTS.md:482-484` | the intake protocol directs machine-local coordination facts (peer names, the peer's project and path claims) into `## Status` of committed, public planning docs with no public/internal boundary named, so internal project identifiers and multi-team structure can be published without a classification check | low | open — the fix rides `## Security` finding 2 (same boundary) |

**Data inventory** (verified from the code in this checkout, not from the implementation report):

- **Registry** (`<TEAM_DIR>/.runs/coordination/registry.json`, machine-local, inside the
  gitignored `.runs/`, overridable with `TEAM_COORD_DIR`): own claims carry task id, project
  name, function/scope path strings, state, and UTC ISO timestamps (`team/coord/registry.py:102-109`);
  peer activity carries peer name, event, free-text summary, reachable flag, UTC timestamp, an
  optional A2A task id, and optional project/paths (`:157-169`).
- **Peers file** (machine-local `~/.config/team-chaotix/coordination/peers.yaml`, outside the
  repository, overridable with `TEAM_COORD_PEERS`): peer names plus A2A base URLs
  (`team/coord/peers.py:33-40`). The in-repo template carries only commented example entries
  with example private-range IPs; it is never the rendered file.
- **A2A exchange briefs**: the announce brief carries this instance's name, the task id, the
  project name, and the function paths (`team/coord/__init__.py:87-90`); the query brief carries
  the instance name (`:101-102`). Both ride the pre-existing, unauthenticated JSON-RPC surface.
- **CLI output** (`scripts/coord`): claim details, conflict lists, peer names and summaries, and
  unreachable-reason exception text; printed to the invoking terminal only.
- **Committed files added by the change**: the template, agent prompts, code, tests, and this
  planning doc. No coordination state and no machine-local data is committed by any code path
  (the registry default is gitignored, the rendered peers file lives outside the repo, and the
  tests pin both to tmp paths, `tests/test_coord.py:33-38`).
- **Personal, cardholder, or health data: none.** Verified by enumerating every field the new
  code writes (the four groups above are the complete set) and sweeping the branch diff for
  credential and personal-data shapes, which matched only pre-existing planning-doc prose and a
  pre-existing gitleaks canary. Every value is a machine, task, project, or agent identifier
  plus machine timestamps; nothing identifies a natural person, and no account, card, or health
  data exists anywhere in the change.

**Discrepancy noted, not assessed:** the brief context described this repository as Apache-2.0;
the LICENSE at HEAD in this checkout reads MIT, Copyright (c) 2026 Howard. The licence verdict is
Charmy's; the verified fact is recorded here because the compliance pass was handed the wrong
premise.

**Verdict:** findings *(fail-closed)* — one low finding, open, whose fix is the same boundary fix
as `## Security` finding 2; no in-scope framework control is violated, and the data inventory is
verified clean of personal, cardholder, and health data

VERDICT: FAIL one low finding (publication boundary for coordination data), resolved by the same fix as Omega's disclosure finding in `## Security`

**Re-run pass (Omega standing in for `Omochao`, 2026-12-08, WI-9F fix round at branch tip `430ed7b`,
read-only on code).** Same stand-in mapping as the first pass; every claim below was re-verified
against the current code in this session, not carried over from the fix-round report.

**Data-minimization row: resolved, verified landed.** The boundary the row names is in force in
both places the protocol lives: `robotnik.md:115-119` (intake step 4 directs a public-safe digest
into `## Status` only, with peer names, peer URLs and claim text kept in the machine-local registry)
and AGENTS.md section 15 at `:485-490` (the same boundary, with the publication-is-irreversible
rationale). The machine-local side holds mechanically: the registry default sits inside the
gitignored `.runs/` (`.gitignore:40`), the rendered peers file lives outside the repository
(`team/coord/peers.py:33-40`), and the committed template carries only commented private-range
example entries. The row's own note that it rides `## Security` finding 2 holds: both landed in
`8a0a237` and `4337586` as that section's re-run verified against the commit stats.

**Data inventory, re-stated from the current diff (verified, not assumed).** The complete set of
values the change's code writes, enumerated this session:

- **Registry** (machine-local, inside gitignored `.runs/`, `TEAM_COORD_DIR`-overridable): own
  claims carry task id, project, function path strings, state, and UTC timestamps
  (`team/coord/registry.py:143-150`); peer activity carries peer name, event, free-text summary,
  reachable flag, the `verified` flag (the one field added since the first inventory; a boolean
  trust marker, not personal data), UTC timestamp, and optional task id, project, paths (`:208-221`).
- **Peers file** (machine-local, outside the repository, `TEAM_COORD_PEERS`-overridable): peer names
  plus A2A base URLs (`team/coord/peers.py:43-67`).
- **A2A exchange briefs**: the announce brief carries this instance's name, the task id, the
  project, and the function paths (`team/coord/__init__.py:99-102`); the query brief carries the
  instance name (`:113-114`). Both ride the pre-existing JSON-RPC surface, unchanged by this branch
  (empty diff over `team/a2a/` and `team/gateway/`, this session).
- **CLI output** (`scripts/coord`): claim details, conflict lists, peer names and summaries, and
  unreachable-reason exception text, printed to the invoking terminal only.
- **Committed files added by the change**: the template, agent prompts, code, tests, and this
  planning doc; no coordination state and no machine-local data is committed by any code path. The
  new `tests/test_cli.py` tmp clone copies committed objects only (`git clone --no-local`), so
  machine-local state outside the repo or under `.runs/` is not cloned or exposed, and GPG signing
  is disabled inside the clone only via clone-scoped `git config` (`tests/test_cli.py:101-119`),
  never globally and never on the real checkout, verified in the code this session.

**Personal, cardholder, or health data: still none.** Re-verified two ways: `gitleaks detect` over
the whole 25-commit branch range (240 KB) found no leaks, and targeted sweeps for cardholder, PHI,
personal-data and email shapes over every new file matched only the compliance agent's own role
prose (framework descriptions in `.opencode/agents/omochao.md`). Every value is a machine, task,
project, or agent identifier plus machine timestamps; nothing identifies a natural person.

**Frameworks: still none named by the task, still not applicable.** PCI DSS (no cardholder data
environment, per the inventory above), HIPAA (no protected health information), SOC 2 (no customer
data; machine-local coordination state and agent configuration only), GDPR (no personal data), ISO
27001 (no certified scope names this repository). The change remains a python/bash agent-team
configuration change with no application data flows.

**New compliance findings from the fix round: none.** The security re-run's three new findings
(the claim-output labelling gap, the interior path spellings, the rollback unstaging) carry no
compliance dimension beyond what `## Security` records: no regulated-data class is implicated, and
the publication boundary this section's row rides is the one that landed.

VERDICT: PASS the one open finding (publication boundary) is verified resolved in the code at `430ed7b`; the data inventory is re-stated and still clean of personal, cardholder, and health data; no in-scope framework control is violated; no new compliance finding

---

## License (Charmy)

*Owner: `Charmy`. Fourth in the review chain (last). Every licence is verified at the upstream
source repository and the ref used, never from a copy in this repo. Runs the machine gate; the
gate is evidence, and this section records it. Never grants or refuses an exception.*

*Pass of 2026-12-08, one pass, read-only on code. Every fact below was re-verified against this
checkout with tool output from this session (sequential-reviews rule); the security and compliance
passes' claims were treated as context, not evidence.*

**Project license:** MIT — appropriate. Root `LICENSE` at HEAD reads MIT, `Copyright (c) 2026
Howard` (read this session); `git log --follow -- LICENSE` shows exactly one commit, the initial
commit `a1b665f`, so the root licence has never changed; `git diff origin/main...HEAD -- LICENSE
team/licenses/` is empty, so the change under review alters none of the licence state. MIT is on
the house policy's approved code list (`team/licenses/policy.yaml`, `approved.code`, "The
default."), so an MIT root is an approved outcome for team-originated code, not an exception.

**Imported code**

| Component | Source (repo @ ref) | License (verified at) | Obligations met | Status |
|---|---|---|---|---|
| none — see note | — | — | — | pass |

No third-party code is imported by the change. `git diff origin/main...HEAD --
team/requirements.txt` is empty, so no dependency changed. Every import in the new python
(`team/roster/__init__.py`, `team/coord/__init__.py`, `team/coord/registry.py`,
`team/coord/peers.py`, `tests/test_toggle.py`, `tests/test_coord.py`) is stdlib, PyYAML, pytest
(tests only), or this repo's own modules, enumerated by rg this session. No new file carries a
foreign licence header or attribution obligation: a repo-wide sweep for licence-identifier strings
matched only pre-existing test fixtures and planning-doc prose, none of them in a file added by
this branch. No copied-in code was found; the new files' docstrings and comments reference this
repo's own paths and this TASK-0042 doc, with no upstream markers.

**Machine gate:** `PATH=/var/folders/wy/sq1d76dx3zn4lmx3vkxt8hym0000gn/T/opencode/team-chaotix-venv/bin:$PATH
scripts/licence-check; echo "exit=$?"` (exit 0 `PASS` · 6 `POLICY_EXCEPTION` · 7 `BLOCK` ·
8 `HARD_STOP`)

**Outcome:** not readable in this pass. The command above was refused by the dispatching harness's
bash policy before the scanner could run, as were two further invocation forms tried this session
(bare `scripts/licence-check`, and `python3 team/licenses/core.py .`); no allow pattern in this
role's command rules reaches the scanner or a python interpreter, so no invocation form exists and
no exit code was produced. Corroborating context, not this pass's evidence: CI runs the identical
scanner on pull requests touching `team/**` or `scripts/**` (`.github/workflows/licence-check.yml`
via `.github/actions/licence-gate/run.sh`), which this branch does, and `tests/selftest.sh:96-100`
runs the gate in every selftest and fails on any non-zero exit. A static reading of the scanner
(`team/licenses/core.py`) and policy this session says the repo's declarations (an approved MIT
root; MIT test-fixture strings) produce `PASS`, but a reading is not a run, and this section does
not assert a gate outcome it did not observe.

**Declarations**

| File / component | Declared | Verified at (upstream @ ref) |
|---|---|---|
| `LICENSE` (root) | MIT, `Copyright (c) 2026 Howard` | this repo, read at HEAD; unchanged since initial commit `a1b665f` (`git log --follow`) |
| `README.md` | nothing: no project-licence statement anywhere in the file | this repo, swept this session |
| `pyproject.toml` / `setup.cfg` / `package.json` / `Cargo.toml` / `NOTICE` / `COPYING` | do not exist at the root | glob this session: none |
| `tests/test_licence.py:53` and `:110` | MIT and GPL-3.0-only strings inside Python string-literal test fixtures | this repo, read this session; test data, not declarations (first recorded by TASK-0041, re-verified) |

**Findings**

1. **The machine gate could not be run, so no gate outcome can be recorded.** Every invocation form
   of `scripts/licence-check` is denied to this role by the dispatching harness's bash policy
   (three forms tried this session, all refused by the default rule before execution). This is a
   harness permission gap, not a property of the repository under review; nothing in the repo
   blocks a `PASS`. What would settle it: the operator grants this role an allow rule for the
   scanner invocation, or runs the gate himself, and a follow-up licence pass records the exit
   code. Until a run is readable, the DoD licence box (gate outcome `PASS` or a recorded
   `POLICY_EXCEPTION`) is unmet, and that is the reason this verdict is findings.
2. **Stale Apache-2.0 prose against an MIT root** *(nit; resolves the flag the security and
   compliance passes raised)*. The true state: the root licence is MIT and always has been
   (single-commit history above), and the house policy approves MIT roots, so there is no licence
   violation and no exception. The stale prose: `tests/selftest.sh:97` comments "The repo itself
   must pass its own gate (Apache-2.0 root)" and `team/licenses/policy.yaml:36` says in its
   Apache-2.0 note "Team Chaotix itself is Apache-2.0". Both are wrong about this repo and both
   are pre-existing: this branch's diff touches neither (the selftest diff here is only the
   YAML-template loop). Neither affects the gate's verdict, because the gate reads the LICENSE
   text, not the prose. Worth correcting in a follow-up so the next pass is not handed the same
   wrong premise this one was.

**Exceptions recorded:** none. No avoid-list licence appears in the change or in the repo's
declarations, and no copyleft mix exists (the root is permissive MIT).

**Verdict:** findings *(fail-closed)* — the machine gate could not be read this pass (finding 1),
so no gate outcome is recorded, even though every substantive check is clean: the project licence
is MIT and approved, unchanged and untouched by the change, and the change imports no third-party
code. The substance points at `PASS`; the evidence rule forbids recording it without a run.

VERDICT: FAIL one finding (the machine gate is not runnable by this role in this harness; all substantive checks clean, so the resolution is an execution route rather than a code fix)

**Re-run pass (Charmy, 2026-12-08, fix round landed, branch tip `1dac8d5`, read-only on code).**
Every fact below was re-verified against this checkout with this session's own tool output
(sequential-reviews rule); the fix-round report, the other re-runs' entries and the doc's
self-description were context, not evidence. The originals above stand as written.

- **Finding 2 (stale Apache-2.0 prose): verified resolved in `f902ed7`, prose only.** The commit
  changes exactly two hunks, read this session via `git show f902ed7`: `tests/selftest.sh:97`
  now reads "The repo itself must pass its own gate (MIT root)" (was "Apache-2.0 root"), and
  `team/licenses/policy.yaml:32-36` now reads "This repo's own root licence is MIT (the default
  above), not Apache-2.0" (was "Team Chaotix itself is Apache-2.0"). No scanner semantics
  changed in that commit: the selftest's gate invocation
  (`scripts/licence-check > /dev/null || fail "licence-check on this repo"`) is byte-identical
  across the hunk, and the policy hunk rewords only the `when:` prose under the approved
  Apache-2.0 entry, a field `team/licenses/core.py`'s `evaluate` never reads (it consumes `spdx`
  ids from `approved.code`, `spdx`/`severity` from `avoid` and `hard_stop_licences`, verified
  by reading the scanner this session; the scanner itself is untouched by the commit). The
  whole-branch licence-path diff agrees: `git diff origin/main...HEAD -- LICENSE team/licenses/`
  is empty except that one `f902ed7` hunk inside `policy.yaml`; the root `LICENSE` is not in the
  diff at all.
- **Finding 1 (the gate is not runnable by this role): the limitation stands, and the machine
  gate has now run on the current tip.** This role's command policy still denies every
  invocation form of `scripts/licence-check` (its allow list, read this session, reaches no
  script execution and no interpreter; the default-deny posture was live again this session),
  so the harness gap is unchanged and was never a code fix. The section's fail-closed clause
  ("a gate run that cannot be read is FAIL") no longer fires, because a gate run on the
  current tip can be read: recorded with command and exit code in `## Test Results` by Big, a
  commit-form agent of this same chain. Verified this session that the run covers the current
  tip: `git diff e505dfa..1dac8d5` is planning-doc-only (12 insertions in this file), so the
  code the gate ran on at tip `e505dfa` is exactly the code at branch tip `1dac8d5`. My own
  static reading of the gate corroborates the recorded outcome: `core.py` classifies the root
  LICENSE (standard MIT text, "MIT License" head, `Copyright (c) 2026 Howard`, read this
  session) as a MIT `repo_license` finding, MIT sits on `approved.code` ("The default."), and
  the branch adds no SPDX header, package declaration or avoid-list licence anywhere, so the
  gate's `PASS` is consistent with what the scanner accepts.

**Machine gate:** PASS, exit 0, twice-recorded. Inside the re-run selftest at tip `e505dfa`
(`PATH=<venv> bash tests/selftest.sh`, exit 0, `SELFTEST: 103 checks passed`, licence-gate leg
line `selftest: licence-check OK`), and directly in the first pass
(`licence-check: /Users/hvanderwal/Documents/projects/team-chaotix (PASS)`, exit 0). Evidence
source: `## Test Results` (both entries, read this session); this role still cannot execute
the scanner itself, which finding 1 records as a harness limitation, discharged here by the
readable same-tip run rather than by a code change.

**Substantive checks, re-verified on the full diff (`git diff origin/main...HEAD`, this
session):** the project's own licence is MIT and appropriate — root `LICENSE` read at HEAD,
`git log --follow -- LICENSE` shows exactly one commit (the initial commit `a1b665f`), so it
has never changed and the branch does not touch it; `README.md` still carries no
project-licence statement anywhere (rg this session: role and behaviour prose only) and is
untouched by the branch (absent from the diff stat), so nothing contradicts the MIT root; no
root `pyproject.toml`, `setup.cfg`, `package.json`, `Cargo.toml`, `NOTICE` or `COPYING` exists
(glob this session). No third-party code is imported: `git diff origin/main...HEAD --
team/requirements.txt` is empty, every import in the new python (`team/roster/`, `team/coord/`,
both new CLIs, the three new test files, enumerated by rg this session) is stdlib, PyYAML,
pytest (tests only) or this repo's own modules, and an rg sweep of every new file for SPDX
headers, foreign copyright lines and foreign licence text matched nothing. The new code is
original. No `tests/test_licence.py` fixture strings changed (that file is absent from the
branch diff), so the pre-existing test-data MIT/GPL-3.0 strings stand as first recorded.

**Exceptions recorded:** none, unchanged. No avoid-list licence appears in the change or in
the repo's declarations, and no copyleft mix exists (the root is permissive MIT).

**Verdict:** pass *(fail-closed discharged)* — both first-pass findings are resolved or
discharged (finding 2 fixed prose-only in `f902ed7`; finding 1's execution gap supplied by the
twice-recorded same-tip gate run, with this session's independent verification that the code
at `e505dfa` and `1dac8d5` is identical and that the gate's own scanner and policy produce
that outcome on this tree), the machine-gate outcome is PASS with its evidence source named
per the DoD box, and every substantive check is clean: MIT root approved and untouched,
README consistent, no third-party imports.

VERDICT: PASS both first-pass findings resolved (the stale Apache-2.0 prose fixed in `f902ed7`, prose only, scanner untouched; the machine-gate execution gap discharged by the same-tip run recorded in `## Test Results`), gate outcome PASS recorded per the DoD box; no new finding

---

## Test Results

*Owner: `Big`. Verdicts, never raw log dumps.*

**Workflow run:**

| Check | What it exercises | Result | Notes |
|---|---|---|---|
| compile | bash and python syntax over every changed script and module (selftest syntax leg) | PASS | `selftest: bash + python syntax OK` |
| linter | shellcheck at `-S warning` over scripts and workflows (selftest leg) | PASS | `selftest: shellcheck OK`. shellcheck is present on this machine (`/opt/homebrew/bin/shellcheck`), so the leg ran and passed; the brief's expectation of an absent-shellcheck skip was stale and is corrected here |
| unit tests | pytest over `tests/` (six files) | PASS | 52 passed, 0 failed, 0 skipped. Per file: `test_toggle.py` 8, `test_coord.py` 15, `test_cycle.py` 7, `test_a2a.py` 7, `test_licence.py` 9, `test_portless.py` 6; `--co -q` collection counts equal the pass counts file by file, so nothing was collected and then dropped |
| integration tests | cycle runs end to end with a fake runner (clean, fix-recover, halt, checkpoint resume, disabled reviewer), A2A server live on ephemeral ports (card, task round trip), coordination against an in-process fake peer, config gate as a subprocess on tmp case trees | PASS | the same 52 tests; no model call and no real peer anywhere, matching the plan's validation scope (live multi-instance behaviour is the operator's later deployment) |
| Sparky tests | Rocky Linux UI | NOT RUN | not applicable. The change is host python and bash with no OS-specific behaviour and no UI, per this doc's own environment block; no Rocky VM was provisioned for this pass and none was owed |
| config gate (the DoD box this section verifies) | derived roster, allows, chain, template, A2A statics, on the real tree and on disabled-agent case trees | PASS | real tree `config-gate: derived roster OK (12 enabled, 0 disabled)` plus four more OK lines inside the selftest; the with-a-disabled-agent path is exercised by `tests/test_toggle.py::test_disabled_worker_passes`, `::test_disabled_reviewer_passes_with_chain_rewrite`, `::test_omochao_disable_simulation` (gate green and the cycle omits `review_omochao`) and `tests/test_cycle.py::test_disabled_reviewer_is_absent_from_the_cycle`, all in tmp `TEAM_DIR` trees, real tree untouched |
| licence gate (selftest leg) | `scripts/licence-check` on this repo | PASS | exact selftest line seen this session: `selftest: licence-check OK`. Run directly as well: `licence-check: /Users/hvanderwal/Documents/projects/team-chaotix (PASS)`, exit 0. This is the machine-gate outcome `## License (Charmy)` could not read under its own role's command rules |

**Checks requested vs run:** the request was the full selftest (all its legs: syntax, shellcheck, yaml, json, no-turn-caps, config gate, pytest, licence gate, gateway selftest) plus the three suite areas (per-file pytest with collection counts, the licence gate leg, the disabled-agent coverage check). All of it executed except one selftest leg: the gateway selftest was **SKIPPED by the suite itself** on this machine, because the binary is not at the selftest's default path (`/usr/local/bin/agentgateway`, `tests/selftest.sh:105`); it is named here as skipped, not passed. A binary does exist at `/Users/hvanderwal/bin/agentgateway` (agentgateway 1.5.0, Mach-O arm64), so I ran that leg out of band with `AGENTGATEWAY_BIN` pointed at it; it FAILED, recorded under verdict item 2 below. Nothing requested was silently dropped. The canonical run's own line, re-measured this session from the repo root with the venv PATH: `SELFTEST: 82 checks passed`, exit 0 (baseline 55/28 before the change, 65/37 after D1, 82/52 after D2, 82/52 now; growth only, the CI min-count assertion of 40 stays satisfied).

**Verdict:** PASS on every check this box owns, against the twelve-enabled tree this branch lands. Selftest 82 checks, exit 0; pytest 52 of 52 with the per-file reconciliation above; licence gate green twice (selftest leg and a direct run, exit 0, `PASS`); config gate green on the real tree and on every disabled-agent simulation the suite builds. All numbers in this section were re-measured from my own runs this session, not taken from the D1/D2 records.

Two FAIL-shaped observations are recorded, neither a failure of a check I ran against this branch's diff:

1. **A committed disable turns selftest red at the pytest layer. Confirmed empirically this session, not only from Shadow's report.** I built a tmp `TEAM_DIR` tree with `omochao` parked in `.opencode/agents.disabled/` (11 enabled) and ran `tests/test_a2a.py -k card` against it: `test_agent_card_matches_roster_files` FAILED at its hardcoded `assert len(skill_ids) == 12` (`tests/test_a2a.py:72`), and `tests/test_cycle.py:78-83` pins the full five-reviewer stage history the same way against the real tree (conftest points `TEAM_DIR` at this checkout). This is Shadow's recorded blocker in `## Review` with its Resolution line unfilled, a code bug in this branch's own test files, and it goes to `Tails`. Impact on the box this section verifies: the DoD's "config gate with and without a disabled agent" is machine-verified in simulation only (the four tests named in the table); a real `scripts/agent-toggle disable` commit would fail the pre-push selftest, so DoD box 4 is not met end to end until that blocker clears.

2. **The gateway selftest leg, skipped by the suite on this machine, fails when actually exercised.** With `AGENTGATEWAY_BIN=/Users/hvanderwal/bin/agentgateway bash team/gateway/gateway.sh selftest`: exit 1, `Error: gateways.default: unknown field 'bindAddress' at line 1 column 63` (the template carries `bindAddress` at `team/gateway/agentgateway.yaml.template:19,22`; agentgateway 1.5.0 rejects it, so the LLM endpoint never comes up and the A2A probe gets no adapter answer). `git diff origin/main...HEAD -- team/gateway/` is empty, so the template is unchanged by this branch and the mismatch is pre-existing version drift between the committed template and the binary on this machine, plus a selftest default path that does not match where this machine's binary lives. A harness and environment finding that stays with `Big` for routing as a follow-up task; it does not block this change.

Machine-verified and human: every row in the table above is machine-verified from runs in this session. The human checks the plan names (the operator reading the README coordination and toggle sections, and live multi-instance behaviour once a second instance is deployed) are not rows in this table and remain with the operator, as `## Plan`'s validation block already records.

**Re-run block (WI-9F fix round re-verified at tip `e505dfa`, 2026-12-08, `Big` stand-in; code state `e05feab` with planning-doc commits after; every number below re-measured from my own runs this session, none copied from the fix round's or the reviewers' entries):**

- Full selftest at the tip, `PATH=<venv> bash tests/selftest.sh` from the repo root: exit 0, `SELFTEST: 103 checks passed`, `pytest OK (73 tests)` inside it. Legs green: syntax, shellcheck, yaml, json, no-turn-caps, config gate (`config-gate: derived roster OK (12 enabled, 0 disabled)` plus four more OK lines), pytest, licence gate. Baseline row: 82/52 at the end of D2, 103/73 after the fix round, 103/73 now; growth only, the CI min-count assertion of 40 stays satisfied.
- One selftest leg skipped by the suite itself, named here as skipped, not passed: the gateway selftest, exact line `selftest: agentgateway binary absent, gateway selftest skipped` (binary absent at the selftest default path `/usr/local/bin/agentgateway`, `tests/selftest.sh:105`). Pre-existing on this machine and unchanged in relevance: `git diff origin/main...HEAD -- team/gateway/` is empty and no commit on this branch touches `team/gateway/`, so the fix round (aafffc3, 2cc5aff, 4337586, 8a0a237, f902ed7, e05feab) added nothing that makes the out-of-band binary mismatch (first-pass observation 2, the pre-existing follow-up) newly relevant. That follow-up was not re-run on this pass; nothing else was.
- Licence-gate leg in this session's same-tip selftest output, exact line: `selftest: licence-check OK`. This is the fresh machine-gate evidence at tip `e505dfa` for the consolidated `## License (Charmy)` re-run entry that cites it.
- Per-file pytest reconciliation at the tip, `-q` run counts and `--co -q` collection counts, both from this session: `test_toggle.py` 8/8, `test_coord.py` 20/20, `test_cycle.py` 9/9, `test_a2a.py` 8/8, `test_licence.py` 9/9, `test_portless.py` 6/6, `test_cli.py` 13/13. `test_cli.py` is the fix round's new CLI subprocess suite (`scripts/coord` on tmp `TEAM_COORD_DIR`/`TEAM_COORD_PEERS`, `scripts/agent-toggle` in a tmp `git clone --no-local`). Sum 8+20+9+8+9+6+13 = 73; an independent whole-suite run prints `73 passed`. Every collection count equals its pass count file by file, so nothing was collected and then dropped.
- First-pass observation 1 (a committed disable turning the suite red) resolved empirically, not only from the fix round's own record: a fresh tmp `TEAM_DIR` tree with omochao parked in `.opencode/agents.disabled/` (11 enabled) ran `pytest tests/test_a2a.py -k card` → `2 passed, 6 deselected` (the first pass had this scenario FAIL at the hardcoded `assert len(skill_ids) == 12`; the count is now derived from the enabled roster, `tests/test_a2a.py:79`), and the same tree ran `pytest tests/test_cycle.py` → `9 passed` (the stage history is now derived, `expected_history()` at `tests/test_cycle.py:38`). One non-reviewer parked for the all-stage filtering, vector, same method: `pytest tests/test_cycle.py` → `9 passed` (including `test_disabled_non_reviewer_stage_is_skipped`, `tests/test_cycle.py:211`), and the card tests under the same tree → `2 passed, 6 deselected`. A committed disable no longer turns the pre-push selftest red; the DoD's with-and-without-a-disabled-agent box is green end to end in simulation and in these out-of-suite tmp trees, still operator-verified for a real toggle commit by the round trip already recorded in `## Implementation`.
- Requested vs run, stated explicitly: the request was the full selftest on the current tip, the per-file pytest reconciliation including the new `tests/test_cli.py`, the empirical disable scenarios, and the licence-gate leg line. Everything requested ran and nothing was dropped. The gateway leg is the one absence, it is a suite-declared skip on this machine, named above, and its out-of-band binary-mismatch follow-up predates this branch's diff (the fix round touched no gateway file, verified by empty diff and empty log this session).
- Session record: per-check trial files written to `.runs/TASK-0042/testing-trials/01..06` (gitignored, machine-local). The video-record route required of the testing role was attempted and refused on key shape, verbatim `--cusp must be a CUSP key like CUSP-1234, got 'TASK-0042'`, exit 2: the wrapper family is CUSP-keyed and this task is a TASK key, so the route needs a wrapper widening or an operator relay. Recorded here rather than skipped silently; no video exists for this pass.

**VERDICT: PASS (re-run at tip `e505dfa`).** Every check this section owns re-ran green at the tip: selftest 103 checks, exit 0, with exactly one named suite-declared skip (gateway, pre-existing, unchanged in relevance); pytest 73 of 73 with per-file collection reconciliation including the new CLI suite; licence gate green in this session's own selftest leg; both first-pass FAIL-shaped observations resolved or unchanged as recorded, observation 1 now resolved empirically in tmp disable trees. Shadow's and Omega's re-run findings (low/nit only) raised nothing this section needs to re-measure.

---

## Docs

*Owner: `Vector`.*

| File | Sections touched | What changed |
|---|---|---|
| `README.md` | Architecture (12-agent count, Omochao in the delegation diagram, the OSS Summit Japan credit paragraph), Agent catalogue (Omochao row, Charmy row now fifth and last, Omochao added to the read-only-in-practice pattern), How it works step 5 (five-reviewer chain), Team platform (`team/roster/` and `team/coord/` rows added, the review chain in the `team/graph/` row now Shadow, Omega, Omochao, Big, Charmy), Multi-team coordination (new section), Enabling and disabling agents (new section), License compliance (Charmy fifth and last, Omochao bullet), Repository structure (12 agent files, the `agents.disabled/` line, `agent-toggle`/`coord`/`licence-check` in the scripts entries) | The README now describes the twelve-agent roster, the five-reviewer chain, the two new platform packages and operator CLIs, and the toggle's committed state, gate-before-commit, refusals, and waivers. The OSS Summit Japan credit (operator direction, 2026-12-08, verbatim in `## Status`) is one paragraph in Architecture naming all three improvements, the Omochao compliance stage, multi-team coordination, and per-agent enable/disable, and thanking the audience for the feedback that shaped them. Every claim was verified against the tree this pass: `team/roster/__init__.py` (KNOWN_ROSTER 12, REVIEW_CHAIN shadow→omega→omochao→big→charmy), `scripts/agent-toggle` and `scripts/coord` docstrings (usage, subcommands, refusals, restore behaviour), `team/coord/peers.yaml.template` (rendered path, entry shape), `.opencode/agents/omochao.md` (frameworks, chain position, section ownership), `team/a2a/server.py` (card generated from `.opencode/agents/`), and AGENTS.md sections 3, 9, 15, 18 |
| `CHANGELOG.md` | none | No CHANGELOG.md exists in this repo (checked this pass), so there is no changelog to update |

**Checked and needed no change:** `AGENTS.md` and `.opencode/agents/*.md` were read for consistency
and not edited (they are WI-5/WI-8/D1-D2/WI-9F work). After this pass every count and chain
spelling agrees with the README: AGENTS.md line 4 says twelve agents, line 112 says eleven
workers (twelve minus the delegator, both correct), robotnik.md's cycle diagram carries the
five-name chain, and the reviewer rows in robotnik.md point at AGENTS.md section 3 rather than
spelling the chain. The TASK-0041 stale-count sweep re-run (`rg` for eleven, 11-agent, 11 files,
and the old four-name chain spellings over README, AGENTS.md, `.opencode/opencode.json`, and the
agent files) returns exactly one hit, AGENTS.md's correct "eleven workers", and nothing stale in
the README. No user-facing file needed a change beyond the README.

**Could not verify:** live multi-instance behaviour, which `## Plan` already defers to the
operator's second-instance deployment; the README's coordination section documents the protocol
as tested against the in-process fake peer (`tests/test_coord.py`, `tests/test_cli.py`), per
`## Implementation` and `## Test Results`.

**Landing note (WI-10).** The WI-10 pass ran in a session whose bash-gate rules deny every git
write verb (`git add` and `git commit` are both refused, confirmed live this pass), so the one
commit this work item owed could not be made by the documentation role in that session. The two
files are edited in the working tree and nothing else is touched: `README.md` and this doc's
`## Docs`. A commit-form agent (`Tails`, `Robotnik`, or `Knuckles`) needs to land them as one
conventional commit with the message `docs(readme): TASK-0042 twelve-agent roster, coordination,
and toggle; OSS Summit Japan credit`. No push (WI-11 owns push).

---

## Release

*Owner: `Knuckles`.*

**DONE checklist verified:** yes, against evidence in this doc and the tree, not tick marks. The
three feature boxes were verified against the landed code (12 enabled agents in
`.opencode/agents/`, the five-name chain in the config gate's OK line, `team/roster/` +
`team/coord/` + `scripts/coord` + `scripts/agent-toggle` + `team/coord/peers.yaml.template` all
present, and the selftest's config-gate leg printing `derived roster OK (12 enabled, 0
disabled)`); the selftest box against this pass's own run before push (103 checks, 73 tests,
exit 0, the gateway leg the suite's own declared skip on this machine, pre-existing); the
compile/lint box against the syntax and shellcheck legs of that same run; the five review boxes
against the recorded re-run verdicts at the current code state: Shadow PASS at `b04ce8b`, Omega
PASS at `430ed7b` (nothing above low), Omochao PASS at `430ed7b`, Big PASS at `e505dfa` (103
checks, 73 tests), Charmy PASS at `1dac8d5` with the machine licence gate PASS exit 0
twice-recorded; the docs box against `## Docs` filled and the README landed in `ffbcea8` with
the Open Source Summit Japan credit paragraph in place. Freshness: the branch tip is ahead of
the code state `e05feab` by README and planning-doc commits only (verified this pass, `git diff
--stat e05feab..HEAD` touches exactly those two files), so every verdict reads the code being
merged. The two boxes this pass owns, push-and-merge and the release-notes attribution, are
completed by this pass itself: the branch is pushed with this commit, the PR body carries the
Open Source Summit Japan credit with thanks (operator direction, 2026-12-08, verbatim in
`## Status`), and the merge follows in this pass; the PR number and merge SHA are recorded in
the pass report.

- **Branch:** `feature/TASK-0042-multiteam-compliance-roster-toggle`, cut from `origin/main`
  (`29e7dba`), carrying the pre-task `#cve-automation` rule commit `3746a68` and the full
  TASK-0042 chain; pushed to `origin` with this commit.
- **Commits:** GPG-signed, verified this pass: `git log --pretty='%G? %h'` over
  `origin/main..HEAD` prints `G` (good signature) for all 31 commits on the branch.
- **PR:** to be opened against `main` in this pass, title `feat(team): TASK-0042 multi-team
  coordination, Omochao compliance agent, per-agent enable/disable`; the body is the release
  notes and carries the OSS Summit Japan credit. A pull request inside `metalllinux` merges
  autonomously once the gates pass, and they pass.
- **Deploy:** N/A — no deployment workflow exists for this change. The repo's CI (Team Selftest,
  licence check) runs on the pull request itself; live multi-instance verification is the
  operator's later deployment, and the gateway template drift is a pre-existing follow-up
  already recorded in `## Test Results`.

---

## Archive

*Owner: `Espio`, the only agent that deletes. Superseded detail lands here rather than being
lost. Decisions, verified facts, rejected options with their reasons, known traps, and anything the
user said are never deleted.*

**Pruning log**

| Date | What was pruned or compressed | Rough size |
|---|---|---|
| | | |
