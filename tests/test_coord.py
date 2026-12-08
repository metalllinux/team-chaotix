"""Tests for the coordination package (team/coord).

No model, no opencode session: peer exchanges go to an in-process fake
A2A server (the tests/test_a2a.py live_server pattern) and the
registry lives in a tmp dir via TEAM_COORD_DIR / TEAM_COORD_PEERS, the
same env-var pattern TEAM_RUNS_DIR already follows.
"""

from __future__ import annotations

import socket

import pytest
import yaml

from team.a2a import server as srv
from team.coord import (
    CoordRegistryError,
    active_claims,
    announce_to_peers,
    claim,
    detect_conflicts,
    load_peers,
    query_peers,
    record_peer_activity,
    release,
)
from team.coord.peers import PeersFileError
from team.coord.registry import registry_path


@pytest.fixture()
def coord_env(tmp_path, monkeypatch):
    """Registry and peers file in tmp dirs, so the real machine-local
    state (~/.config, .runs/) is never touched."""
    monkeypatch.setenv("TEAM_COORD_DIR", str(tmp_path / "coord"))
    monkeypatch.setenv("TEAM_COORD_PEERS", str(tmp_path / "peers.yaml"))
    return tmp_path


def _write_peers(path, peers: dict) -> None:
    path.write_text(yaml.safe_dump({"peers": peers}))


def _dead_port() -> int:
    """A port that was just free and now is again: bind, read the port,
    close. Nothing listens on it."""
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


@pytest.fixture()
def fake_peer(coord_env):
    """A live in-process A2A server standing in for one peer instance,
    configured as the only peer in the peers file."""
    calls: list[tuple[str, str]] = []

    def fake_runner(agent: str, context_id: str, brief: str) -> str:
        calls.append((agent, brief))
        return "peer ack: %s" % brief[:40]

    port, httpd = srv.start(port=0, runner=fake_runner)
    _write_peers(coord_env / "peers.yaml",
                 {"peer-a": "http://127.0.0.1:%d" % port})
    yield calls
    httpd.shutdown()
    srv.Handler.runner = None


# --- registry: claim, release, narrowing -------------------------------


def test_claim_release_cycle(coord_env):
    claim("TASK-9001", "proj-x", ["team/a2a/server.py"])
    (active,) = active_claims()
    assert active["task"] == "TASK-9001"
    assert active["project"] == "proj-x"
    assert active["paths"] == ["team/a2a/server.py"]
    assert active["state"] == "active"
    # Claiming again replaces the entry: narrowing is re-claiming.
    claim("TASK-9001", "proj-x", ["team/a2a/client.py"])
    (active,) = active_claims()
    assert active["paths"] == ["team/a2a/client.py"]
    released = release("TASK-9001")
    assert released["state"] == "released"
    assert active_claims() == []
    # Releasing a released claim is idempotent.
    assert release("TASK-9001")["state"] == "released"
    # The registry file is the only thing in the coord dir: the atomic
    # tmp file never lingers.
    assert [p.name for p in registry_path().parent.iterdir()] == ["registry.json"]


def test_release_unknown_task_is_a_real_error(coord_env):
    with pytest.raises(CoordRegistryError):
        release("TASK-NONE")


# --- conflict rule -------------------------------------------------------


def test_conflicts_same_project_overlapping_paths(coord_env):
    claim("TASK-9001", "proj-x", ["team/a2a/"])
    hit = detect_conflicts("TASK-9002", "proj-x", ["team/a2a/server.py"])
    assert len(hit) == 1
    assert hit[0]["source"] == "claim"
    assert hit[0]["task"] == "TASK-9001"
    assert "team/a2a/server.py" in hit[0]["overlap"]


def test_no_conflict_same_project_disjoint_paths(coord_env):
    claim("TASK-9001", "proj-x", ["team/a2a/"])
    assert detect_conflicts("TASK-9002", "proj-x", ["team/graph/"]) == []


def test_no_conflict_different_projects(coord_env):
    claim("TASK-9001", "proj-x", ["team/a2a/server.py"])
    assert detect_conflicts("TASK-9002", "proj-y", ["team/a2a/server.py"]) == []


