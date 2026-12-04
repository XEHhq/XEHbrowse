"""Application entry point for XEHbrowse.

Launches the GTK4 application. The browser window itself lives in browser.py.
This module is importable without a display so CI can lint/compile it without
running a full GUI test (which requires xvfb).
"""

import os
import sys

from xeHbrowse import __version__


def _find_gi_module():
    """Try to import gi, searching common locations if not on sys.path."""
    try:
        import gi  # type: ignore
        return gi
    except ImportError:
        pass

    import importlib.util

    candidate_paths = [
        "/usr/lib/python3.11/site-packages",
        "/usr/lib/python3.10/site-packages",
        "/usr/lib/python3.9/site-packages",
        "/usr/local/lib/python3.11/dist-packages",
        "/usr/lib/python3/dist-packages",
        "/usr/lib/python3.11/dist-packages",
    ]
    for path in candidate_paths:
        gi_dir = os.path.join(path, "gi")
        if os.path.isdir(gi_dir) and path not in sys.path:
            sys.path.insert(0, path)
            try:
                import gi  # type: ignore
                return gi
            except ImportError:
                if path in sys.path:
                    sys.path.remove(path)
    return None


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

    gi = _find_gi_module()
    if gi is None:
        print(_gi_not_available(), file=sys.stderr)
        return 1

    try:
        # Import GI modules directly - this works even if the namespace is
        # already loaded by another library (e.g. WebKit2 loads Gtk 4.0
        # internally). gi.require_version can fail with "already loaded" in
        # that case, so we avoid it and import directly instead.
        from gi.repository import Gtk, WebKit2, Gdk, Pango  # noqa: F401
    except ImportError as exc:
        print(f"GTK4/WebKitGTK is not available: {exc}", file=sys.stderr)
        return 1

    try:
        from xeHbrowse.browser import BrowserWindow
    except Exception as exc:
        print(f"GTK4/WebKitGTK is not available: {exc}", file=sys.stderr)
        return 1

    app = Gtk.Application(application_id="org.xehhq.xeHbrowse")
    app.connect("activate", lambda app: BrowserWindow(app).present())
    return app.run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
