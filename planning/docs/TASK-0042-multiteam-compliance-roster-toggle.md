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

**Work breakdown (as executed; the full superseded WI table, critical path, validation and
rollback blocks are in `## Archive`).** WI-1..WI-5 the atomic roster/toggle/omochao slice
(`team/roster/` + derived gate, `scripts/agent-toggle` + cycle filtering, `omochao.md` +
`state.py` constants, test updates, the AGENTS.md/template full contract; the gate's AGENTS.md
chain check was known-red between WI-3 and WI-5, recorded not debugged, the pre-push hook
firing only at push time); WI-6..WI-8 coordination (`team/coord/`, `scripts/coord`, robotnik's
intake step 4 + AGENTS.md section 15); WI-9 the five-reviewer chain, one pass per reviewer,
then Tails fix rounds; WI-10 the README; WI-11 push, PR #5, merge as `fdb73f0` (operator
instruction, 2026-12-08); WI-12 this prune. Validation was the selftest after every work item
(baseline 55 checks / 28 tests on this Mac, growth only, the CI min-count assertion of 40
satisfied throughout), grep sweeps for stale eleven/ten counts, and the operator's read of the
README coordination and toggle sections; live multi-instance behaviour is verified when he
deploys a second instance, recorded in `## Status`. Rollback is superseded by the merge
(pre-merge: drop the branch, machine-local coordination state outside git entirely;
post-merge: revert the merge commit, the TASK-0037 shape, plus `scripts/agent-toggle enable`
for any agent disabled on the branch).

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
| `team/coord/` | new: `registry.py` (claims with state + narrowing by re-claim, releases, peer activity, conflict detection = same project + overlapping path where overlap is equality or directory prefix, atomic write tmp + `os.replace`, stdlib only), `peers.py` (rendered machine-local peers.yaml loader, absent/empty = zero peers, malformed = a real error, PyYAML), `__init__.py` (`claim`, `release`, `query_peers`, `announce_to_peers`, `record_peer_activity`, `detect_conflicts`; exchanges ride `team.a2a.client.A2AClient` as `@robotnik` tasks, 10s wire timeout, unreachable recorded never raised, zero peers no-op, no model anywhere local) |
| `tests/test_coord.py` | new: 15 tests on tmp `TEAM_COORD_DIR`/`TEAM_COORD_PEERS` (the `TEAM_RUNS_DIR` pattern), one in-process fake A2A server as the peer (`srv.start(port=0, runner=...)`), claim/release/narrowing/idempotent release, conflict rule all three ways plus own-claim and peer-claim cases, peers loader, live query/announce, unreachable recorded, zero peers no-op; no model |
| `scripts/coord` | new: claim (prints detected conflicts), release, announce, query, record-peer (`--unreachable`, `--project`, `--paths` for incoming peer claims), peers; unreachable peer prints as a recorded observation and exits 0, real errors (release of an unknown task, announce without a claim, malformed peers file) exit 1; shebang so the selftest syntax gate covers it |
| `team/coord/peers.yaml.template` | new: commented example entries (name + A2A base URL), rendered-copy instructions in the header, `peers: {}` body; valid YAML |
| `tests/selftest.sh` | the coordination template joins `team/gateway/agentgateway.yaml.template` in the YAML parse loop |
| `.opencode/agents/robotnik.md` | coordination steps as step 4 of "Setting up a task", before Amy is dispatched: claim, announce, query, peer activity and conflicts recorded into `## Status`; a conflict narrows the claim or halts the intake, never a question to the operator; incoming peer claims (A2A tasks to `@robotnik`) recorded via `record-peer`; zero peers leaves the flow identical to today |
| `AGENTS.md` | "Multi-team coordination" subsection at the end of section 15: the rendered peers file, the `.runs/coordination/` registry, the claim/announce/query protocol as ordinary A2A tasks to the peer's `@robotnik`, the peer-side cost (one robotnik session on its single inference slot), unreachable peers recorded never blocking, and the deferred items named (model-free registry read over A2A, automatic discovery, arbitration, stale-claim reaping) |

