"""Keep-awake.

Search lets you keep selected sites awake, preventing sleeping and automatic
closure even under memory pressure. On Linux the equivalent is inhibiting
idle/suspend while a keep-awake site is in front.

This is the lightweight first pass: track which URIs are marked keep-awake.
Actual systemd-logind idle/suspend inhibition is release-infrastructure
follow-up (needs a polkit/dbus inhibitor). Degrades gracefully.
"""

from xeHbrowse.gi_versions import require_version

require_version("Gio", ["2.0"])

from gi.repository import Gio  # noqa: E402


class KeepAwake:
    def __init__(self):
        self.awake = set()          # set of URIs
        self._inhibitor_fd = None   # systemd inhibitor fd (future)

    def is_awake(self, uri):
        return uri in self.awake

    def set_awake(self, uri, awake):
        if awake:
            self.awake.add(uri)
        else:
            self.awake.discard(uri)
        self._apply_inhibitor()

    def clear(self):
        self.awake.clear()
        self._release_inhibitor()

    def _apply_inhibitor(self):
        # Placeholder for systemd-inhibit ("idle" + "sleep").
        # Wire up when a signing/inhibitor path is available at release.
        pass

    def _release_inhibitor(self):
        if self._inhibitor_fd is not None:
            try:
                os_close(self._inhibitor_fd)
            except Exception:
                pass
            self._inhibitor_fd = None


def os_close(fd):
    import os

    os.close(fd)
