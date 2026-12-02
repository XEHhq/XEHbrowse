"""Main browser window — modern minimal native UI.

Native Linux stack: GTK4 for the shell, WebKitGTK (WebKit2GTK) for page
rendering. This is the Linux equivalent of Search's SwiftUI/AppKit +
WKWebView shell.

Layout (minimal, lightweight):

- Tab strip across the top (new tab, close, tab titles).
- Address / search bar below the tabs.
- Web view filling the rest of the window.

Not yet ported from Search: reading mode, ad blocker, picture-in-picture,
keychain passwords, extensions, split view, spaces, iCloud sync. These are
tracked as follow-up work, not claimed as done.
"""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("WebKit2", "4.0")

from gi.repository import Gtk, Gdk, WebKit2  # noqa: E402

from xeHbrowse.tabs import Tab


class BrowserWindow(Gtk.ApplicationWindow):
    def __init__(self, application, **kwargs):
        super().__init__(application=application, title="XEHbrowse", **kwargs)
        self.set_default_size(1100, 740)
        self.set_resizable(True)

        self.tabs = []          # list of Tab
        self.active_index = -1  # index of the shown tab

        # Root layout: tab strip, address bar, content.
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        root.set_spacing(0)
        self.set_child(root)

        # ---- tab strip ----
        self.tab_strip = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.tab_strip.set_hexpand(True)
        self.tab_strip.set_margin_top(4)
        self.tab_strip.set_margin_start(6)
        self.tab_strip.set_margin_end(6)
        self.tab_strip.set_margin_bottom(4)
        root.append(self.tab_strip)

        new_tab_button = Gtk.Button(label="+")
        new_tab_button.set_tooltip_text("New tab")
        new_tab_button.connect("clicked", self._on_new_tab)
        self.tab_strip.append(new_tab_button)

        self.tab_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.tab_box.set_hexpand(True)
        self.tab_strip.append(self.tab_box)

        # ---- address bar ----
        address_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        address_bar.set_hexpand(True)
        address_bar.set_margin_top(6)
        address_bar.set_margin_start(6)
        address_bar.set_margin_end(6)
        address_bar.set_margin_bottom(6)
        root.append(address_bar)

        self.back_button = Gtk.Button(label="<")
        self.back_button.set_sensitive(False)
        self.back_button.connect("clicked", self._on_back)
        address_bar.append(self.back_button)

        self.forward_button = Gtk.Button(label=">")
        self.forward_button.set_sensitive(False)
        self.forward_button.connect("clicked", self._on_forward)
        address_bar.append(self.forward_button)

        self.reload_button = Gtk.Button(label="Reload")
        self.reload_button.connect("clicked", self._on_reload)
        address_bar.append(self.reload_button)

        sep = Gtk.Separator(orientation=Gtk.Orientation.VERTICAL)
        sep.set_margin_start(6)
        sep.set_margin_end(6)
        address_bar.append(sep)

        self.address_entry = Gtk.Entry()
        self.address_entry.set_hexpand(True)
        self.address_entry.set_placeholder_text("Type an address or a search term")
        self.address_entry.connect("activate", self._on_address_activate)
        address_bar.append(self.address_entry)

        # ---- content: one web view shown at a time ----
        self.stack = Gtk.Stack()
        self.stack.set_hexpand(True)
        self.stack.set_vexpand(True)
        root.append(self.stack)

        # Start with one tab.
        self._add_tab_ui("https://example.com")

        self._apply_css()

    def _apply_css(self):
        css = b"""
        button.active-tab {
            font-weight: bold;
            border-bottom: 2px solid #0a74da;
        }
        .flat-button {
            min-width: 0;
            min-height: 0;
            padding: 4px 8px;
        }
        entry {
            min-height: 32px;
        }
        """
        provider = Gtk.CssProvider()
        provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

    # ---- tab management ----

    def _add_tab_ui(self, uri):
        tab = Tab(uri)
        index = len(self.tabs)
        self.tabs.append(tab)

        # Tab button.
        btn = Gtk.Button(label=tab.title)
        btn.set_tooltip_text(uri)
        btn.connect("clicked", lambda _b, i=index: self._switch_tab(i))
        self.tab_box.append(btn)
        tab.btn = btn

        # Stack page holding the web view.
        self.stack.add_named(tab.web_view, str(index))
        tab.stack_name = str(index)

        self._switch_tab(index)

    def _switch_tab(self, index):
        if index < 0 or index >= len(self.tabs):
            return
        self.active_index = index
        tab = self.tabs[index]

        # Highlight the active tab button.
        for i, t in enumerate(self.tabs):
            t.btn.set_css_classes(["active-tab"] if i == index else [])

        self.stack.set_visible_child_name(tab.stack_name)
        self._refresh_address_and_title(tab)
        self._refresh_nav_buttons(tab)

    def _close_tab(self, index):
        if not self.tabs:
            return
        tab = self.tabs.pop(index)
        self.tab_box.remove(tab.btn)
        self.stack.remove(tab.web_view)
        if not self.tabs:
            self.active_index = -1
            self.address_entry.set_text("")
            self.back_button.set_sensitive(False)
            self.forward_button.set_sensitive(False)
            self.set_title("XEHbrowse")
        elif index >= len(self.tabs):
            self._switch_tab(len(self.tabs) - 1)
        else:
            self._switch_tab(index)

    def _refresh_address_and_title(self, tab):
        uri = tab.web_view.get_uri()
        if uri:
            self.address_entry.set_text(uri)
        title = tab.web_view.get_title() or tab.title
        self.set_title(title + " — XEHbrowse")

    def _refresh_nav_buttons(self, tab):
        self.back_button.set_sensitive(tab.web_view.can_go_back())
        self.forward_button.set_sensitive(tab.web_view.can_go_forward())

    # ---- actions ----

    def _on_new_tab(self, _button):
        self._add_tab_ui("https://example.com")

    def _on_back(self, _button):
        if self.active_index >= 0:
            self.tabs[self.active_index].web_view.go_back()

    def _on_forward(self, _button):
        if self.active_index >= 0:
            self.tabs[self.active_index].web_view.go_forward()

    def _on_reload(self, _button):
        if self.active_index >= 0:
            self.tabs[self.active_index].web_view.reload()

    def _on_address_activate(self, entry):
        if self.active_index < 0:
            return
        uri = entry.get_text().strip()
        if not uri:
            return
        if "://" not in uri and "." not in uri:
            uri = "https://www.google.com/search?q=" + uri
        elif "://" not in uri:
            uri = "https://" + uri
        self.tabs[self.active_index].web_view.load_uri(uri)