def test_own_claim_and_released_claims_never_conflict(coord_env):
    claim("TASK-9001", "proj-x", ["team/a2a/"])
    # This task's own claim is what a narrowing re-claims.
    assert detect_conflicts("TASK-9001", "proj-x", ["team/a2a/"]) == []
    release("TASK-9001")
    # A released claim no longer blocks anybody.
    assert detect_conflicts("TASK-9002", "proj-x", ["team/a2a/"]) == []


def test_recorded_peer_claim_conflicts_like_a_local_one(coord_env):
    record_peer_activity("peer-a", "claims TASK-8000 on proj-x",
                         event="observation", project="proj-x",
                         paths=["team/a2a/server.py"])
    hit = detect_conflicts("TASK-9002", "proj-x", ["team/a2a/"])
    assert len(hit) == 1
    assert hit[0]["source"] == "peer"
    assert hit[0]["peer"] == "peer-a"
    # A peer entry without structured paths is an observation, not a claim.
    record_peer_activity("peer-b", "alive", event="query")
    assert detect_conflicts("TASK-9003", "proj-y", ["team/graph/"]) == []


# --- peers loader --------------------------------------------------------


def test_peers_absent_or_empty_file_is_zero_peers(coord_env):
    assert load_peers() == []
    (coord_env / "peers.yaml").write_text("")
    assert load_peers() == []
    _write_peers(coord_env / "peers.yaml", {})
    assert load_peers() == []


def test_peers_entries_load_in_file_order(coord_env):
    _write_peers(coord_env / "peers.yaml",
                 {"first": "http://10.0.0.1:4100", "second": "http://10.0.0.2:4100"})
    assert load_peers() == [
        {"name": "first", "url": "http://10.0.0.1:4100"},
        {"name": "second", "url": "http://10.0.0.2:4100"},
    ]


def test_peers_malformed_file_is_a_real_error(coord_env):
    (coord_env / "peers.yaml").write_text("- one\n- two\n")
    with pytest.raises(PeersFileError):
        load_peers()
    _write_peers(coord_env / "peers.yaml", {"peer": None})
    with pytest.raises(PeersFileError):
        load_peers()


# --- peer exchanges over the fake A2A server ----------------------------


def test_query_peers_reaches_peer_robotnik_and_records(coord_env, fake_peer):
    entries = query_peers()
    assert len(entries) == 1
    assert entries[0]["peer"] == "peer-a"
    assert entries[0]["event"] == "query"
    assert entries[0]["reachable"] is True
    assert entries[0]["task_id"]
    # The exchange is an ordinary A2A task addressed to the peer's
    # robotnik, carrying the query brief.
    agent, brief = fake_peer[0]
    assert agent == "robotnik"
    assert "coordination query" in brief


def test_announce_sends_the_claim_and_records(coord_env, fake_peer):
    claim("TASK-9001", "proj-x", ["team/a2a/server.py", "team/coord/"])
    entries = announce_to_peers("TASK-9001")
    assert len(entries) == 1
    assert entries[0]["event"] == "announce"
    assert entries[0]["reachable"] is True
    agent, brief = fake_peer[0]
    assert agent == "robotnik"
    assert "TASK-9001" in brief
    assert "proj-x" in brief
    assert "team/a2a/server.py" in brief


def test_announce_without_claim_is_a_real_error(coord_env, fake_peer):
    with pytest.raises(CoordRegistryError):
        announce_to_peers("TASK-UNCLAIMED")


def test_unreachable_peer_recorded_never_raised(coord_env):
    _write_peers(coord_env / "peers.yaml",
                 {"down-peer": "http://127.0.0.1:%d" % _dead_port()})
    entries = query_peers()
    assert len(entries) == 1
    assert entries[0]["peer"] == "down-peer"
    assert entries[0]["reachable"] is False
    assert "unreachable" in entries[0]["summary"]
    # The observation is in the registry, ready for the planning doc.
    from team.coord import peer_activity
    assert peer_activity()[-1]["reachable"] is False


def test_zero_peers_is_a_no_op(coord_env):
    # No peers file at all: today's single-team behaviour.
    assert query_peers() == []
    claim("TASK-9001", "proj-x", ["team/a2a/server.py"])
    assert announce_to_peers("TASK-9001") == []
    assert active_claims()[0]["task"] == "TASK-9001"