Commits (one per work item, all GPG-signed on the feature branch):
`6348ae3` WI-1, `62ebe89` WI-2, `3341432` WI-3, `ce05bce` WI-4, `5a6a5d7` WI-5,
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

**Checks run (D1 and D2, intermediate runs superseded by the final 103/73 in WI-9F):** D1 ended
selftest 65 checks, 37 tests green, gate exit 0 on the 12-agent tree, toggle round trip verified
in a `git clone --no-local` tmp clone (disable omochao, gate green at 11 enabled / 1 disabled;
enable omochao, gate green at 12/0; tree restored exactly, 0 porcelain changes, 0 diff against
the pre-round-trip commit, both commits GPG-verified), the four refusals and `--dry-run` as
designed, `git verify-commit` on all five WI commits. D2 ended selftest 82 checks, 52 tests
green, `tests/test_coord.py` 15 passed standalone, `scripts/coord` smoke on a tmp
`TEAM_COORD_DIR` green (no registry or rendered peers file in `git status`, registry under tmp,
`.runs/` already gitignored), `team/requirements.txt` untouched.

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

Commits (WI-9F, all GPG-signed on the feature branch, verified with `git verify-commit`):
`aafffc3` tests-blocker/cycle-filtering/gate-spelling, `2cc5aff` coord fixes, `4337586` toggle
hardening, `8a0a237` boundary/protocol docs, `f902ed7` licence prose, `e05feab` the
whole-cycle-history residue; the per-finding mapping is in `## Archive`'s findings-resolved
record. `aafffc3` was present in the checkout when this round started — the dispatch said the
cancelled prior attempt had touched nothing, and it had — and was verified this pass (its
tests green, its behaviour confirmed by the empirical scenarios) rather than redone.

**Checks run (WI-9F):** `PATH=<venv> bash tests/selftest.sh` fully green, 103 checks, 73
tests, exit 0 (growth only from 82/52 at the end of D2; the CI min-count assertion of 40 stays
satisfied; the gateway leg is skipped by the suite itself on this machine, the binary absent
at the selftest's default path — pre-existing, Big's observation 2, untouched). Big's
empirical disable scenarios green in tmp `TEAM_DIR` trees (omochao, vector and knuckles each
parked in `.opencode/agents.disabled/`; the vector run is what caught the `e05feab` residue in
the clean-cycle test). The toggle round trip, the rollback pin (a drifted AGENTS.md chain
dies mid-mutation with nothing staged, nothing committed, tree clean), the refusal matrix and
the dry run all green via the new `tests/test_cli.py` CLI test in a tmp `--no-local` clone.
All six commits verified with `git verify-commit`. The full per-file reconciliation and the
scenario detail are recorded in `## Test Results`.

**Code state of this branch at the end of the WI-9F round: `e05feab`** (the planning-doc
commit recording this entry follows it; no code changes after `e05feab`).

---

## Review

*Owner: `Shadow`. Read-only — findings only, no edits. Severity order, blockers first.*

**First-pass findings (Shadow, 2026-12-08): nine in total — one blocker (a committed disable
fails selftest, so the toggle cannot ship its own state), five should-fix and three nits — all
resolved and shipped in the WI-9F fix round. The compact record, one line per finding with its
severity, where, fix and pinning tests, is in `## Archive` (findings-resolved record); the
resolution commits are `aafffc3`, `2cc5aff`, `4337586` and `8a0a237`, with the `e05feab`
residue fix the re-run caught. First-pass verdict: FAIL (the blocker failed the pre-push gate).**

**Verified clean, recorded so the next pass does not redo it.** Every check in the old static gate survives in the derived gate (roster equality in both directions via the union check, allows equality, mode primary, `#low`, question deny, turn caps, the chain pinned to the section-3 fixed-sequence line with the trailing-arrow lookahead, the template checks, and the A2A static-roster check; `temperature: 0` is new), so nothing was silently weakened. `--dry-run` prints exactly the steps the real run performs and mutates nothing. The router rewires correctly around the last enabled review stage and `fix` loops back to the first enabled one; `max_revisions` semantics are unchanged by a shorter chain. The AGENTS.md counts (twelve agents at `AGENTS.md:4`, eleven workers at `AGENTS.md:112`), the template's Compliance placement, this doc's own section order, and robotnik.md's step-4 commands against the real `scripts/coord` argv all agree. No pre-existing issue outside this branch's diff was examined.

