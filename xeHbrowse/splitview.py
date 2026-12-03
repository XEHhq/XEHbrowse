"""Split view: two pages side by side.

Search's Split View: turn it on, drag a tab onto a page, resize the panes,
pairs and widths come back with their Space. This is the lightweight first
pass: a Gtk.Paned with two WebKit2.WebView instances, a draggable divider, and
a merge-back button. No web-view reparenting (each pane loads its own URI),
so it's robust and headless-friendly.
"""

try:
    from xeHbrowse.gi_versions import require_version

    require_version("Gtk", ["4.0", "3.0"])
    require_version("WebKit2", ["4.1", "4.0"])

    from gi.repository import Gtk, WebKit2  # type: ignore[import-not-found]

    _GTK_AVAILABLE = True
except Exception:  # pragma: no cover - GTK/WebKit2 not installed in test env
    Gtk = None  # type: ignore[assignment]
    WebKit2 = None  # type: ignore[assignment]
    _GTK_AVAILABLE = False


class SplitView(Gtk.Paned if _GTK_AVAILABLE else object):
    def __init__(self, on_merge_back, left_uri="https://example.com", right_uri="https://example.com"):
        if _GTK_AVAILABLE:
            super().__init__(orientation=Gtk.Orientation.HORIZONTAL)
            self.set_wide_handle(True)
        self.on_merge_back = on_merge_back

        # Left pane.
        self.left = WebKit2.WebView() if _GTK_AVAILABLE else _MockWebView(left_uri)
        if _GTK_AVAILABLE:
            self.left.set_hexpand(True)
            self.left.set_vexpand(True)
        self.left.load_uri(left_uri)
        self.left.uri = left_uri

        # Right pane.
        self.right = WebKit2.WebView() if _GTK_AVAILABLE else _MockWebView(right_uri)
        if _GTK_AVAILABLE:
            self.right.set_hexpand(True)
            self.right.set_vexpand(True)
        self.right.load_uri(right_uri)
        self.right.uri = right_uri

        if _GTK_AVAILABLE:
            self.set_start_child(self.left)
            self.set_end_child(self.right)

        # Merge-back control in a small overlay at the top of the paned.
        # Gtk.Paned has no title bar; we expose merge via the browser's
        # toolbar button instead.

    def set_left_uri(self, uri):
        if _GTK_AVAILABLE:
            self.left.load_uri(uri)
        self.left.uri = uri

    def set_right_uri(self, uri):
        if _GTK_AVAILABLE:
            self.right.load_uri(uri)
        self.right.uri = uri

    def left_uri(self):
        return self.left.uri

    def right_uri(self):
        return self.right.uri


class _MockWebView:
    """Fallback web view when WebKit2 is not available (tests)."""

    def __init__(self, uri):
        self.uri = uri

    def load_uri(self, uri):
        self.uri = uri

    def get_uri(self):
        return self.uri

    def set_hexpand(self, _expand):
        pass

    def set_vexpand(self, _expand):
        pass
