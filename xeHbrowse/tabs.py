"""Tab model: one Tab per open page.

Each tab owns a WebKit2.WebView (the page rendering engine), its URI, title,
favicon and pinned state. Switching tabs swaps the active web view into the
window's content area. A closed tab is really gone (its web view is dropped),
matching Search's one-process-per-page model.
"""

from xeHbrowse.gi_versions import require_version

require_version("WebKit2", ["4.1", "4.0"])
require_version("Gdk", ["4.0", "3.0"])

from gi.repository import WebKit2, Gdk  # noqa: E402
from xeHbrowse.favicon import FaviconStore  # noqa: E402


class Tab:
    def __init__(self, uri="https://example.com", pinned=False):
        self.web_view = WebKit2.WebView()
        self.web_view.set_hexpand(True)
        self.web_view.set_vexpand(True)
        self.uri = uri
        self.title = "New Tab"
        self.pinned = pinned
        self.favicon = None
        self.web_view.load_uri(uri)
