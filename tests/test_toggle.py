"""Config-gate simulations for the agent toggle (case-tree method).

Every test builds a throwaway case tree under ``tmp_path`` by copying
the gate's inputs out of the real tree (the agents directories,
AGENTS.md, the planning template, and the A2A server file the gate
reads), mutates the copy, and runs ``tests/config_gate.py`` against it
with ``TEAM_DIR``. The real tree is never mutated. This is the
TASK-0041 case-tree method, widened for the derived roster: the
gate's inputs are minimal, so the copy is too.

The disable simulation mirrors what ``scripts/agent-toggle`` performs:
move the file into ``.opencode/agents.disabled/``, drop robotnik's
allow line, and rewrite the AGENTS.md review chain when the agent is a
reviewer. Anything less is drift, and the gate must fail on it.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from team.roster import DELEGATOR, REVIEW_CHAIN, chain_str

REPO_ROOT = Path(__file__).resolve().parent.parent
GATE = REPO_ROOT / "tests" / "config_gate.py"

#: A maximal run of backticked names joined by arrows, i.e. how AGENTS.md
#: writes a chain. Used to pin the fixed-sequence line of a case tree to
#: that tree's enabled chain.
CHAIN_RUN = re.compile(r"`[A-Z][a-z]+`(?:\s*→\s*`[A-Z][a-z]+`)+")


def reviewers_in_tree(tree: Path) -> list[str]:
    """The review chain as the case tree currently runs it: the fixed
    order filtered to the agents still enabled in the tree."""
    enabled = {p.stem for p in (tree / ".opencode" / "agents").glob("*.md")}
    return [a for a in REVIEW_CHAIN if a in enabled]


def case_tree(tmp_path: Path) -> Path:
    """A minimal copy of the gate's input set, safe to mutate. The
    fixed-sequence line of the copied AGENTS.md is pinned to the tree's
    enabled chain, so the tree is self-consistent even while the real
    AGENTS.md chain is mid-landing (the WI-3..WI-5 window: the gate
    anchors on that line alone)."""
    tree = tmp_path / "case"
    for src, dst in (
        (REPO_ROOT / ".opencode" / "agents", tree / ".opencode" / "agents"),
        (REPO_ROOT / "AGENTS.md", tree / "AGENTS.md"),
        (REPO_ROOT / "planning" / "templates" / "planning-doc.md",
         tree / "planning" / "templates" / "planning-doc.md"),
        (REPO_ROOT / "team" / "a2a" / "server.py",
         tree / "team" / "a2a" / "server.py"),
    ):
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)
    (tree / ".opencode" / "agents.disabled").mkdir(parents=True)
    agents_md = tree / "AGENTS.md"
    full = chain_str(reviewers_in_tree(tree))
    lines = [CHAIN_RUN.sub(full, ln) if "fixed sequence" in ln else ln
             for ln in agents_md.read_text().splitlines(True)]
    agents_md.write_text("".join(lines))
    return tree


def run_gate(tree: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ, TEAM_DIR=str(tree))
    return subprocess.run([sys.executable, str(GATE)], env=env,
                          capture_output=True, text=True)


def move_out(tree: Path, name: str) -> None:
    """Park an agent file in the disabled directory."""
    agents = tree / ".opencode" / "agents"
    disabled = tree / ".opencode" / "agents.disabled"
    shutil.move(str(agents / f"{name}.md"), str(disabled / f"{name}.md"))


def drop_allow(tree: Path, name: str) -> None:
    """Remove the ``"<name>": allow`` line from robotnik's task block."""
    robotnik = tree / ".opencode" / "agents" / f"{DELEGATOR}.md"
    lines = [ln for ln in robotnik.read_text().splitlines(True)
             if f'"{name}": allow' not in ln]
    robotnik.write_text("".join(lines))


def rewrite_chain(tree: Path, before: list[str], after: list[str]) -> None:
    """Rewrite the AGENTS.md review chain the way agent-toggle does: a
    whole-file replace of the backticked chain string, which hits the
    section-3 fixed-sequence line, the section-3 single-chain line, and
    the section-18 cycle parenthetical."""
    agents_md = tree / "AGENTS.md"
    text = agents_md.read_text()
    assert chain_str(before) in text, "case tree chain is not the enabled chain"
    agents_md.write_text(text.replace(chain_str(before), chain_str(after)))


