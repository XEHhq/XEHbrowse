"""Chrome extensions via WebKit's extension engine.

Search runs Chrome extensions on WebKit's own extension engine (the one
Safari uses) and fills in the Chrome APIs WebKit lacks — userScripts,
privacy, browsingData, sessions, the old FileSystem API and more — as calls
answered natively by the browser, plus shims for the places WebKit behaves
differently from Chrome.

This is the lightweight first pass: an Extensions service that tracks
installed extensions and the list of Chrome APIs to shim, and an
ExtensionShims module defining the shim API surface. Full unpacked-extension
loading, the Chrome Web Store fetch (Crx.swift equivalent), and the per-extension
worker/content-script injection are release follow-ups (they need the
WebKitWebExtension host object and extension manifest parsing).
"""

from xeHbrowse.gi_versions import require_version

require_version("Gio", ["2.0"])

from gi.repository import Gio  # noqa: E402

# Chrome APIs that WebKit's extension engine does not provide natively and
# that Search polyfills. XEHbrowse keeps the same list so every extension
# capability Search had can be ported incrementally.
SHIMMED_CHROME_APIS = [
    "userScripts",
    "privacy",
    "browsingData",
    "sessions",
    "fileSystem",          # old FileSystem API
    "fontSettings",
    "notifications",
    "speech",
    "oauth sign-in",
]


class Extensions:
    def __init__(self):
        self.extensions = {}  # extension id -> {name, version, path, enabled}
        self.enabled = False

    def enable(self):
        self.enabled = True

    def disable(self):
        self.enabled = False

    def add(self, ext_id, name, version, path):
        self.extensions[ext_id] = {
            "name": name,
            "version": version,
            "path": path,
            "enabled": True,
        }

    def remove(self, ext_id):
        self.extensions.pop(ext_id, None)

    def all(self):
        return list(self.extensions.values())

    def shimmed_apis(self):
        return list(SHIMMED_CHROME_APIS)
