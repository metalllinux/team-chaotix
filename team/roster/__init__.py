"""Roster status for Team Chaotix: which agents are enabled.

The roster is committed state (planning/docs/TASK-0042): an agent is
enabled while its markdown file sits in ``.opencode/agents/`` and
disabled while the same file sits in the tracked
``.opencode/agents.disabled/`` directory. opencode loads agents from
``.opencode/agents/`` and ``~/.config/opencode/agents/`` only (its
documented agent locations), so the disabled directory is invisible to
opencode, to the A2A card (generated from ``.opencode/agents/``), and
to everything else that resolves the roster from the committed tree.

Every roster consumer reads it through this module so the consumers
cannot disagree: the config gate (``tests/config_gate.py``), the cycle
graph's build-time review chain (``team/graph/cycle.py``), and
``scripts/agent-toggle``. The directory root honors ``TEAM_DIR`` the
way ``team/a2a/server.py`` does, re-read at call time so tests can
point consumers at a checkout by setting the env var.

stdlib only, on purpose: this module sits below every other dependency
the team has.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

#: The repository root this module lives in. Used only when TEAM_DIR is
#: unset: the roster files sit next to the code that reads them, so a
#: checkout resolves its own roster.
_REPO_ROOT = Path(__file__).resolve().parent.parent

#: The delegator, the only agent that dispatches. Never disableable.
DELEGATOR = "robotnik"

#: The cycle's spine: intake -> plan -> implement -> fix are wired on
#: them, so their stages cannot be filtered out of the graph. Never
#: disableable.
CYCLE_SPINE: tuple[str, ...] = ("amy", "tails")

#: The known roster. The union of the enabled and disabled directories
#: must equal this exactly: an unknown file in either directory, or an
#: agent missing from both, is drift and the config gate fails on it.
#: A roster change lands atomically with the agent files, the gate, and
#: team/graph/state.py (the TASK-0041 lockstep rule, now derived).
KNOWN_ROSTER: tuple[str, ...] = (
    "amy", "big", "charmy", "espio", "knuckles", "omega", "omochao",
    "robotnik", "shadow", "sonic", "tails", "vector",
)

#: The review chain in its fixed order. The enabled prefix of this
#: order (filtered to the enabled roster) is the chain that runs.
REVIEW_CHAIN: tuple[str, ...] = ("shadow", "omega", "omochao", "big", "charmy")


def team_dir() -> Path:
    """The team root: ``TEAM_DIR`` when set, else this checkout. Read at
    call time, never at import time, so a test can retarget every
    consumer by setting the env var."""
    env = os.environ.get("TEAM_DIR", "")
    return Path(env) if env else _REPO_ROOT


def agents_dir(root: Path | None = None) -> Path:
    """The directory opencode loads team agents from."""
    return (root if root is not None else team_dir()) / ".opencode" / "agents"


def disabled_dir(root: Path | None = None) -> Path:
    """The tracked parking directory for disabled agents. opencode does
    not read it; the config gate does."""
    return (root if root is not None else team_dir()) / ".opencode" / "agents.disabled"


def _stems(path: Path) -> list[str]:
    if not path.is_dir():
        return []
    return sorted(p.stem for p in path.glob("*.md"))


def enabled_agents(root: Path | None = None) -> list[str]:
    """Agents opencode can load right now: the files in
    ``.opencode/agents/``."""
    return _stems(agents_dir(root))


def disabled_agents(root: Path | None = None) -> list[str]:
    """Agents parked out of opencode's load path: the files in
    ``.opencode/agents.disabled/``."""
    return _stems(disabled_dir(root))


def enabled_workers(root: Path | None = None) -> list[str]:
    """The enabled agents minus the delegator: exactly the set
    robotnik's task allows must equal. The config gate checks it through
    this function, so the module's one-spelling rule holds in the code
    rather than only in prose."""
    return [a for a in enabled_agents(root) if a != DELEGATOR]


def enabled_review_chain(root: Path | None = None) -> list[str]:
    """The review chain that actually runs: the fixed order filtered to
    the enabled roster. A disabled reviewer drops out of the chain;
    ``scripts/agent-toggle`` refuses a disable that empties it."""
    enabled = set(enabled_agents(root))
    return [a for a in REVIEW_CHAIN if a in enabled]


def chain_str(names: Iterable[str]) -> str:
    """The chain as AGENTS.md writes it: `` `Shadow` → `Omega` `` and
    so on, with real arrows. The gate builds its expected pattern from
    this and the toggle builds its rewrites from it, so the two can
    never disagree about the spelling."""
    return " → ".join("`%s`" % n.capitalize() for n in names)
