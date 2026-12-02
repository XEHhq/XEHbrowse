"""Tab model: one Tab per open page.

Each tab owns a WebKit2.WebView (the page rendering engine), its URI and title.
Switching tabs swaps the active web view into the window's content area. A
closed tab is really gone (its web view is dropped), matching Search's
one-process-per-page model.
"""

import gi

gi.require_version("WebKit2", "4.0")

from gi.repository import WebKit2  # noqa: E402


class Tab:
    def __init__(self, uri="https://example.com"):
        self.web_view = WebKit2.WebView()
        self.web_view.set_hexpand(True)
        self.web_view.set_vexpand(True)
        self.uri = uri
        self.title = "New Tab"
        self.web_view.load_uri(uri)
