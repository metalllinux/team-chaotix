"""Machine-local coordination registry for Team Chaotix.

One JSON file holds this instance's own claims (which task, on which
project, over which function/scope paths, in which state) and the peer
activity it has observed (which peer said what, and when). The registry
is live machine-local state at ``<TEAM_DIR>/.runs/coordination/
registry.json`` (inside the gitignored ``.runs/`` tree), overridable
with ``TEAM_COORD_DIR`` so tests and the CLI can point it at a tmp
dir. It is never committed.

Conflict rule (planning/docs/TASK-0042): a claim conflicts with
another claim, or with recorded peer activity that names a project
and paths, when the project is the same and any function path
overlaps. Two paths overlap when one equals the other or one is a
directory prefix of the other, so a claim on ``team/a2a/`` conflicts
with a peer's ``team/a2a/server.py`` while disjoint paths never do.

Every write is atomic (a tmp file in the same directory plus
``os.replace``), so a reader never sees a half-written registry. One
PM instance runs per machine, so there is no cross-process locking.
stdlib only.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from team.roster import team_dir

#: Entries carry a state field so a later stale-claim reaper (deferred,
#: planning/docs/TASK-0042) can tell active work from closed work.
STATE_ACTIVE = "active"
STATE_RELEASED = "released"


class CoordRegistryError(RuntimeError):
    """A real registry error: unreadable file, or a verb with no target."""


def registry_path() -> Path:
    """The registry file: ``TEAM_COORD_DIR/registry.json`` when the env
    var is set, else ``<TEAM_DIR>/.runs/coordination/registry.json``.
    Read at call time so a test can retarget by setting the env var."""
    env = os.environ.get("TEAM_COORD_DIR", "")
    if env:
        return Path(env) / "registry.json"
    return team_dir() / ".runs" / "coordination" / "registry.json"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _empty() -> dict:
    return {"version": 1, "claims": [], "peer_activity": []}


def load_registry() -> dict:
    """Read the registry; a missing file is the empty registry. A file
    that exists but does not parse is a real error, never a silent
    reset (the registry is this instance's coordination memory)."""
    path = registry_path()
    if not path.is_file():
        return _empty()
    try:
        data = json.loads(path.read_text())
    except (json.JSONDecodeError, OSError) as e:
        raise CoordRegistryError("registry unreadable at %s: %s" % (path, e)) from e
    if not isinstance(data, dict):
        raise CoordRegistryError("registry at %s is not a JSON object" % path)
    data.setdefault("version", 1)
    data.setdefault("claims", [])
    data.setdefault("peer_activity", [])
    return data


def save_registry(reg: dict) -> None:
    """Write the registry atomically: a tmp file in the same directory,
    then ``os.replace``. The tmp file is removed on failure."""
    path = registry_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name("%s.%d.tmp" % (path.name, os.getpid()))
    try:
        tmp.write_text(json.dumps(reg, indent=2) + "\n")
        os.replace(tmp, path)
    except OSError:
        tmp.unlink(missing_ok=True)
        raise


def claim(task_id: str, project: str, paths: list[str] | tuple[str, ...]) -> dict:
    """Record this instance's claim of ``task_id`` on ``project`` over
    ``paths``. Claiming the same task again replaces the claim (that is
    how a PM narrows a claim to the non-overlapping remainder after a
    conflict); released claims stay in the file as history."""
    if not task_id or not project or not paths:
        raise CoordRegistryError("claim needs a task id, a project, and at least one path")
    reg = load_registry()
    entry = {
        "task": task_id,
        "project": project,
        "paths": list(paths),
        "state": STATE_ACTIVE,
        "claimed_at": _now(),
        "released_at": None,
    }
    reg["claims"] = [c for c in reg["claims"] if c.get("task") != task_id]
    reg["claims"].append(entry)
    save_registry(reg)
    return entry


def release(task_id: str) -> dict:
    """Mark this instance's claim on ``task_id`` released. Releasing an
    already-released claim is a no-op; a task with no recorded claim is
    a real error, because a release nobody claimed means the caller is
    working from a stale copy of the plan."""
    reg = load_registry()
    for c in reg["claims"]:
        if c.get("task") == task_id:
            if c.get("state") != STATE_RELEASED:
                c["state"] = STATE_RELEASED
                c["released_at"] = _now()
                save_registry(reg)
            return c
    raise CoordRegistryError("no claim recorded for %s" % task_id)


def active_claims() -> list[dict]:
    return [c for c in load_registry()["claims"] if c.get("state") == STATE_ACTIVE]


def peer_activity() -> list[dict]:
    return list(load_registry()["peer_activity"])


def record_peer_activity(
    peer: str,
    summary: str,
    event: str = "observation",
    reachable: bool = True,
    task_id: str | None = None,
    project: str | None = None,
    paths: list[str] | tuple[str, ...] | None = None,
) -> dict:
    """Record one observed peer fact: an announce or query exchange this
    instance initiated, or an incoming peer claim that arrived as an
    A2A task. ``project``/``paths`` are optional structured fields; a
    peer activity entry that carries them participates in conflict
    detection, so a recorded incoming claim conflicts like a local one."""
    if not peer or not summary:
        raise CoordRegistryError("peer activity needs a peer and a summary")
    reg = load_registry()
    entry = {
        "peer": peer,
        "event": event,
        "summary": summary,
        "reachable": bool(reachable),
        "recorded_at": _now(),
    }
    if task_id:
        entry["task_id"] = task_id
    if project:
        entry["project"] = project
    if paths:
        entry["paths"] = list(paths)
    reg["peer_activity"].append(entry)
    save_registry(reg)
    return entry


def _norm(path: str) -> str:
    p = path.strip()
    while len(p) > 1 and p.endswith("/"):
        p = p[:-1]
    return p


def _paths_overlap(a: str, b: str) -> bool:
    """Equal, or one is a directory prefix of the other."""
    a, b = _norm(a), _norm(b)
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def _overlap(mine: list[str], theirs: list[str]) -> list[str]:
    return sorted({p for p in mine for q in theirs if _paths_overlap(p, q)})


def detect_conflicts(task_id: str, project: str,
                     paths: list[str] | tuple[str, ...]) -> list[dict]:
    """Claims and recorded peer activity that conflict with claiming
    ``task_id`` on ``project`` over ``paths``: same project plus at least
    one overlapping function path. This task's own existing claim never
    conflicts (re-claiming is how a claim is narrowed). For peers, only
    the most recent entry per peer that carries project and paths is
    considered, so one recorded claim cannot report as two."""
    conflicts: list[dict] = []
    for c in active_claims():
        if c.get("task") == task_id or c.get("project") != project:
            continue
        hit = _overlap(paths, c.get("paths", []))
        if hit:
            conflicts.append({
                "source": "claim",
                "task": c["task"],
                "project": project,
                "paths": c.get("paths", []),
                "overlap": hit,
            })
    seen_peers: set[str] = set()
    for e in reversed(peer_activity()):
        peer = e.get("peer", "")
        if peer in seen_peers or e.get("project") != project:
            continue
        if not e.get("paths"):
            # No structured claim on this entry; older entries for the
            # same peer may carry one, so do not mark the peer seen.
            continue
        seen_peers.add(peer)
        hit = _overlap(paths, e["paths"])
        if hit:
            conflicts.append({
                "source": "peer",
                "peer": peer,
                "project": project,
                "paths": e["paths"],
                "overlap": hit,
            })
    return conflicts
