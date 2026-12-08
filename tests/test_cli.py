"""CLI-level tests: the real scripts, not simulations of them.

TASK-0042 fix round: the riskiest new code is the CLIs themselves (git
mutation plus rollback in ``scripts/agent-toggle``; argv handling and
conflict output in ``scripts/coord``), so the suite runs the shipped
commands as subprocesses.

``scripts/coord`` runs against a tmp ``TEAM_COORD_DIR`` /
``TEAM_COORD_PEERS`` (the registry never touches the machine-local
state). ``scripts/agent-toggle`` runs inside a tmp ``git clone
--no-local`` of this repository, with a local git identity and
``commit.gpgsign=false`` set INSIDE the clone only: never globally,
never on the real checkout. The clone's own copy of the script is what
runs, so the toggle operates on the clone, never on the real tree.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from team.roster import REVIEW_CHAIN, chain_str

REPO_ROOT = Path(__file__).resolve().parent.parent
COORD = REPO_ROOT / "scripts" / "coord"


# --- scripts/coord --------------------------------------------------------


def run_coord(tmp_path, *args) -> subprocess.CompletedProcess:
    """Run the real CLI against tmp machine-local state."""
    env = dict(os.environ,
               TEAM_COORD_DIR=str(tmp_path / "coord"),
               TEAM_COORD_PEERS=str(tmp_path / "peers.yaml"))
    return subprocess.run([sys.executable, str(COORD), *args],
                          env=env, capture_output=True, text=True)


def test_coord_cli_claim_and_release(tmp_path):
    r = run_coord(tmp_path, "claim", "TASK-1", "proj-x", "team/a2a/")
    assert r.returncode == 0, r.stderr
    assert "claimed TASK-1 on proj-x over: team/a2a/" in r.stdout
    assert "no conflicts in the local registry" in r.stdout
    r = run_coord(tmp_path, "release", "TASK-1")
    assert r.returncode == 0, r.stderr
    assert "released TASK-1" in r.stdout


def test_coord_cli_refuses_absolute_paths(tmp_path):
    # A checkout location is not a function path: refused, not silently
    # recorded as a claim that conflicts with nothing.
    r = run_coord(tmp_path, "claim", "TASK-9", "proj-x", "/home/u/repo")
    assert r.returncode == 1
    assert "repo-relative" in r.stderr


def test_coord_cli_peers_with_no_file(tmp_path):
    r = run_coord(tmp_path, "peers")
    assert r.returncode == 0, r.stderr
    assert "no peers configured" in r.stdout


def test_coord_cli_record_peer_reports_real_conflicts_not_itself(tmp_path):
    # The TASK-0042 fix-round pin: recording a peer's claim and then
    # checking conflicts against it must report a conflict with this
    # instance's own overlapping claim (real) and never a conflict with
    # the peer it just recorded (the old self-conflict).
    r = run_coord(tmp_path, "claim", "TASK-1", "proj-x", "team/a2a/")
    assert r.returncode == 0, r.stderr
    r = run_coord(tmp_path, "record-peer", "other-instance",
                  "TASK-2 on proj-x", "--project", "proj-x",
                  "--paths", "team/a2a/server.py")
    assert r.returncode == 0, r.stderr
    assert "recorded peer other-instance" in r.stdout
    # Unverified input is labelled as such, for awareness only.
    assert "unverified peer claim" in r.stdout
    assert "never acted on as authoritative" in r.stdout
    # The real conflict, with this instance's own claim.
    assert "conflict with task TASK-1" in r.stdout
    # The self-conflict the old code printed.
    assert "conflict with peer other-instance" not in r.stdout


def test_coord_cli_record_peer_clean_claim_reports_nothing(tmp_path):
    r = run_coord(tmp_path, "record-peer", "clean-peer",
                  "TASK-3 on proj-y", "--project", "proj-y",
                  "--paths", "ui/")
    assert r.returncode == 0, r.stderr
    assert "recorded peer clean-peer" in r.stdout
    assert "conflict" not in r.stdout


# --- scripts/agent-toggle -------------------------------------------------


def tmp_clone(tmp_path: Path) -> Path:
    """A throwaway clone of this repository with a local identity.

    ``--no-local`` so the clone is a real object copy, not hardlinks
    into the working repository. The identity and the signing switch
    are set inside the clone only: the real checkout's global GPG
    signing is never touched.
    """
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "--no-local", str(REPO_ROOT), str(clone)],
                   check=True, capture_output=True)
    for key, value in (
        ("user.name", "Selftest Toggle"),
        ("user.email", "selftest@invalid"),
        ("commit.gpgsign", "false"),
    ):
        subprocess.run(["git", "-C", str(clone), "config", key, value],
                       check=True, capture_output=True)
    return clone


def run_toggle(clone: Path, *args) -> subprocess.CompletedProcess:
    """Run the clone's own copy of the toggle, so its mutations land in
    the clone. TEAM_DIR is pinned to the clone so an inherited value
    from the outer test process cannot misdirect the gate."""
    env = dict(os.environ, TEAM_DIR=str(clone))
    return subprocess.run(
        [sys.executable, str(clone / "scripts" / "agent-toggle"), *args],
        env=env, cwd=str(clone), capture_output=True, text=True)


def git(clone: Path, *args) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(clone), *args],
                         capture_output=True, text=True)


def test_toggle_round_trip_in_tmp_clone(tmp_path):
    # The shipped CLI, not a hand-performed simulation of it: disable
    # omochao (gate green, committed, chains rewritten everywhere
    # including robotnik.md's un-backticked diagram), then enable it
    # back, with the tree exactly restored at both ends.
    clone = tmp_clone(tmp_path)
    pre = git(clone, "rev-parse", "HEAD").stdout.strip()

    r = run_toggle(clone, "disable", "omochao", "--reason", "round trip")
    assert r.returncode == 0, r.stderr
    assert "disabled omochao" in r.stdout
    # The disable landed as its own commit, and the tree is clean.
    assert "chore(agents): disable omochao" \
        in git(clone, "log", "-1", "--format=%s").stdout
    assert git(clone, "status", "--porcelain").stdout.strip() == ""
    # The agent file is parked; the allows, the AGENTS.md chain, and
    # robotnik.md's cycle diagram all follow.
    assert (clone / ".opencode" / "agents.disabled" / "omochao.md").is_file()
    robotnik = (clone / ".opencode" / "agents" / "robotnik.md").read_text()
    assert '"omochao": allow' not in robotnik
    agents_md = (clone / "AGENTS.md").read_text()
    enabled_chain = [a for a in REVIEW_CHAIN if a != "omochao"]
    assert chain_str(enabled_chain) in agents_md
    assert "Omochao → Big" not in robotnik  # the diagram followed too

    r = run_toggle(clone, "enable", "omochao", "--reason", "round trip")
    assert r.returncode == 0, r.stderr
    assert git(clone, "status", "--porcelain").stdout.strip() == ""
    # Tree restored exactly: no diff against the pre-round-trip state.
    assert git(clone, "diff", pre, "HEAD").stdout == ""
    assert (clone / ".opencode" / "agents" / "omochao.md").is_file()
    assert not (clone / ".opencode" / "agents.disabled").exists()


def test_toggle_rollback_restores_the_tree(tmp_path):
    # The other half of the hardening: a toggle that dies after its
    # first mutation (here, AGENTS.md has drifted so the chain rewrite
    # refuses) leaves the tree exactly as it found it, with nothing
    # staged and nothing committed. There is no `git reset --hard` to
    # destroy anything; only the toggle's own touched files are
    # restored.
    clone = tmp_clone(tmp_path)
    # Drift the backticked chain in AGENTS.md and commit the drift, so
    # the toggle's fail-closed chain rewrite is what dies.
    agents_md = clone / "AGENTS.md"
    full = chain_str(list(REVIEW_CHAIN))
    drifted = chain_str([a for a in REVIEW_CHAIN if a != "omega"])
    assert full in agents_md.read_text()
    agents_md.write_text(agents_md.read_text().replace(full, drifted))
    git(clone, "commit", "-am", "drift the chain for the rollback test")
    head = git(clone, "rev-parse", "HEAD").stdout.strip()

    r = run_toggle(clone, "disable", "omega", "--reason", "rollback test")
    assert r.returncode == 1
    assert "does not carry the current enabled chain" in r.stderr
    # Restored: clean porcelain, no staged rename, no new commit past
    # the drift commit, the allow line back, the file back in the
    # enabled directory.
    assert git(clone, "status", "--porcelain").stdout.strip() == ""
    assert git(clone, "rev-parse", "HEAD").stdout.strip() == head
    assert (clone / ".opencode" / "agents" / "omega.md").is_file()
    robotnik = (clone / ".opencode" / "agents" / "robotnik.md").read_text()
    assert '"omega": allow' in robotnik


@pytest.mark.parametrize("action,name,needle", [
    ("disable", "robotnik", "cannot be disabled"),
    ("disable", "amy", "cannot be disabled"),
    ("disable", "tails", "cannot be disabled"),
    ("disable", "nobody", "not in the known roster"),
    ("enable", "omochao", "is not disabled"),
])
def test_toggle_refusals_in_tmp_clone(tmp_path, action, name, needle):
    clone = tmp_clone(tmp_path)
    r = run_toggle(clone, action, name, "--reason", "refusal matrix")
    assert r.returncode == 1
    assert needle in r.stderr
    # A refused toggle mutated nothing at all.
    assert git(clone, "status", "--porcelain").stdout.strip() == ""


def test_toggle_dry_run_changes_nothing(tmp_path):
    clone = tmp_clone(tmp_path)
    r = run_toggle(clone, "disable", "omochao", "--dry-run")
    assert r.returncode == 0, r.stderr
    assert "dry run" in r.stdout
    assert "Nothing changed." in r.stdout
    assert git(clone, "status", "--porcelain").stdout.strip() == ""
