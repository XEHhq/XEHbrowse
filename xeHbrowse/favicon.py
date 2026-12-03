"""Favicon store.

Keeps one favicon per tab URI. Favicons are decoded from the page's icon URL
and cached so tab buttons and the session restore show them without reloading.
Kept minimal and dependency-free (no image toolkit beyond what GTK provides).
"""

from xeHbrowse.gi_versions import require_version

require_version("GdkPixbuf", ["2.0"])

from gi.repository import GdkPixbuf  # noqa: E402


class FaviconStore:
    def __init__(self):
        self._cache = {}

    def get(self, uri):
        return self._cache.get(uri)

    def set(self, uri, pixbuf):
        self._cache[uri] = pixbuf

    def clear(self, uri):
        self._cache.pop(uri, None)
