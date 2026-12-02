"""Application entry point for XEHbrowse.

Launches the GTK4 application. The browser window itself lives in browser.py.
This module is importable without a display so CI can lint/compile it without
running a full GUI test (which requires xvfb).
"""

import sys

try:
    from gi.repository import Gtk
except Exception:  # pragma: no cover - GTK not installed in this environment
    Gtk = None

from xeHbrowse.browser import BrowserWindow


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]

    if "--version" in argv or "-v" in argv:
        from xeHbrowse import __version__
        print(f"xeHbrowse {__version__}")
        return 0

    if Gtk is None:
        print("GTK4 is not available in this environment.", file=sys.stderr)
        return 1

    app = Gtk.Application(application_id="org.xehhq.xeHbrowse")
    app.connect("activate", lambda app: BrowserWindow(app).present())
    return app.run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
