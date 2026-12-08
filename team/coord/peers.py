"""Peers loader for multi-team coordination.

The peers file names every other Team Chaotix instance this one knows,
one entry per peer: a name plus that peer's A2A base URL. The rendered
file is machine-local, at ``~/.config/team-chaotix/coordination/
peers.yaml``, copied from the in-repo template
``team/coord/peers.yaml.template`` (the same rendered-config convention
as the agentgateway template, AGENTS.md section 15) and overridable with
``TEAM_COORD_PEERS`` so tests can point at a tmp file.

An absent or empty file means zero peers, this instance's default
state: single-team operation, every peer exchange a no-op. A file that
exists but is malformed is a real error, never a silent zero, because
a misread peers file would have the instance work a shared project
while believing nobody else exists.

PyYAML is this module's only non-stdlib import, and it is already a
declared dependency of the team package (team/requirements.txt).
"""

from __future__ import annotations

import os
from pathlib import Path

import yaml


class PeersFileError(RuntimeError):
    """The peers file exists but does not hold the expected shape."""


def peers_path() -> Path:
    """The rendered peers file: ``TEAM_COORD_PEERS`` when set, else
    ``~/.config/team-chaotix/coordination/peers.yaml``. Read at call
    time so a test can retarget by setting the env var."""
    env = os.environ.get("TEAM_COORD_PEERS", "")
    if env:
        return Path(env)
    return Path.home() / ".config" / "team-chaotix" / "coordination" / "peers.yaml"


def load_peers() -> list[dict[str, str]]:
    """The configured peers as ``[{"name": ..., "url": ...}, ...]`` in
    file order. Absent or empty file, zero entries. Malformed file
    raises :class:`PeersFileError` naming the path."""
    path = peers_path()
    if not path.is_file():
        return []
    try:
        data = yaml.safe_load(path.read_text())
    except yaml.YAMLError as e:
        raise PeersFileError("peers file does not parse (%s): %s" % (path, e)) from e
    if data is None:
        return []
    if not isinstance(data, dict) or not isinstance(data.get("peers", {}), dict):
        raise PeersFileError(
            "peers file %s must be a top-level mapping with a 'peers:' "
            "mapping of peer name to A2A base URL" % path)
    peers: list[dict[str, str]] = []
    for name, url in data["peers"].items():
        if not isinstance(name, str) or not name.strip():
            raise PeersFileError("peers file %s: entry names must be strings" % path)
        if not isinstance(url, str) or not url.strip():
            raise PeersFileError(
                "peers file %s: entry '%s' needs an A2A base URL" % (path, name))
        peers.append({"name": name, "url": url})
    return peers