def test_unchanged_tree_passes(tmp_path):
    tree = case_tree(tmp_path)
    r = run_gate(tree)
    assert r.returncode == 0, r.stderr


def test_disabled_worker_passes(tmp_path):
    # A non-reviewer disable: the file moves, the allow line drops, and
    # the chain is untouched because the agent is not in it.
    tree = case_tree(tmp_path)
    move_out(tree, "knuckles")
    drop_allow(tree, "knuckles")
    r = run_gate(tree)
    assert r.returncode == 0, r.stderr
    # The derived roster saw the move: one agent parked, one fewer enabled.
    assert "1 disabled" in r.stdout


def test_disabled_reviewer_passes_with_chain_rewrite(tmp_path):
    # A reviewer disable must rewrite the AGENTS.md chain to the enabled
    # chain, or the gate fails (see test_chain_drift below).
    tree = case_tree(tmp_path)
    before = reviewers_in_tree(tree)
    move_out(tree, "omega")
    drop_allow(tree, "omega")
    after = [a for a in before if a != "omega"]
    rewrite_chain(tree, before, after)
    r = run_gate(tree)
    assert r.returncode == 0, r.stderr


def test_unknown_agent_fails(tmp_path):
    # A file in a roster directory whose name is not in the known
    # roster: union too big.
    tree = case_tree(tmp_path)
    shutil.copy2(tree / ".opencode" / "agents" / "espio.md",
                 tree / ".opencode" / "agents" / "metalsonic.md")
    r = run_gate(tree)
    assert r.returncode == 1
    assert "roster mismatch" in r.stderr


def test_agent_missing_from_both_dirs_fails(tmp_path):
    # An agent deleted from the enabled directory and parked nowhere:
    # union too small.
    tree = case_tree(tmp_path)
    (tree / ".opencode" / "agents" / "espio.md").unlink()
    r = run_gate(tree)
    assert r.returncode == 1
    assert "roster mismatch" in r.stderr


def test_chain_drift_fails(tmp_path):
    # The AGENTS.md chain disagrees with the enabled roster: a disable
    # that moved the file but never rewrote the chain, or a hand edit.
    tree = case_tree(tmp_path)
    before = reviewers_in_tree(tree)
    drifted = list(before)
    drifted[-2:] = drifted[-2:][::-1]  # swap the last two reviewers
    rewrite_chain(tree, before, drifted)
    r = run_gate(tree)
    assert r.returncode == 1
    assert "review chain" in r.stderr


def test_dead_allow_fails(tmp_path):
    # The allow line stayed in robotnik's task block for an agent that
    # is disabled: a dispatch to an agent that cannot run.
    tree = case_tree(tmp_path)
    move_out(tree, "knuckles")
    r = run_gate(tree)
    assert r.returncode == 1
    assert "task allows" in r.stderr


def test_omochao_disable_simulation(tmp_path, monkeypatch):
    # The full omochao disable: the file moves, the allow line drops, the
    # chain rewrites to the enabled reviewers, the gate passes on the
    # derived roster, and the cycle built from that tree omits the
    # compliance stage (WI-4).
    tree = case_tree(tmp_path)
    before = reviewers_in_tree(tree)
    assert "omochao" in before
    move_out(tree, "omochao")
    drop_allow(tree, "omochao")
    after = [a for a in before if a != "omochao"]
    rewrite_chain(tree, before, after)
    r = run_gate(tree)
    assert r.returncode == 0, r.stderr

    monkeypatch.setenv("TEAM_DIR", str(tree))
    monkeypatch.setenv("TEAM_RUNS_DIR", str(tmp_path))
    from team.graph.cycle import run_cycle

    calls: list[str] = []

    def runner(agent: str, task_id: str, brief: str) -> str:
        calls.append(agent)
        return f"[{agent}] done\nVERDICT: PASS"

    final = run_cycle("TASK-X", "planning/docs/TASK-X-x.md",
                      runner=runner, thread_id="ctx-omochao-disabled")
    assert final["stage"] == "archive"
    assert "review_omochao" not in final["stage_history"]
    assert "omochao" not in calls
    # The rest of the chain ran in order.
    assert final["stage_history"] == [
        "intake", "plan", "implement",
        "review_shadow", "review_omega", "review_big", "review_charmy",
        "docs", "release", "archive",
    ]
