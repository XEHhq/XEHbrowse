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

import gi  # type: ignore


def require_version(namespace: str, versions: list[str]) -> str:
    """Try require_version for each version in order; return the first that works.

    Raises ValueError if none of the versions are available.
    """
    last_error: Exception | None = None
    for version in versions:
        try:
            gi.require_version(namespace, version)
            return version
        except (ValueError, TypeError) as exc:
            last_error = exc
    if last_error is not None:
        raise last_error
    raise ValueError(f"no available version for namespace {namespace!r}")


def require_any(namespaces_versions: dict[str, list[str]]) -> dict[str, str]:
    """Require multiple namespaces; return {namespace: version} for each."""
    result: dict[str, str] = {}
    for namespace, versions in namespaces_versions.items():
        result[namespace] = require_version(namespace, versions)
    return result
