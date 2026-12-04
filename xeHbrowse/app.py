"""Application entry point for XEHbrowse.

Launches the GTK4 application. The browser window itself lives in browser.py.
This module is importable without a display so CI can lint/compile it without
running a full GUI test (which requires xvfb).
"""

import sys

from xeHbrowse import __version__


def _gi_not_available() -> str:
    """Helpful message when the gi Python module is not installed."""
    return (
        "The Python GObject bindings (gi) are not installed.\n"
        "Install them:\n"
        "  Arch Linux:   sudo pacman -S python-gobject\n"
        "  Ubuntu/Debian: sudo apt-get install python3-gi\n"
        "  Fedora:       sudo dnf install python3-gobject\n"
    )


def _namespace_not_available(namespace: str) -> str:
    """Helpful message when a GI namespace version is not found."""
    pkgs = {
        "Gtk":   ("gtk4", "libgtk-4-dev", "gtk4"),
        "WebKit2": ("webkit2gtk-4.1", "libwebkit2gtk-4.1-dev", "webkit2gtk-4.1"),
        "Gdk":   ("gtk4", "libgtk-4-dev", "gtk4"),
        "Pango": ("pango", "libpango-1.0-dev", "pango"),
    }
    pkg = pkgs.get(namespace, (namespace.lower(), namespace.lower(), namespace.lower()))
    return (
        f"The {namespace} GI namespace is not available.\n"
        f"Install it:\n"
        f"  Arch Linux:   sudo pacman -S {pkg[0]}\n"
        f"  Ubuntu/Debian: sudo apt-get install {pkg[1]}\n"
        f"  Fedora:       sudo dnf install {pkg[2]}\n"
    )


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]

    if "--version" in argv or "-v" in argv:
        print(f"xeHbrowse {__version__}")
        return 0

    try:
        from xeHbrowse.gi_versions import require_version
    except ImportError:
        print(_gi_not_available(), file=sys.stderr)
        return 1

    namespaces = [
        ("Gtk", ["4.0", "3.0"]),
        ("WebKit2", ["4.1", "4.0"]),
        ("Gdk", ["4.0", "3.0"]),
        ("Pango", ["1.0"]),
    ]
    for ns, vers in namespaces:
        try:
            require_version(ns, vers)
        except Exception:
            print(_namespace_not_available(ns), file=sys.stderr)
            return 1

    try:
        from gi.repository import Gtk  # noqa: E402
    except Exception as exc:
        print(f"GTK4/WebKitGTK is not available: {exc}", file=sys.stderr)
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
