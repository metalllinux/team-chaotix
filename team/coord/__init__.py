"""Multi-team coordination for Team Chaotix (AGENTS.md section 15).

Coordination is awareness only (planning/docs/TASK-0042): a
machine-local registry of this instance's claims and observed peer
activity, plus announce/query exchanges that ride the existing A2A
surface. An exchange is an ordinary A2A task addressed to the peer's
``@robotnik`` over the existing JSON-RPC protocol; no second service
exists and the A2A server is not modified. The local side of every
exchange is plain python with no model call and no opencode session;
the peer side spends one robotnik session on its single inference
slot per exchange.

An unreachable or unconfigured peer is recorded as such in the
registry and never raises: peer awareness does not block a task. Zero
configured peers is a no-op, exactly today's single-team operation.
"""

from __future__ import annotations

import os

from team.a2a.client import A2AClient
from team.coord.peers import PeersFileError, load_peers, peers_path
from team.coord.registry import (
    CoordRegistryError,
    STATE_ACTIVE,
    active_claims,
    claim,
    detect_conflicts,
    load_registry,
    peer_activity,
    record_peer_activity,
    registry_path,
    release,
)

#: How long a coordination exchange waits on the wire before the peer
#: is recorded unreachable. Short on purpose: awareness must not turn
#: into a blocking wait on another team's machine.
COORD_TIMEOUT = 10.0


def self_name() -> str:
    """This instance's name in coordination exchanges:
    ``TEAM_COORD_NAME`` when set, else the A2A server's advertised team
    name. The constant is imported lazily from
    ``team.a2a.server.TEAM_NAME`` so a deployment that renames the team
    changes the coordination name with it (and so importing this
    package does not pull the whole HTTP server at import time)."""
    env = os.environ.get("TEAM_COORD_NAME", "")
    if env:
        return env
    from team.a2a.server import TEAM_NAME
    return TEAM_NAME


def _exchange(peer: dict[str, str], brief: str, event: str) -> dict:
    """Send one A2A task to the peer's ``@robotnik`` and record the
    exchange. Reachable or not, the registry entry is the result; this
    never raises for a peer that is down, misconfigured, or unknown."""
    client = A2AClient(peer["url"], timeout=COORD_TIMEOUT)
    try:
        task = client.send("robotnik", brief)
        # Locally initiated and locally witnessed: the exchange entry is
        # a fact about our own send, so it is verified by construction
        # (unlike a self-declared incoming peer claim).
        return record_peer_activity(
            peer["name"],
            "%s sent (A2A task %s)" % (event, task.get("id", "?")),
            event=event,
            reachable=True,
            verified=True,
            task_id=task.get("id"),
        )
    except Exception as e:  # unreachable peer is an observation, not an error
        return record_peer_activity(
            peer["name"],
            "%s unreachable: %s" % (event, e),
            event=event,
            reachable=False,
            verified=True,
        )


def announce_to_peers(task_id: str) -> list[dict]:
    """Announce this instance's claim on ``task_id`` to every
    configured peer, as A2A tasks to each peer's ``@robotnik``. The
    claim must exist in the local registry. Returns the recorded
    registry entries, one per peer, in peers-file order; empty with
    zero peers configured."""
    entry = None
    for c in active_claims():
        if c.get("task") == task_id:
            entry = c
            break
    if entry is None:
        raise CoordRegistryError(
            "no active claim for %s; scripts/coord claim it first" % task_id)
    brief = ("coordination announce from %s: %s claims %s over %s. "
             "Record this claim in your coordination registry; no reply "
             "is needed." % (self_name(), task_id, entry["project"],
                             ", ".join(entry["paths"])))
    return [_exchange(p, brief, "announce") for p in load_peers()]


def query_peers() -> list[dict]:
    """Ask every configured peer what its team is working on, as A2A
    tasks to each peer's ``@robotnik``. Replies arrive asynchronously
    as incoming A2A tasks to this instance's own ``@robotnik`` and are
    recorded with :func:`record_peer_activity` (the PM does that with
    ``scripts/coord record-peer``). Returns the recorded registry
    entries, one per peer; empty with zero peers configured."""
    brief = ("coordination query from %s: list your active claims, one "
             "per line, as: task, project, function paths." % self_name())
    return [_exchange(p, brief, "query") for p in load_peers()]


__all__ = [
    "PeersFileError",
    "CoordRegistryError",
    "STATE_ACTIVE",
    "active_claims",
    "announce_to_peers",
    "claim",
    "detect_conflicts",
    "load_peers",
    "load_registry",
    "peer_activity",
    "peers_path",
    "query_peers",
    "record_peer_activity",
    "registry_path",
    "release",
    "self_name",
]
