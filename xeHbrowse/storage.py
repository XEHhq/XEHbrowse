"""Local storage for bookmarks, history and downloads.

Search kept history, bookmarks and open tabs as small JSON files in
~/Library/Application Support/Search/. On Linux the equivalent is
~/.local/share/xeHbrowse/ (XDG_DATA_HOME). This module is dependency-free
(standard library only) and atomic: writes go to a temp file then rename,
so a crash never leaves a half-written store.

Each store is a small JSON file:
- history.json:  list of {uri, title, visited_at}
- bookmarks.json: list of {uri, title, added_at}
- downloads.json: list of {uri, path, state, downloaded_at}
"""

import json
import os
import time
from pathlib import Path


def _data_dir():
    env = os.environ.get("XDG_DATA_HOME")
    base = Path(env) if env else Path.home() / ".local" / "share"
    return base / "xeHbrowse"


def _store_path(name):
    return _data_dir() / name


def _ensure_dir():
    _data_dir().mkdir(parents=True, exist_ok=True)


def _load(name, default):
    path = _store_path(name)
    if not path.exists():
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return default


def _save(name, data):
    _ensure_dir()
    path = _store_path(name)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, path)


class History:
    def __init__(self):
        self.entries = _load("history.json", [])

    def add(self, uri, title):
        self.entries = [
            e for e in self.entries if e.get("uri") != uri
        ]
        self.entries.insert(
            0, {"uri": uri, "title": title, "visited_at": time.time()}
        )
        # Cap history size so it stays lightweight.
        self.entries = self.entries[:5000]
        _save("history.json", self.entries)

    def all(self):
        return list(self.entries)


class Bookmarks:
    def __init__(self):
        self.entries = _load("bookmarks.json", [])

    def add(self, uri, title):
        if any(e.get("uri") == uri for e in self.entries):
            return
        self.entries.append(
            {"uri": uri, "title": title, "added_at": time.time()}
        )
        _save("bookmarks.json", self.entries)

    def remove(self, uri):
        self.entries = [e for e in self.entries if e.get("uri") != uri]
        _save("bookmarks.json", self.entries)

    def all(self):
        return list(self.entries)

    def has(self, uri):
        return any(e.get("uri") == uri for e in self.entries)


class Downloads:
    def __init__(self):
        self.entries = _load("downloads.json", [])

    def add(self, uri, path, state="complete"):
        self.entries.append(
            {
                "uri": uri,
                "path": path,
                "state": state,
                "downloaded_at": time.time(),
            }
        )
        _save("downloads.json", self.entries)

    def all(self):
        return list(self.entries)
