"""Agent configuration gate for Team Chaotix.

The roster is derived, not static (planning/docs/TASK-0042). Enabled
agents are read from ``.opencode/agents/``, disabled agents from the
tracked ``.opencode/agents.disabled/`` directory, and their union must
equal the KNOWN roster constant exactly. Robotnik's task allows must
equal the enabled worker set exactly, and the AGENTS.md section-3
review chain (the line carrying "fixed sequence") must equal the
enabled review chain in the fixed order, so a disable that did not
propagate to every consumer fails here instead of drifting. The
worker-shape checks apply to the files in both directories: a disabled
agent keeps its shape, because enable must be a pure move back.

The KNOWN and chain constants come from ``team.roster``, the single
source of truth the gate, the cycle graph, and ``scripts/agent-toggle``
all share. The gate root honors ``TEAM_DIR`` (read at run time, like
``team.roster``), so tests run the gate against copied case trees
without mutating the real one.

Run by tests/selftest.sh and by CI. Exits non-zero on the first
failure.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

# The gate file is run as a script, so its own directory is on sys.path
# and the repo root (the parent of tests/) is not; team.roster lives
# there.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from team.roster import (  # noqa: E402
    CYCLE_SPINE,
    DELEGATOR,
    KNOWN_ROSTER,
    REVIEW_CHAIN,
    agents_dir,
    disabled_dir,
    enabled_workers,
)


def fail(msg: str) -> None:
    print("config-gate FAIL:", msg, file=sys.stderr)
    sys.exit(1)


def gate_root() -> Path:
    """The tree this run checks: ``TEAM_DIR`` when set (tests point the
    gate at a case tree), else the checkout the gate file lives in."""
    env = os.environ.get("TEAM_DIR", "")
    return Path(env) if env else Path(__file__).resolve().parent.parent


def frontmatter(path: Path) -> str:
    lines = path.read_text().splitlines()
    if not lines or lines[0].strip() != "---":
        fail(f"{path.name}: no frontmatter")
    out = []
    for line in lines[1:]:
        if line.strip() == "---":
            break
        out.append(line)
    else:
        fail(f"{path.name}: unterminated frontmatter")
    return "\n".join(out) + "\n"


def model_ref(fm: str) -> str:
    m = re.search(r'^model:\s*"?([^"\n]+)"?', fm, re.M)
    return m.group(1).strip().strip('"') if m else ""


def main() -> None:
    root = gate_root()
    enabled = sorted(p.stem for p in agents_dir(root).glob("*.md")) \
        if agents_dir(root).is_dir() else []
    disabled = sorted(p.stem for p in disabled_dir(root).glob("*.md")) \
        if disabled_dir(root).is_dir() else []

    # The union must equal the known roster exactly. This one check
    # catches both drift directions: an unknown file in either
    # directory (union too big) and an agent missing from both
    # (union too small).
    union = sorted(set(enabled) | set(disabled))
    known = sorted(KNOWN_ROSTER)
    if union != known:
        fail("roster mismatch: got %s, expected the known roster %s"
             % (union, known))
    overlap = sorted(set(enabled) & set(disabled))
    if overlap:
        fail("roster mismatch: %s is in both directories" % ", ".join(overlap))
    print("config-gate: derived roster OK (%d enabled, %d disabled)"
          % (len(enabled), len(disabled)))

    # The delegator and the cycle's spine are never disableable; the
    # union check alone would let their files sit in the disabled
    # directory while everything else balances.
    for name in (DELEGATOR, *CYCLE_SPINE):
        if name in disabled:
            fail("%s is disabled: the delegator and the cycle's spine "
                 "stay enabled" % name)

    # Shape checks over BOTH directories: robotnik keeps the delegator
    # shape wherever its file sits, and every worker keeps the worker
    # shape, because enable is a pure move back.
    for directory in (agents_dir(root), disabled_dir(root)):
        if not directory.is_dir():
            continue
        for p in sorted(directory.glob("*.md")):
            fm = frontmatter(p)
            if re.search(r"[m]axTurns", fm) or re.search(r"^\s*steps:", fm, re.M):
                fail(f"{p.name}: turn caps are not allowed on this team")
            if p.stem == DELEGATOR:
                if not re.search(r"^mode:\s*primary", fm, re.M):
                    fail("robotnik: mode must be primary")
                # The delegator allows every enabled worker, and nothing
                # else, via task: allowed must equal the enabled worker
                # set exactly, so a dead allow for a disabled agent fails
                # instead of passing a one-way missing-set check. The
                # worker set comes from team.roster.enabled_workers, the
                # single spelling every consumer shares.
                allowed = set(re.findall(r'^\s+"([a-z]+)":\s*allow', fm, re.M))
                expected = set(enabled_workers(root))
                if allowed != expected:
                    fail("robotnik: task allows must be exactly the enabled "
                         "worker set (missing=%s, extra=%s)"
                         % (sorted(expected - allowed),
                            sorted(allowed - expected)))
                if "question: deny" not in fm:
                    fail("robotnik: question must stay denied")
                # The delegator is the only agent with full thinking.
                model = model_ref(fm)
                if "#low" in model:
                    fail("robotnik: the delegator keeps full thinking")
            else:
                # Every worker: low thinking, no delegation, no
                # questions, deterministic temperature.
                model = model_ref(fm)
                if "#low" not in model:
                    fail(f"{p.stem}: workers must run the #low variant")
                if not re.search(r"^temperature:\s*0\s*$", fm, re.M):
                    fail(f"{p.stem}: workers must run temperature: 0")
                if not re.search(r"^\s*task:\s*deny", fm, re.M):
                    fail(f"{p.stem}: workers must have task: deny")
                if "question: deny" not in fm:
                    fail(f"{p.stem}: question must stay denied")
    print("config-gate: thinking levels and permissions OK")

    # The review chain in AGENTS.md section 3 must equal the enabled
    # review chain in the fixed order. The expected chain is derived
    # from the roster (REVIEW_CHAIN filtered to the enabled agents), so
    # a toggle that rewrites the real AGENTS.md chain line keeps the
    # gate green with a reviewer disabled, and any drift in either
    # direction fails. The check is pinned to the section-3 line itself
    # (the line that carries "fixed sequence"): a whole-file search
    # would let a deleted section-3 sentence, or a regressed chain with
    # a new name, pass on a match elsewhere. "Ends at the last enabled
    # reviewer" is pinned on the chain string itself: no arrow after
    # the final name, so an appended sixth agent fails. The retired name
    # is built by concatenation so this file never carries the literal
    # (same idiom as test_cycle.py's max-Turns check).
    expected_chain = [a for a in REVIEW_CHAIN if a in set(enabled)]
    if not expected_chain:
        fail("AGENTS.md: the review chain is empty (no enabled reviewers)")
    agents_md = (root / "AGENTS.md").read_text()
    section3 = [ln for ln in agents_md.splitlines() if "fixed sequence" in ln]
    pattern = r"\s*→\s*".join(
        "`%s`" % re.escape(a.capitalize()) for a in expected_chain
    ) + r"(?!\s*→)"
    if not any(re.search(pattern, ln) for ln in section3):
        fail("AGENTS.md: the section-3 review chain must be the enabled "
             "review chain in fixed order: %s"
             % " → ".join(a.capitalize() for a in expected_chain))
    if "## License (Charmy)" not in agents_md:
        fail("AGENTS.md: the doc contract must list ## License (Charmy)")
    # State-independent like the License section: the compliance section
    # exists in the doc contract regardless of whether the agent that
    # owns it is enabled.
    if "## Compliance (Omochao)" not in agents_md:
        fail("AGENTS.md: the doc contract must list ## Compliance (Omochao)")
    if re.search(r"fl" "icky", agents_md, re.I):
        fail("AGENTS.md: must not reference the retired licence agent")
    print("config-gate: AGENTS.md chain and doc contract OK")

    # The planning template must carry the consolidated sections in
    # order. The sections are state-independent (like the License
    # section): they exist in the template regardless of whether the
    # agent that owns each is enabled, so a disabled agent's section
    # stays placeholder and nobody fills it.
    tpl = (root / "planning" / "templates" / "planning-doc.md").read_text()
    if "## License (Charmy)" not in tpl:
        fail("planning template: ## License (Charmy) section missing")
    if "## Compliance (Omochao)" not in tpl:
        fail("planning template: ## Compliance (Omochao) section missing")
    order = [tpl.find(h) for h in
             ("## Security", "## Compliance (Omochao)", "## License (Charmy)")]
    if -1 in order or order != sorted(order):
        fail("planning template: ## Compliance (Omochao) must sit between "
             "## Security and ## License (Charmy)")
    if re.search(r"fl" "icky", tpl, re.I):
        fail("planning template: must not reference the retired licence agent")
    print("config-gate: planning template OK")

    # The A2A server's roster must not hardcode the team: it reads the
    # agent files, so the gate checks that the old static list is gone.
    # A disabled agent is absent from the card with no code change,
    # because the card is generated from .opencode/agents/.
    a2a_path = root / "team" / "a2a" / "server.py"
    if not a2a_path.is_file():
        fail("a2a server: team/a2a/server.py is missing from the tree")
    a2a = a2a_path.read_text()
    if "ROSTER = [" in a2a:
        fail("a2a server: the static ROSTER list must stay retired (roster comes from .opencode/agents)")
    print("config-gate: A2A roster is file-driven OK")


if __name__ == "__main__":
    main()
