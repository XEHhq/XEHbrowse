"""Main browser window.

Uses GTK4 for the shell and WebKitGTK (the system's native web rendering
engine on Linux) for page rendering. On macOS the original Search used
SwiftUI/AppKit plus WKWebView (WebKit); here the equivalent platform-native
stack is GTK4 plus WebKitGTK.

This is the initial port skeleton: navigation controls and an address bar are
present, but many macOS features (tabs, keychain, iCloud, extensions, ad blocker,
reading mode, picture-in-picture) are not yet ported.
"""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("WebKit2", "4.0")

from gi.repository import Gtk, WebKit2  # noqa: E402


class BrowserWindow(Gtk.ApplicationWindow):
    def __init__(self, application, **kwargs):
        super().__init__(application=application, title="XEHbrowse", **kwargs)
        self.set_default_size(1000, 700)

        # Root layout: a small toolbar on top, the web view below.
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_child(box)

        # Toolbar with navigation and an address bar.
        toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        toolbar.set_hexpand(True)
        toolbar.set_margin_top(6)
        toolbar.set_margin_start(6)
        toolbar.set_margin_end(6)
        toolbar.set_margin_bottom(6)
        box.append(toolbar)

        self.back_button = Gtk.Button(label="<")
        self.back_button.set_sensitive(False)
        self.back_button.connect("clicked", self._on_back)
        toolbar.append(self.back_button)

        self.forward_button = Gtk.Button(label=">")
        self.forward_button.set_sensitive(False)
        self.forward_button.connect("clicked", self._on_forward)
        toolbar.append(self.forward_button)

        self.reload_button = Gtk.Button(label="Reload")
        self.reload_button.connect("clicked", self._on_reload)
        toolbar.append(self.reload_button)

        separator = Gtk.Separator(orientation=Gtk.Orientation.VERTICAL)
        separator.set_margin_start(6)
        separator.set_margin_end(6)
        toolbar.append(separator)

        self.address_bar = Gtk.Entry()
        self.address_bar.set_hexpand(True)
        self.address_bar.set_placeholder_text("Type an address or a search term")
        self.address_bar.connect("activate", self._on_address_activate)
        toolbar.append(self.address_bar)

        # Web view: the page rendering engine.
        self.web_view = WebKit2.WebView()
        self.web_view.set_hexpand(True)
        self.web_view.set_vexpand(True)
        box.append(self.web_view)

        # Load a blank starting page.
        self.web_view.load_uri("https://example.com")

        # Wire up navigation state.
        self.web_view.connect("load-changed", self._on_load_changed)
        self.web_view.connect("notify::title", self._on_title_changed)

    # ---- actions ----

    def _on_back(self, _button):
        self.web_view.go_back()

    def _on_forward(self, _button):
        self.web_view.go_forward()

    def _on_reload(self, _button):
        self.web_view.reload()

    def _on_address_activate(self, entry):
        uri = entry.get_text().strip()
        if not uri:
            return
        if "://" not in uri and "." not in uri:
            # Treat as a search term.
            uri = "https://www.google.com/search?q=" + uri
        elif "://" not in uri:
            uri = "https://" + uri
        self.web_view.load_uri(uri)

    # ---- state ----

    def _on_load_changed(self, web_view, load_event):
        if load_event == WebKit2.LoadEvent.FINISHED:
            uri = web_view.get_uri()
            if uri:
                self.address_bar.set_text(uri)
            self.back_button.set_sensitive(web_view.can_go_back())
            self.forward_button.set_sensitive(web_view.can_go_forward())

    def _on_title_changed(self, web_view, _pspec):
        title = web_view.get_title() or "XEHbrowse"
        self.set_title(title + " — XEHbrowse")
