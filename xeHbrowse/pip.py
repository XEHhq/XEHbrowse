"""Picture-in-picture.

Floats the current page in a small, always-on-top window so media keeps
playing while you browse elsewhere. Search used ⇧⌘P to lift the video out of
the page; here we float the tab's page in its own lightweight window
(dependency-free, no video-element tracking for the first pass).

Not yet full element-level PiP (detach just the <video>), which WebKitGTK
does not expose directly; tracked as a refinement.
"""

from xeHbrowse.gi_versions import require_version

require_version("Gtk", ["4.0", "3.0"])
require_version("WebKit2", ["4.1", "4.0"])

from gi.repository import Gtk, WebKit2  # noqa: E402


class PictureInPicture(Gtk.Window):
    def __init__(self, uri, on_close):
        super().__init__(title="XEHbrowse — Picture in Picture")
        self.set_default_size(480, 270)
        self.set_resizable(True)
        self.set_keep_above(True)
        self.set_skip_taskbar_hint(True)
        self.set_decorated(True)

        self._on_close = on_close

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        box.set_spacing(0)
        self.set_child(box)

        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        bar.set_hexpand(True)
        bar.set_margin_top(4)
        bar.set_margin_start(4)
        bar.set_margin_end(4)
        bar.set_margin_bottom(2)

        label = Gtk.Label(label="Picture in Picture")
        label.set_hexpand(True)
        label.set_xalign(0)
        bar.append(label)

        close = Gtk.Button(label="✕")
        close.set_css_classes(["flat-button"])
        close.set_tooltip_text("Close picture-in-picture")
        close.connect("clicked", lambda _b: self.close())
        bar.append(close)

        box.append(bar)

        self.web_view = WebKit2.WebView()
        self.web_view.set_hexpand(True)
        self.web_view.set_vexpand(True)
        self.web_view.load_uri(uri)
        box.append(self.web_view)

        self.connect("close-request", self._on_close_request)
        self.present()

    def _on_close_request(self, _window):
        self._on_close()
        return False  # allow window to close
