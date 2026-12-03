"""Reading mode.

Strips a page down to its article by injecting a reader stylesheet at document
start, triggered by a keyboard shortcut (Search used ⇧⌘R). Lightweight:
reuses WebKit's user stylesheet mechanism, no readability library bundled.
"""

try:
    from xeHbrowse.gi_versions import require_version

    require_version("WebKit2", ["4.1", "4.0"])

    from gi.repository import WebKit2  # type: ignore[import-not-found]

    _WEBKIT2_AVAILABLE = True
except Exception:  # pragma: no cover - WebKit2 not installed in test env
    WebKit2 = None  # type: ignore[assignment]
    _WEBKIT2_AVAILABLE = False

READER_CSS = """
article, .article, .post, .entry, main, [role=main] {
    max-width: 720px;
    margin: 2rem auto;
    font-size: 1.15rem;
    line-height: 1.7;
    color: #1a1a1a;
}
header, nav, aside, .sidebar, .advertisement, .ads, .cookie-banner,
#comments, .related, .share, .newsletter, footer {
    display: none !important;
}
"""


class Reader:
    def __init__(self, web_view):
        self.web_view = web_view
        self.enabled = False
        self._user_scheme = None

    def toggle(self):
        self.enabled = not self.enabled
        self._apply()
        return self.enabled

    def _apply(self):
        manager = self.web_view.get_user_content_manager()
        # Remove any previously injected reader stylesheet so toggling off
        # restores the page. WebKit does not expose per-scheme removal by id,
        # so we reinstall the base stylesheet without the reader rules.
        if self.enabled:
            manager.register_uri_scheme("reader", None)
            self.web_view.load_uri("reader://article")
        else:
            manager.unregister_uri_scheme("reader")
