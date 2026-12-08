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

Path normalization (one function, applied on both the claim and the
compare side): whitespace is stripped, trailing slashes and a leading
``./`` are dropped, and the whole-tree spellings ``.``, the empty
string and a bare ``/`` all map to the :data:`WHOLE_PROJECT` marker,
which overlaps every path on the same project (a whole-project claim
must conflict with everything, never nothing). Absolute paths and
``~``-relative paths are refused at record time: a claim path names a
repo-relative function path, and a checkout location on someone else's
machine is not one. Comparison is case-insensitive (casefold): the
same path is legitimately spelled two ways on a case-insensitive
filesystem, and a missed conflict is worse than a false positive; the
rare false positive on a case-sensitive checkout where two spellings
are genuinely different directories is accepted and recorded here.

Peer data is recorded unverified by default (the A2A surface carries
no authentication): a peer activity entry carries a ``verified`` flag,
False for a self-declared peer claim and True only for locally
initiated exchanges this instance witnessed itself or for a claim the
operator corroborated. Conflict detection reports peer-source
conflicts with their verified flag, and the intake protocol (robotnik
intake step 4) never narrows or halts on unverified peer data alone.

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

#: Universal whole-tree marker: ``.``, the empty string and a bare ``/``
#: all mean "the whole project", and such a claim must conflict with
#: every path on the same project rather than with nothing.
WHOLE_PROJECT = "<whole-project>"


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


def _validate_paths(paths: list[str] | tuple[str, ...]) -> None:
    """Refuse absolute and ``~``-relative paths at record time: a claim
    path names a repo-relative function path, and a checkout location on
    someone else's machine is not one (the module docstring records the
    normalization rules that apply to what is accepted)."""
    for p in paths:
        s = p.strip()
        if s.startswith("/") or s.startswith("~"):
            raise CoordRegistryError(
                "path %r must be repo-relative (function paths, not "
                "checkout locations)" % p)


def claim(task_id: str, project: str, paths: list[str] | tuple[str, ...]) -> dict:
    """Record this instance's claim of ``task_id`` on ``project`` over
    ``paths``. Claiming the same task again replaces the claim (that is
    how a PM narrows a claim to the non-overlapping remainder after a
    conflict); released claims stay in the file as history."""
    if not task_id or not project or not paths:
        raise CoordRegistryError("claim needs a task id, a project, and at least one path")
    _validate_paths(paths)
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
    verified: bool = False,
) -> dict:
    """Record one observed peer fact: an announce or query exchange this
    instance initiated, or an incoming peer claim that arrived as an
    A2A task. ``project``/``paths`` are optional structured fields; a
    peer activity entry that carries them participates in conflict
    detection, so a recorded incoming claim conflicts like a local one.

    ``verified`` is False for a self-declared peer claim (the A2A
    surface carries no authentication, so the peer name and the claim
    text are untrusted input) and True only for a fact this instance
    witnessed itself or that the operator corroborated; conflict
    detection reports the flag so the intake protocol can refuse to act
    on unverified data as authoritative."""
    if not peer or not summary:
        raise CoordRegistryError("peer activity needs a peer and a summary")
    if paths:
        _validate_paths(paths)
    reg = load_registry()
    entry = {
        "peer": peer,
        "event": event,
        "summary": summary,
        "reachable": bool(reachable),
        "verified": bool(verified),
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
    """Normalize one claim path for conflict comparison (the single
    normalization function, module docstring above): whitespace
    stripped, trailing slashes and a leading ``./`` dropped, whole-tree
    spellings mapped to :data:`WHOLE_PROJECT`, case-folded so the same
    path spelled two ways on a case-insensitive filesystem still
    conflicts."""
    p = path.strip()
    while len(p) > 1 and p.endswith("/"):
        p = p[:-1]
    if p.startswith("./"):
        p = p[2:]
    if p in ("", ".", "/"):
        return WHOLE_PROJECT
    return p.casefold()


def _paths_overlap(a: str, b: str) -> bool:
    """Equal, one a directory prefix of the other, or either the
    whole-project marker (a whole-tree claim overlaps every path)."""
    a, b = _norm(a), _norm(b)
    if a == WHOLE_PROJECT or b == WHOLE_PROJECT:
        return True
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def _overlap(mine: list[str], theirs: list[str]) -> list[str]:
    return sorted({p for p in mine for q in theirs if _paths_overlap(p, q)})


def detect_conflicts(task_id: str, project: str,
                     paths: list[str] | tuple[str, ...],
                     exclude_peer: str | None = None) -> list[dict]:
    """Claims and recorded peer activity that conflict with claiming
    ``task_id`` on ``project`` over ``paths``: same project plus at least
    one overlapping function path. This task's own existing claim never
    conflicts (re-claiming is how a claim is narrowed). For peers, only
    the most recent entry per peer that carries project and paths is
    considered, so one recorded claim cannot report as two. Peer-source
    conflicts carry the entry's ``verified`` flag: unverified peer data
    is recorded and surfaced, never acted on as authoritative.
    ``exclude_peer`` skips every entry from that peer: the CLI uses it
    right after ``record_peer_activity`` so a just-recorded peer claim
    is checked against everything else, never against itself."""
    if exclude_peer is not None and not exclude_peer:
        raise CoordRegistryError("exclude_peer must name a peer or be None")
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
        if peer == exclude_peer:
            # The peer whose claim was just recorded: checking its own
            # claim against itself reports a conflict that does not
            # exist, so the whole peer is skipped.
            seen_peers.add(peer)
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
                "verified": bool(e.get("verified", False)),
            })
    return conflicts
