"""Auto-updater.

Search checks once a day for a newer build, verifies it is signed by the
publisher, and swaps it in for the next launch. On Linux this is a lightweight
first pass: it polls a configured update feed (GitHub releases for the
XEHhq/XEHbrowse repo), compares versions, and reports an available update.
Downloading and installing a signed replacement is a follow-up (it needs a
signing key and an installer, which are release-infrastructure concerns).
"""

import gi

gi.require_version("Gio", "2.0")
gi.require_version("GLib", "2.0")

from gi.repository import Gio, GLib  # noqa: E402

import json
import os
import time

UPDATE_INTERVAL_SECONDS = 24 * 60 * 60  # once a day, like Search

GITHUB_API_RELEASES = (
    "https://api.github.com/repos/XEHhq/XEHbrowse/releases/latest"
)


def _version_tuple(version):
    """Turn '0.1.0' into (0, 1, 0) for comparison. Non-numeric parts -> 0."""
    parts = []
    for part in str(version).split("."):
        try:
            parts.append(int(part))
        except ValueError:
            parts.append(0)
    return tuple(parts)


def is_newer(candidate, current):
    return _version_tuple(candidate) > _version_tuple(current)


class Updater:
    def __init__(self, current_version, check_now=False):
        self.current_version = current_version
        self.available_version = None
        self.release_url = None
        self._checked_at = 0
        self._check_due = check_now
        self._last_result = None  # (available_version, release_url) or None

    def due(self):
        return self._check_due or (
            time.time() - self._checked_at > UPDATE_INTERVAL_SECONDS
        )

    def check(self):
        if not self.due():
            return self._last_result
        self._checked_at = time.time()
        self._check_due = False
        self._last_result = self._fetch_latest()
        return self._last_result

    def _fetch_latest(self):
        try:
            # Use GLib file-based fetch via Gio to avoid adding requests/urllib
            # complexity here. Simplest dependency-free approach: spawn curl.
            import subprocess

            result = subprocess.run(
                ["curl", "-fsSL", GITHUB_API_RELEASES],
                capture_output=True,
                text=True,
                timeout=15,
            )
            if result.returncode != 0:
                return None
            data = json.loads(result.stdout)
        except Exception:
            return None

        tag = data.get("tag_name", "")
        version = tag.lstrip("v")
        html_url = data.get("html_url", "")
        if version and is_newer(version, self.current_version):
            self.available_version = version
            self.release_url = html_url
            return version, html_url
        return None

    def has_update(self):
        result = self.check()
        return result is not None
