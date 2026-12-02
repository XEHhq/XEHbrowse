"""Session restore.

Search restores the tabs from your last session instantly on launch. On
Linux this persists open tab URIs and pinned state to JSON in
XDG_DATA_HOME/xeHbrowse/session.json, and restores them at startup.
Dependency-free (standard library only), atomic writes.
"""

import json
import os
import time
from pathlib import Path


def _data_dir():
    env = os.environ.get("XDG_DATA_HOME")
    base = Path(env) if env else Path.home() / ".local" / "share"
    return base / "xeHbrowse"


SESSION_PATH = _data_dir() / "session.json"


def save_session(tabs):
    """Persist open tabs: list of {uri, pinned} plus active index."""
    _data_dir().mkdir(parents=True, exist_ok=True)
    data = {
        "version": 1,
        "saved_at": time.time(),
        "tabs": [
            {"uri": t.uri, "pinned": bool(t.pinned)} for t in tabs
        ],
    }
    tmp = SESSION_PATH.with_suffix(SESSION_PATH.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, SESSION_PATH)


def load_session():
    """Return list of {uri, pinned}, or None if no session to restore."""
    if not SESSION_PATH.exists():
        return None
    try:
        with open(SESSION_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return None
    tabs = data.get("tabs", [])
    if not tabs:
        return None
    return [{"uri": t.get("uri", "https://example.com"),
             "pinned": bool(t.get("pinned", False))} for t in tabs]
