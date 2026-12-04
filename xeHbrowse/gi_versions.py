"""Flexible gi.require_version helper.

Tries multiple (namespace, version) pairs and uses the first one that is
available on the system. This keeps XEHbrowse portable across distributions
that ship different GNOME/WebKitGTK version series (e.g. Ubuntu 24.04 has
WebKit2GTK 4.0, Arch Linux has 4.1).

Usage:

    from xeHbrowse.gi_versions import require_version
    require_version("WebKit2", ["4.1", "4.0"])
    from gi.repository import WebKit2
"""

import glob
import importlib
import os


def _discover_available_versions(namespace: str) -> list[str]:
    """Scan GI typelib directories for available versions of a namespace."""
    versions: set[str] = set()
    for gi_dir in (
        "/usr/lib/girepository-1.0",
        "/usr/lib64/girepository-1.0",
        "/usr/local/lib/girepository-1.0",
    ):
        if not os.path.isdir(gi_dir):
            continue
        pattern = os.path.join(gi_dir, f"{namespace}-*.typelib")
        for path in glob.glob(pattern):
            basename = os.path.basename(path)
            # Typelib files are named Namespace-Version.typelib
            name_part = basename[: -len(".typelib")]
            dash_idx = name_part.rfind("-")
            if dash_idx > 0:
                version = name_part[dash_idx + 1 :]
                versions.add(version)
    return sorted(versions, reverse=True)


def require_version(namespace: str, versions: list[str] | None = None) -> str:
    """Try require_version for each version in order; return the first that works.

    If versions is provided, those are tried first. If none work, available
    versions are auto-discovered from GI typelib directories.

    Raises ValueError if none of the versions are available.
    Raises ImportError if the gi module itself is not installed.
    """
    try:
        import gi  # type: ignore
    except ImportError as exc:
        raise ImportError(
            "The Python GObject bindings (gi module) are not installed.\n"
            "Install them:\n"
            "  Arch Linux:   sudo pacman -S python-gobject\n"
            "  Ubuntu/Debian: sudo apt-get install python3-gi\n"
            "  Fedora:       sudo dnf install python3-gobject\n"
        ) from exc

    last_error: Exception | None = None

    # Try explicit versions first (if provided)
    if versions:
        for version in versions:
            try:
                gi.require_version(namespace, version)
                return version
            except Exception as exc:
                last_error = exc
                # If the namespace is already loaded (possibly by another
                # library such as WebKit2 loading Gtk internally), try
                # importing the module directly - if that works, we're fine.
                if "already loaded" in str(exc):
                    try:
                        importlib.import_module(
                            f"gi.repository.{namespace}",
                            fromlist=[namespace],
                        )
                        return version
                    except ImportError:
                        pass

    # Fall back to auto-discovery from GI typelib directories
    for version in _discover_available_versions(namespace):
        try:
            gi.require_version(namespace, version)
            return version
        except Exception as exc:
            last_error = exc
            if "already loaded" in str(exc):
                try:
                    importlib.import_module(
                        f"gi.repository.{namespace}",
                        fromlist=[namespace],
                    )
                    return version
                except ImportError:
                    pass

    if last_error is not None:
        raise last_error
    raise ValueError(f"no available version for namespace {namespace!r}")


def require_any(namespaces_versions: dict[str, list[str] | None]) -> dict[str, str]:
    """Require multiple namespaces; return {namespace: version} for each."""
    result: dict[str, str] = {}
    for namespace, versions in namespaces_versions.items():
        result[namespace] = require_version(namespace, versions)
    return result
