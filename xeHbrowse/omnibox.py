"""Omnibox: address bar that doubles as a search bar.

A single field: type an address and you go there; type words and you search.
Finishes addresses from your own history and never sends what you type
anywhere until you press Return. Lightweight, dependency-free.
"""

from xeHbrowse.gi_versions import require_version

require_version("Gtk", ["4.0", "3.0"])

from gi.repository import Gtk  # noqa: E402


class Omnibox(Gtk.Entry):
    def __init__(self, on_activate, on_change=None, **kwargs):
        super().__init__(**kwargs)
        self.set_hexpand(True)
        self.set_placeholder_text("Type an address or a search term")
        self.connect("activate", on_activate)
        if on_change is not None:
            self.connect("changed", on_change)
        self._suggestion_popup = None

    def set_uri(self, uri):
        self.set_text(uri)

    def uri(self):
        return self.get_text().strip()

    def normalize(self, uri):
        """Turn user input into a loadable URI. Plain words become a search."""
        uri = uri.strip()
        if not uri:
            return None
        if "://" not in uri and "." not in uri:
            return "https://www.google.com/search?q=" + uri
        if "://" not in uri:
            return "https://" + uri
        return uri
