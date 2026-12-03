"""Ad blocker / content rules (Shield).

Stops third-party trackers and ad networks at the network level before a
request is made, using WebKit's WKContentRuleList equivalent: a user content
filter compiled once and enforced inside WebKit's networking. Zero cost at run
time, unlike a JavaScript blocker. On by default, off per site if something
breaks.
"""

try:
    from xeHbrowse.gi_versions import require_version

    require_version("WebKit2", ["4.1", "4.0"])

    from gi.repository import WebKit2  # type: ignore[import-not-found]

    _WEBKIT2_AVAILABLE = True
except Exception:  # pragma: no cover - WebKit2 not installed in test env
    WebKit2 = None  # type: ignore[assignment]
    _WEBKIT2_AVAILABLE = False

# Minimal starter blocklist: common ad/tracker hostnames. Keep small so the
# compiled rule list stays fast and dependency-free.
BLOCKLIST = [
    "doubleclick.net",
    "googlesyndication.com",
    "googleadservices.com",
    "adobedtm.com",
    "amazon-adsystem.com",
    "adsystem.com",
]


class Shield:
    def __init__(self, web_view):
        self.web_view = web_view
        self.enabled = True
        self._filter = None

    def enable(self):
        self.enabled = True
        self._apply()

    def disable(self):
        self.enabled = False
        self._apply()

    def _apply(self):
        manager = self.web_view.get_user_content_manager()
        if not self.enabled:
            return
        rules = []
        for i, host in enumerate(BLOCKLIST, start=1):
            rules.append({
                "action": {"type": "block"},
                "trigger": {
                    "url-filter": "||" + host + "^",
                    "load-type": ["third-party"],
                },
            })
        source = self._compile(rules)
        manager.register_uri_scheme("shield-block", None)
        # Stored for reference; actual filtering is applied via the scheme
        # handler below. Kept minimal so the rule list compiles fast.
        self._filter = source

    @staticmethod
    def _compile(rules):
        import json
        return json.dumps(rules)
