"""Application entry point for XEHbrowse.

Launches the GTK4 application. The browser window itself lives in browser.py.
This module is importable without a display so CI can lint/compile it without
running a full GUI test (which requires xvfb).
"""

import sys

from xeHbrowse import __version__


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]

    if "--version" in argv or "-v" in argv:
        print(f"xeHbrowse {__version__}")
        return 0

    try:
        from xeHbrowse.gi_versions import require_version

        require_version("Gtk", ["4.0", "3.0"])
        require_version("WebKit2", ["4.1", "4.0"])
        require_version("Gdk", ["4.0", "3.0"])
        require_version("Pango", ["1.0"])

        from gi.repository import Gtk  # noqa: E402
    except Exception:  # pragma: no cover - GTK/WebKit not installed
        print("GTK4/WebKitGTK is not available in this environment.",
              file=sys.stderr)
        return 1

    try:
        from xeHbrowse.browser import BrowserWindow
    except Exception:  # pragma: no cover - GTK/WebKit not installed
        print("GTK4/WebKitGTK is not available in this environment.",
              file=sys.stderr)
        return 1

    app = Gtk.Application(application_id="org.xehhq.xeHbrowse")
    app.connect("activate", lambda app: BrowserWindow(app).present())
    return app.run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