**Re-run pass (Shadow, 2026-12-08, WI-9F fix round at branch tip `b04ce8b`, read-only).** Every
prior finding was re-verified against the code in this session, not against the fix-round
report, and every Resolution line was checked against the commit it names. All nine verified
resolved — the card count and stage histories derived from the enabled roster (the one literal
11 left in `tests/test_a2a.py:119` is a derived count inside a test that itself parks omochao),
the record-peer self-conflict excluded, the non-review stages filtered, the rollback
snapshot/restore in, the whole-project marker in, both CLIs subprocess-tested, the
robotnik.md chain spellings de-drifted, `self_name` reading the server's `TEAM_NAME`, and
`enabled_workers` the gate's single worker-set spelling. The originals stood as written and
the compact record in `## Archive` preserves each resolution's detail.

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

**First-pass findings (Omega, 2026-12-08): four in total — two medium (unauthenticated peer
input enters the PM's decision loop and the planning doc, riding the pre-existing
unauthenticated A2A surface; coordination activity instructed into committed public planning
docs with no public/internal boundary) and two low (path-overlap normalization missing
`./`-prefixed, absolute and case-variant spellings; the toggle's clean-tree check racing its
commit, `git commit -a` sweeping concurrent edits in and `git reset --hard` destroying them) —
all resolved and shipped in the WI-9F fix round, proportionately: the mediums landed the
`verified`-flag data model, the fixed unverified preamble, the narrow-or-halt-on-verified-only
protocol and the public-safe digest boundary (authentication of the pre-existing surface is the
operator's protocol change, recorded as a follow-up); the lows landed one shared `_norm` and
the snapshot/restore with no `--hard` anywhere. The compact record, one line per finding with
severity, vector, where, fix and pinning tests, is in `## Archive` (findings-resolved record);
the resolution commits are `2cc5aff`, `8a0a237` and `4337586`. First-pass verdict: FAIL (the
two mediums).**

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

**Re-run pass (Omega, 2026-12-08, WI-9F fix round at branch tip `430ed7b`, read-only on code).**
Every prior finding was re-verified against the current code with this session's own tool
output, not the fix-round report or the Resolution lines. All four verified resolved as scoped:
the `verified` flag False-by-default with the full caller inventory (only `cmd_record_peer`,
never passing it, and `_exchange`, whose entries carry no paths and never participate in
conflict detection), the intake protocol narrowing or halting on verified facts or the
operator's call only in both places it lives, the CLI labelling unverified peer claims; the
public-safe digest boundary in force in `robotnik.md:115-119` and AGENTS.md section 15
`:485-490` with the machine-local side holding (registry inside gitignored `.runs/`,
`.gitignore:40`, rendered peers file outside the repo, committed template comment-only),
attribution matching the history (`8a0237` robotnik.md, `4337586` AGENTS.md); `_norm`
stripping one leading `./` and casefolding with absolute and `~` paths refused at record
time; and the pre-commit porcelain re-check, explicit-path commit and snapshot/restore with
no `git reset --hard` anywhere as a command. All four Resolution lines accurate as written,
none overstates; the one incompleteness (Security 1's Resolution describes the unverified
labelling in record-peer output while the claim subcommand drops the label) is recorded as
N1 below rather than read back into the Resolution. The deferred authentication is honest:
the empty diff over `team/a2a/` and `team/gateway/` confirms the unauthenticated surface
including the `127.0.0.1` bind predates this change. Residual spelling and index-level gaps
are the new findings below.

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

**Findings (first pass): one low — data minimization on publication** (Omochao's standing
general obligations, `.opencode/agents/omochao.md:53-55`: storage and publication; where:
`.opencode/agents/robotnik.md:114` with `AGENTS.md:482-484`): the intake protocol directed
machine-local coordination facts (peer names, the peer's project and path claims) into
`## Status` of committed, public planning docs with no public/internal boundary named, so
internal project identifiers and multi-team structure could be published without a
classification check. Recorded as riding `## Security` finding 2 (same boundary); resolved with
it in `8a0237` + `4337586`, verified in the re-run below. First-pass verdict: FAIL (the one
low). Compact record in `## Archive`.

**Data inventory (verified from the code in this checkout, restated from the current diff
after the fix round; this supersedes the first-pass inventory, which the fix round's `verified`
flag and the moved line numbers made stale):**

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

**Personal, cardholder, or health data: none, re-verified two ways.** `gitleaks detect` over
the whole 25-commit branch range (240 KB) found no leaks, and targeted sweeps for cardholder, PHI,
personal-data and email shapes over every new file matched only the compliance agent's own role
prose (framework descriptions in `.opencode/agents/omochao.md`). Every value is a machine, task,
project, or agent identifier plus machine timestamps; nothing identifies a natural person.

**Discrepancy noted, not assessed:** the brief context described this repository as Apache-2.0;
the LICENSE at HEAD in this checkout reads MIT, Copyright (c) 2026 Howard. The licence verdict is
Charmy's; the verified fact is recorded here because the compliance pass was handed the wrong
premise.

**Re-run pass (Omega standing in for `Omochao`, 2026-12-08, WI-9F fix round at branch tip
`430ed7b`, read-only on code; same stand-in mapping, every claim re-verified against the
current code in this session, not carried over from the fix-round report).** The
data-minimization row is resolved, verified landed: the boundary it names is in force in both
places the protocol lives (`robotnik.md:115-119` and AGENTS.md section 15 `:485-490`, with the
publication-is-irreversible rationale), the machine-local side holds mechanically (registry
default inside gitignored `.runs/` at `.gitignore:40`, rendered peers file outside the
repository per `team/coord/peers.py:33-40`, committed template comment-only), and the row's
note that it rides `## Security` finding 2 holds — both landed in `8a0237` and `4337586`, as
that section's re-run verified against the commit stats. The first-pass verdict (FAIL, one
open low) is superseded by this pass. Frameworks: still none named by the task, still not
applicable; the applicability assessment above stands.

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

**First pass (2026-12-08, one pass, read-only on code, sequential-reviews rule; every fact
re-verified and restated by the re-run below, which supersedes this block's narration):**
project licence MIT, appropriate — root `LICENSE` at HEAD reads MIT, `Copyright (c) 2026
Howard`, exactly one commit in its history (the initial commit `a1b665f`, `git log
--follow`), untouched by the branch (empty diff over `LICENSE` and `team/licenses/`), and on
the house policy's approved code list (`team/licenses/policy.yaml`, `approved.code`, "The
default."), so an MIT root is an approved outcome, not an exception. No third-party code
imported by the change (`team/requirements.txt` diff empty; every import in the new python
stdlib, PyYAML, pytest (tests only) or this repo's own modules, enumerated by rg; no foreign
licence header, attribution obligation or copied-in code in any file the branch adds). Machine
gate command: `PATH=<venv> scripts/licence-check; echo "exit=$?"` (exit 0 `PASS` · 6
`POLICY_EXCEPTION` · 7 `BLOCK` · 8 `HARD_STOP`). Two findings, both superseded by the re-run
(compact records in `## Archive`): 1, the machine gate not runnable under this role's bash
policy (three invocation forms refused before execution) — a harness permission gap, not a
property of the repository, which the re-run discharged via the twice-recorded same-tip run;
2, stale Apache-2.0 prose against the MIT root (`tests/selftest.sh:97` "Apache-2.0 root",
`team/licenses/policy.yaml:36` "Team Chaotix itself is Apache-2.0", both pre-existing, neither
affecting the gate's verdict) — fixed prose-only in `f902ed7`. Exceptions recorded: none (no
avoid-list licence, no copyleft mix; the root is permissive MIT). First-pass verdict: FAIL,
fail-closed — no gate outcome recordable without a run, though the substance pointed at `PASS`.

**Declarations**

| File / component | Declared | Verified at (upstream @ ref) |
|---|---|---|
| `LICENSE` (root) | MIT, `Copyright (c) 2026 Howard` | this repo, read at HEAD; unchanged since initial commit `a1b665f` (`git log --follow`) |
| `README.md` | nothing: no project-licence statement anywhere in the file | this repo, swept this session |
| `pyproject.toml` / `setup.cfg` / `package.json` / `Cargo.toml` / `NOTICE` / `COPYING` | do not exist at the root | glob this session: none |
| `tests/test_licence.py:53` and `:110` | MIT and GPL-3.0-only strings inside Python string-literal test fixtures | this repo, read this session; test data, not declarations (first recorded by TASK-0041, re-verified) |

The two first-pass findings and their resolutions are recorded compactly in the first-pass
block above and in `## Archive`; the re-run block below is the operative record of both.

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

**First pass (Big, 2026-12-08, at the D2 tip, every number from this session's own runs):**
selftest 82 checks, exit 0, every leg green or a named suite-declared skip; pytest 52 of 52
with per-file collection reconciliation (six files: `test_toggle.py` 8, `test_coord.py` 15,
`test_cycle.py` 7, `test_a2a.py` 7, `test_licence.py` 9, `test_portless.py` 6, collection
counts equal to pass counts file by file, nothing collected and dropped); compile (bash +
python syntax) and linter (shellcheck at `-S warning`, present on this machine at
`/opt/homebrew/bin/shellcheck` — the brief's absent-shellcheck expectation was stale, corrected
here) legs green; integration green over the same 52 tests (fake-runner cycle runs end to end,
A2A server live on ephemeral ports, coordination against an in-process fake peer, config gate
as a subprocess on tmp case trees; no model call, no real peer, matching the plan's
validation scope); the config gate green on the real tree (`config-gate: derived roster OK
(12 enabled, 0 disabled)` plus the disabled-agent simulations, all in tmp `TEAM_DIR` trees);
the licence gate green twice (selftest leg `selftest: licence-check OK` and a direct run
`licence-check: /Users/hvanderwal/Documents/projects/team-chaotix (PASS)`, exit 0 — the
machine-gate outcome `## License (Charmy)` could not read under its own role's command
rules); Sparky tests NOT RUN, not applicable (host python and bash, no OS-specific behaviour,
no UI; no Rocky VM was owed). Everything requested ran except the gateway selftest leg,
skipped by the suite itself on this machine (binary absent at the selftest default path
`/usr/local/bin/agentgateway`, `tests/selftest.sh:105`), named as skipped, not passed;
nothing requested was silently dropped. First-pass verdict: PASS on every check this box
owns; the re-run block below supersedes it with the final 103 checks / 73 tests at the
fix-round tip. Compact record in `## Archive`.

Two FAIL-shaped observations are recorded, neither a failure of a check run against this branch's diff:

1. **A committed disable turned selftest red at the pytest layer — Shadow's recorded blocker,
   confirmed empirically.** A tmp `TEAM_DIR` tree with `omochao` parked in
   `.opencode/agents.disabled/` (11 enabled) failed `test_agent_card_matches_roster_files`
   at its hardcoded `assert len(skill_ids) == 12` (`tests/test_a2a.py:72`), and
   `tests/test_cycle.py:78-83` pinned the full five-reviewer stage history the same way; a
   real `scripts/agent-toggle disable` commit would therefore have failed the pre-push
   selftest, leaving DoD box 4 unmet end to end. Resolved by `aafffc3` + `e05feab` (card
   count and stage histories now derived from the enabled roster) and re-verified
   empirically in the re-run block below.

2. **The gateway selftest leg, skipped by the suite on this machine, fails when actually exercised.** With `AGENTGATEWAY_BIN=/Users/hvanderwal/bin/agentgateway bash team/gateway/gateway.sh selftest`: exit 1, `Error: gateways.default: unknown field 'bindAddress' at line 1 column 63` (the template carries `bindAddress` at `team/gateway/agentgateway.yaml.template:19,22`; agentgateway 1.5.0 rejects it, so the LLM endpoint never comes up and the A2A probe gets no adapter answer). `git diff origin/main...HEAD -- team/gateway/` is empty, so the template is unchanged by this branch and the mismatch is pre-existing version drift between the committed template and the binary on this machine, plus a selftest default path that does not match where this machine's binary lives. A harness and environment finding that stays with `Big` for routing as a follow-up task; it does not block this change.

Machine-verified and human: every check in the first-pass record above is machine-verified from runs in that session. The human checks the plan names (the operator reading the README coordination and toggle sections, and live multi-instance behaviour once a second instance is deployed) are not checks in this section and remain with the operator, as `## Plan`'s validation summary already records.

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
| 2026-12-08 | `## Plan`: the WI-1..WI-12 work-breakdown table (every item executed; the compact as-executed summary stays in `## Plan`, outcomes recorded in `## Implementation` and `## Test Results`) | ~25 lines |
| 2026-12-08 | `## Plan`: the critical-path, validation and rollback blocks, superseded by completion and the merge as `fdb73f0` (rollback shape and baseline counts preserved in the Plan summary; the dispatch-time note to Robotnik was spent at dispatch) | ~30 lines |
| 2026-12-08 | `## Implementation`: D1/D2 dispatch-unit labels on the changes-table rows and commit lines, plus the two intermediate checks-run blocks (65/37, 82/52) compressed into one block; the final 103/73 record is kept in the WI-9F block, `## Test Results` and `## Release` | ~20 lines |
| 2026-12-08 | `## Implementation`: the WI-9F per-finding commit mapping (moved to the findings-resolved record below) and the checks-run detail duplicated with `## Test Results`' re-run (scenario detail kept there) | ~20 lines |
| 2026-12-08 | `## Review`: the nine resolved first-pass findings, their FAIL verdict and the re-run's verification block, compressed to the findings-resolved record below; the re-run's five new nits (unresolved, empty resolutions) and the final PASS verdict stay in place | ~135 lines |
| 2026-12-08 | `## Security`: the four resolved first-pass findings, their FAIL verdict and the re-run's verification block, compressed to the findings-resolved record below; the three new findings N1-N3 (unresolved) and the final PASS verdict stay in place | ~90 lines |
| 2026-12-08 | `## Compliance (Omochao)`: the first-pass findings table, the first-pass data inventory (superseded by the post-fix restatement, which is the one kept), the first-pass verdict and the re-run's duplicate restatement | ~65 lines |
| 2026-12-08 | `## License (Charmy)`: the first-pass narration (determination facts restated by the re-run, the outcome-not-readable paragraph, both finding entries, the first verdict) compressed to one first-pass record; the declarations table and the re-run block stay intact | ~70 lines |
| 2026-12-08 | `## Test Results`: the first-pass per-leg table and checks-requested paragraph (the intermediate 82/52 run) compressed to one paragraph; observation 1 (resolved blocker) compressed to its resolution; the gateway-drift observation 2 kept in full as the live follow-up's evidence | ~25 lines |

**Findings resolved and shipped (compact record, pruned from `## Review`, `## Security`, `## License (Charmy)` and `## Compliance (Omochao)` first-pass entries, 2026-12-08).** Every resolution below was verified against the code by the respective re-run passes at `b04ce8b` (Shadow), `430ed7b` (Omega, Omochao stand-in), `e505dfa` (Big) and `1dac8d5` (Charmy); each line keeps the finding's severity, where, fixing commit and pinning tests.

- **Shadow 1 (blocker):** the committed disable state failed selftest — the pytest layer was pinned to all-enabled (hardcoded `assert len(skill_ids) == 12` at `tests/test_a2a.py:72`, full five-reviewer history at `tests/test_cycle.py:78-83`), so any sanctioned disable turned the pre-push gate red. Fixed in `aafffc3` + `e05feab`: the card count equals the enabled set (roster union still checked against `KNOWN_ROSTER`, omochao spot-check conditioned on the roster) and the clean-cycle history derives from the enabled roster through `STAGE_AGENT`; the `e05feab` half is the residue the empirical re-run caught (non-review stage names still hardcoded in the expected history). Pinned by `test_agent_card_matches_roster_files`, `test_agent_card_shrinks_with_a_committed_disable`, `test_disabled_non_reviewer_stage_is_skipped`, `test_cycle_without_intake_or_post_review_stages_ends_cleanly`.
- **Shadow 2 (should-fix):** `record-peer` reported a conflict with the peer it just recorded (`scripts/coord:113-119` with `team/coord/registry.py:213-231`), so a clean intake got narrowed or halted over a nonexistent conflict. Fixed in `2cc5aff`: `detect_conflicts` gained `exclude_peer` and the CLI passes the just-recorded peer. Pinned by `test_coord_cli_record_peer_reports_real_conflicts_not_itself` and `test_detect_conflicts_excludes_a_named_peer`.
- **Shadow 3 (should-fix):** disabling a non-reviewer left cycle stages wired to an agent with no file (`team/graph/cycle.py:160-192`; the toggle refused only robotnik/amy/tails), a dead release stage completing the cycle as success. Fixed in `aafffc3`: `_active_stages` filters every stage by the enabled roster at graph build, the router's continue target is the derived first post-review stage or END, and the module docstring records the without-intake/without-tail behaviour. Pinned by `test_disabled_non_reviewer_stage_is_skipped` and `test_cycle_without_intake_or_post_review_stages_ends_cleanly`.
- **Shadow 4 (should-fix):** rollback existed only for a red gate; every other mid-toggle failure stranded a half-applied tree (`scripts/agent-toggle:117-158`). Fixed in `4337586`: any failure after the first mutation restores exactly the touched files from a snapshot plus a plain `git reset` (mixed) and a file move back; `git reset --hard` is gone entirely. Pinned by `test_toggle_rollback_restores_the_tree`.
- **Shadow 5 (should-fix):** whole-project claim paths (`.`, `""`, `/`) never conflicted with anything (`team/coord/registry.py:175-189`). Fixed in `2cc5aff`: those spellings normalize to a `WHOLE_PROJECT` marker overlapping every path on the same project; refusing was rejected because `.` is the natural whole-checkout spelling the CLI help invites and a peer's whole-tree claim still needs somewhere to land. Pinned by `test_whole_tree_claim_conflicts_with_every_path`.
- **Shadow 6 (should-fix):** the two new CLIs had no automated coverage (the tests re-implemented the toggle's steps by hand and never ran `scripts/coord`). Fixed in `2cc5aff` + `4337586`: `tests/test_cli.py` runs both shipped CLIs as subprocesses, the toggle inside a tmp `git clone --no-local` with clone-scoped identity and `commit.gpgsign=false` (global signing untouched).
- **Shadow 7 (nit):** the toggle rewrote AGENTS.md's backticked chain but not the same chain spelled without backticks in robotnik.md's diagram and table. Fixed in `4337586` + `8a0a237`: the diagram's chain runs are rewritten fail-closed and the other spellings removed (dispatch prose points at AGENTS.md section 3, table ordinals dropped), so the chain is spelled exactly once per file. Pinned by the round-trip test's `Omochao → Big` assertion.
- **Shadow 8 (nit):** `self_name()`'s docstring claimed a read of the A2A server's advertised name the code never did (`team/coord/__init__.py:43-47`). Fixed in `2cc5aff`: the function lazily imports `TEAM_NAME` from `team.a2a.server`, so a renamed deployment changes the coordination name with it and the docstring is true.
- **Shadow 9 (nit):** `enabled_workers` was dead code whose docstring said the config gate calls it. Fixed in `aafffc3`: the gate's robotnik-allows check takes the worker set from `team.roster.enabled_workers(root)`, the single spelling.
- **Omega 1 (medium, authz):** unauthenticated peer input entered the PM's decision loop and the planning doc, riding the pre-existing unauthenticated A2A surface (the `127.0.0.1` bind, `team/a2a/server.py:343`) — fabricated conflicts could narrow or halt an intake, prompt injection into `## Status`, poisoned registry state. Fixed proportionately in `2cc5aff` + `8a0a237`: the registry carries an explicit `verified` flag (False for self-declared peer input, True only for locally witnessed or operator-corroborated entries), `detect_conflicts` reports the flag, the CLI labels unverified peer claims, and the intake protocol narrows or halts on verified facts or the operator's call only. Full authentication of the surface (shared secret, gateway allowlist) is the operator's deployment-protocol change, recorded as the follow-up this doc's `## Status` names. Pinned by `test_peer_claims_default_unverified_and_carry_the_flag`, `test_coord_cli_record_peer_reports_real_conflicts_not_itself`.
- **Omega 2 (medium, disclosure):** coordination activity was instructed into committed, public planning docs with no boundary named — irreversible publication of peer names, claims and URLs. Fixed in `8a0237` (AGENTS.md text in `4337586`): `## Status` carries a public-safe digest of the coordination outcome only; peer names, URLs and claim text stay in the machine-local registry; the doc never quotes peer text. This is also Omochao's data-minimization row below. Verified with the machine-local side holding (registry inside gitignored `.runs/` at `.gitignore:40`, rendered peers file outside the repo, committed template comment-only).
- **Omega 3 (low, input-validation):** path-overlap normalization missed `./`-prefixed, absolute and case-variant spellings, so identical locations never conflicted. Fixed in `2cc5aff`, merged with Shadow 5 into one `_norm`: leading `./` stripped, comparison case-folded (a missed conflict judged worse than a rare false positive on a case-sensitive checkout, stated in the docstring), absolute and `~`-relative paths refused at record time in both `claim` and `record_peer_activity`. Pinned by `test_leading_dot_slash_and_case_variants_still_conflict`, `test_absolute_and_home_paths_are_refused`, `test_coord_cli_refuses_absolute_paths`.
- **Omega 4 (low, integrity race):** the toggle's clean-tree check raced its commit — `git commit -a` swept a concurrent operator edit into a mislabelled signed commit, a red-gate `git reset --hard` destroyed it. Fixed in `4337586`, riding the snapshot/restore: pre-commit porcelain re-check naming only the toggle's own paths, explicit-path staging (never `-a`), restore touching only the toggle's files; the unclosable same-path race is recorded in the script's docstring. Pinned by `test_toggle_rollback_restores_the_tree`.
- **Charmy 1 (finding):** the machine licence gate could not be run under this role's bash policy (three invocation forms refused) — a harness permission gap, not a repo property. Discharged, not code-fixed: the twice-recorded same-tip run (selftest leg and direct run, both `PASS` exit 0, recorded in `## Test Results`) is readable evidence at the identical tip, verified by the empty code diff between `e505dfa` and `1dac8d5`. The role's own execution gap stands as a recorded limitation.
- **Charmy 2 (nit):** stale Apache-2.0 prose against the MIT root (`tests/selftest.sh:97` "Apache-2.0 root"; `team/licenses/policy.yaml:36` "Team Chaotix itself is Apache-2.0", both pre-existing). Fixed prose-only in `f902ed7`: the selftest comment now reads "MIT root" and the policy note now names MIT; the gate invocation is byte-identical across the hunk and the policy's `when:` prose is a field the scanner never reads, verified by reading `core.py`.
- **Omochao (stand-in Omega), 1 (low):** data minimization on publication — machine-local coordination facts directed into `## Status` of committed public docs with no classification check. Rode Omega 2 and resolved with it in `8a0237` + `4337586`, verified in the Compliance re-run at `430ed7b`.

**WI-9F fix-round commit-to-finding mapping (pruned from `## Implementation`, 2026-12-08):**
`aafffc3` — Shadow 1, 3, 9 (tests blocker, all-stage cycle filtering, gate worker-set spelling);
`2cc5aff` — Shadow 2, 5, 8 and Omega 1, 3 (plus Security 1's `verified` data model, the coord half of Shadow 6);
`4337586` — Shadow 4, 7 and Omega 2, 4 (plus the toggle half of Shadow 6 and the AGENTS.md section-15/18 text);
`8a0a237` — the boundary and protocol docs for Omega 1/2 and Shadow 7's de-drift;
`f902ed7` — Charmy 2; `e05feab` — the whole-cycle-history residue of Shadow 1/3, found by Big's empirical re-run.
