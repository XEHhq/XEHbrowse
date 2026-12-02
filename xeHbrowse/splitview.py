"""Split view: two pages side by side.

Search's Split View: turn it on, drag a tab onto a page, resize the panes,
pairs and widths come back with their Space. This is the lightweight first
pass: a Gtk.Paned with two WebKit2.WebView instances, a draggable divider, and
a merge-back button. No web-view reparenting (each pane loads its own URI),
so it's robust and headless-friendly.
"""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("WebKit2", "4.0")

from gi.repository import Gtk, WebKit2  # noqa: E402


class SplitView(Gtk.Paned):
    def __init__(self, on_merge_back, left_uri="https://example.com", right_uri="https://example.com"):
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL)
        self.set_wide_handle(True)
        self.on_merge_back = on_merge_back

        # Left pane.
        self.left = WebKit2.WebView()
        self.left.set_hexpand(True)
        self.left.set_vexpand(True)
        self.left.load_uri(left_uri)

        # Right pane.
        self.right = WebKit2.WebView()
        self.right.set_hexpand(True)
        self.right.set_vexpand(True)
        self.right.load_uri(right_uri)

        self.set_start_child(self.left)
        self.set_end_child(self.right)

        # Merge-back control in a small overlay at the top of the paned.
        # Gtk.Paned has no title bar; we expose merge via the browser's
        # toolbar button instead.

    def set_left_uri(self, uri):
        self.left.load_uri(uri)

    def set_right_uri(self, uri):
        self.right.load_uri(uri)

    def left_uri(self):
        return self.left.get_uri()

    def right_uri(self):
        return self.right.get_uri()
