"""Spaces.

Search's Spaces let you group pages and restore pairs (and their widths)
with their Space, including after a restart. This is the lightweight first
pass: named groups of tabs (each group holds a list of URIs), persisted to
JSON in XDG_DATA_HOME/xeHbrowse/spaces.json. The browser can switch the
active space; tabs are created under the active space.

Full split-view widths-per-space and drag-a-tab-between-spaces are release
follow-ups (they need the split view to report pane widths and a drag target
on the tab strip).
"""

import json
import os
import time
from pathlib import Path


def _data_dir():
    env = os.environ.get("XDG_DATA_HOME")
    base = Path(env) if env else Path.home() / ".local" / "share"
    return base / "xeHbrowse"


SPACES_PATH = _data_dir() / "spaces.json"


class Spaces:
    def __init__(self):
        self.spaces = _load_spaces()  # name -> {tabs: [{uri, pinned}]}
        if not self.spaces:
            self.spaces = {"Default": {"tabs": []}}
        self.active = "Default"

    def list_names(self):
        return list(self.spaces.keys())

    def active_tabs(self):
        return self.spaces.get(self.active, {}).get("tabs", [])

    def create(self, name):
        if name not in self.spaces:
            self.spaces[name] = {"tabs": []}
            _save_spaces(self.spaces)
        return name

    def switch(self, name):
        if name in self.spaces:
            self.active = name
        return self.active

    def add_tab(self, uri, pinned=False):
        tabs = self.spaces.setdefault(self.active, {}).setdefault("tabs", [])
        tabs.append({"uri": uri, "pinned": bool(pinned)})
        _save_spaces(self.spaces)

    def remove_tab(self, uri):
        tabs = self.spaces.get(self.active, {}).get("tabs", [])
        self.spaces[self.active]["tabs"] = [
            t for t in tabs if t.get("uri") != uri
        ]
        _save_spaces(self.spaces)

    def set_pinned(self, uri, pinned):
        for t in self.spaces.get(self.active, {}).get("tabs", []):
            if t.get("uri") == uri:
                t["pinned"] = bool(pinned)
        _save_spaces(self.spaces)


def _load_spaces():
    if not SPACES_PATH.exists():
        return None
    try:
        with open(SPACES_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None


def _save_spaces(spaces):
    _data_dir().mkdir(parents=True, exist_ok=True)
    tmp = SPACES_PATH.with_suffix(SPACES_PATH.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(spaces, f, indent=2)
    os.replace(tmp, SPACES_PATH)
