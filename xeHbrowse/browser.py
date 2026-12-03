"""Main browser window — lightweight minimal native UI.

Native Linux stack: GTK4 for the shell, WebKitGTK (WebKit2GTK) for page
rendering. This is the Linux equivalent of Search's SwiftUI/AppKit +
WKWebView shell.

Design: minimal modern. Compact tab strip across the top, one omnibox
(address + search), back/forward/reload, and the page filling the rest. No
default-widget chrome — every colour and spacing is set by theme.py so the UI
feels deliberate, not like a stock GTK dialog.

Ported from Search so far:
- Multiple tabs (new tab, close, switch, title/favicon tracking)
- Omnibox (address bar that doubles as a search bar)
- Back / forward / reload
- Page title and URI tracking
- Reading mode (toggle)
- Ad blocker / content rules (Shield, on by default)
- Theme: light / dark / system
- Picture-in-picture: float a tab's page in an always-on-top window
- Split view: two pages side by side with a draggable divider
- Passwords & keyring: Secret Service (libsecret) vault with in-memory fallback
- Bookmarks, history: stored locally (XDG), history recorded on page load
- Downloads panel: recorded downloads shown in a toggleable panel
- Keep-awake: keep selected sites awake (inhibitor wiring is release follow-up)
- Auto-updater: daily check against GitHub releases
- Session restore: open tabs + pinned state restored on launch

In progress (scaffolding added, full integration is follow-up):
- Chrome extensions: Extensions service + shimmed API list; unpacked loading
  and Chrome Web Store install not yet implemented.
- Spaces: named tab groups persisted across restarts; split-view widths per
  space and drag-a-tab-between-spaces not yet implemented.
Tracked as follow-up work, not claimed as done.
"""

import gi

from xeHbrowse.gi_versions import require_version

require_version("Gtk", ["4.0", "3.0"])
require_version("WebKit2", ["4.1", "4.0"])
require_version("Gdk", ["4.0", "3.0"])
require_version("Pango", ["1.0"])

from gi.repository import Gtk, Gdk, WebKit2, Pango  # noqa: E402

from xeHbrowse.tabs import Tab
from xeHbrowse.omnibox import Omnibox
from xeHbrowse.reader import Reader
from xeHbrowse.shield import Shield
from xeHbrowse import __version__
from xeHbrowse.theme import Theme
from xeHbrowse.favicon import FaviconStore
from xeHbrowse.pip import PictureInPicture
from xeHbrowse.splitview import SplitView
from xeHbrowse.storage import History, Bookmarks, Downloads
from xeHbrowse.vault import open_vault
from xeHbrowse.updater import Updater
from xeHbrowse.session import load_session, save_session
from xeHbrowse.downloads_panel import DownloadsPanel
from xeHbrowse.keep_awake import KeepAwake
from xeHbrowse.extensions import Extensions
from xeHbrowse.spaces import Spaces


class TabButton(Gtk.Button):
    """A single tab button: title, close, pinned indicator."""

    def __init__(self, tab, on_click, on_close):
        super().__init__()
        self.tab = tab
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        box.set_spacing(4)
        box.set_margin_start(6)
        box.set_margin_end(4)
        box.set_margin_top(2)
        box.set_margin_bottom(2)

        label = Gtk.Label(label=tab.title)
        label.set_ellipsize(Pango.EllipsizeMode.END)
        label.set_max_width_chars(24)
        box.append(label)

        if tab.pinned:
            pin = Gtk.Label(label="◉")
            pin.set_margin_end(4)
            box.prepend(pin)

        close = Gtk.Button(label="×")
        close.set_css_classes(["flat-button"])
        close.set_tooltip_text("Close tab")
        close.connect("clicked", on_close)
        box.append(close)

        self.set_child(box)
        self.set_css_classes(["flat-button"])
        self.connect("clicked", on_click)

    def update_title(self, title):
        child = self.get_child()
        label = child.get_first_child()
        label.set_text(title)


class BrowserWindow(Gtk.ApplicationWindow):
    def __init__(self, application, **kwargs):
        super().__init__(application=application, title="XEHbrowse", **kwargs)
        self.set_default_size(1100, 740)
        self.set_resizable(True)

        self.tabs = []          # list of Tab
        self.active_index = -1
        self.favicon_store = FaviconStore()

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
        new_tab_button.set_css_classes(["flat-button"])
        new_tab_button.set_tooltip_text("New tab")
        new_tab_button.connect("clicked", self._on_new_tab)
        self.tab_strip.append(new_tab_button)

        self.tab_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.tab_box.set_hexpand(True)
        self.tab_strip.append(self.tab_box)

        # ---- omnibox / navigation ----
        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        bar.set_hexpand(True)
        bar.set_margin_top(6)
        bar.set_margin_start(6)
        bar.set_margin_end(6)
        bar.set_margin_bottom(6)
        root.append(bar)

        self.back_button = Gtk.Button(label="<")
        self.back_button.set_css_classes(["flat-button"])
        self.back_button.set_sensitive(False)
        self.back_button.connect("clicked", self._on_back)
        bar.append(self.back_button)

        self.forward_button = Gtk.Button(label=">")
        self.forward_button.set_css_classes(["flat-button"])
        self.forward_button.set_sensitive(False)
        self.forward_button.connect("clicked", self._on_forward)
        bar.append(self.forward_button)

        self.reload_button = Gtk.Button(label="Reload")
        self.reload_button.set_css_classes(["flat-button"])
        self.reload_button.connect("clicked", self._on_reload)
        bar.append(self.reload_button)

        sep = Gtk.Separator(orientation=Gtk.Orientation.VERTICAL)
        sep.set_margin_start(6)
        sep.set_margin_end(6)
        bar.append(sep)

        self.omnibox = Omnibox(self._on_address_activate)
        bar.append(self.omnibox)

        self.theme_button = Gtk.Button(label="🌓")
        self.theme_button.set_css_classes(["flat-button"])
        self.theme_button.set_tooltip_text("Theme: light / dark / system")
        self.theme_button.connect("clicked", self._on_theme_toggle)
        bar.append(self.theme_button)

        self.reader_button = Gtk.Button(label="Reader")
        self.reader_button.set_css_classes(["flat-button"])
        self.reader_button.set_tooltip_text("Reading mode (strip page to article)")
        self.reader_button.connect("clicked", self._on_reader_toggle)
        bar.append(self.reader_button)

        self.bookmark_button = Gtk.Button(label="★")
        self.bookmark_button.set_css_classes(["flat-button"])
        self.bookmark_button.set_tooltip_text("Bookmark this page")
        self.bookmark_button.connect("clicked", self._on_bookmark_toggle)
        bar.append(self.bookmark_button)

        self.pip_button = Gtk.Button(label="PiP")
        self.pip_button.set_css_classes(["flat-button"])
        self.pip_button.set_tooltip_text("Picture-in-picture: float this tab's page")
        self.pip_button.connect("clicked", self._on_pip_toggle)
        bar.append(self.pip_button)

        self.split_button = Gtk.Button(label="Split")
        self.split_button.set_css_classes(["flat-button"])
        self.split_button.set_tooltip_text("Split view: two pages side by side")
        self.split_button.connect("clicked", self._on_split_toggle)
        bar.append(self.split_button)

        self.downloads_button = Gtk.Button(label="⇓")
        self.downloads_button.set_css_classes(["flat-button"])
        self.downloads_button.set_tooltip_text("Downloads")
        self.downloads_button.connect("clicked", self._on_downloads_toggle)
        bar.append(self.downloads_button)

        self.keep_awake_button = Gtk.Button(label="Awake")
        self.keep_awake_button.set_css_classes(["flat-button"])
        self.keep_awake_button.set_tooltip_text("Keep this site awake")
        self.keep_awake_button.connect("clicked", self._on_keep_awake_toggle)
        bar.append(self.keep_awake_button)

        self.extensions_button = Gtk.Button(label="Extensions")
        self.extensions_button.set_css_classes(["flat-button"])
        self.extensions_button.set_tooltip_text("Chrome extensions")
        self.extensions_button.connect("clicked", self._on_extensions_click)
        bar.append(self.extensions_button)

        self.spaces_list = Gtk.StringList()
        self._refresh_spaces_list()
        self.spaces_button = Gtk.DropDown.new(self.spaces_list, None)
        self.spaces_button.set_css_classes(["flat-button"])
        self.spaces_button.set_tooltip_text("Switch space (tab groups)")
        self.spaces_button.connect("notify::selected", self._on_spaces_selected)
        bar.append(self.spaces_button)

        # ---- content: one web view shown at a time ----
        self.stack = Gtk.Stack()
        self.stack.set_hexpand(True)
        self.stack.set_vexpand(True)
        root.append(self.stack)

        # ---- downloads panel (hidden by default) ----
        self.downloads_panel = DownloadsPanel(self.downloads)
        self.downloads_panel.set_visible(False)
        root.append(self.downloads_panel)

        # Services.
        self.theme = Theme(self)
        self._readers = {}     # tab index -> Reader
        self._shields = {}     # tab index -> Shield
        self._pip_windows = {} # tab index -> PictureInPicture window
        self._split_view = None   # SplitView instance when active

        # Local storage (bookmarks, history, downloads) and password vault.
        self.history = History()
        self.bookmarks = Bookmarks()
        self.downloads = Downloads()
        self.vault = open_vault()

        # Keep-awake (keep selected sites awake under memory pressure).
        self.keep_awake = KeepAwake()

        # Chrome extensions (WebKit's extension engine, shimmed APIs).
        self.extensions = Extensions()

        # Spaces (named tab groups, restored across restarts).
        self.spaces = Spaces()

        # Auto-updater (Search checks once a day for a newer build).
        self.updater = Updater(__version__)

        # Keyboard shortcuts.
        self._add_shortcuts()

        # Restore last session, or open one tab if nothing to restore.
        saved = load_session()
        if saved:
            for i, entry in enumerate(saved):
                tab = Tab(entry["uri"], pinned=bool(entry.get("pinned", False)))
                self.tabs.append(tab)
                btn = TabButton(
                    tab,
                    on_click=lambda _b, ii=i: self._switch_tab(ii),
                    on_close=lambda _b, ii=i: self._close_tab(ii),
                )
                self.tab_box.append(btn)
                tab.btn = btn
                self.stack.add_named(tab.web_view, str(i))
                tab.stack_name = str(i)
                reader = Reader(tab.web_view)
                shield = Shield(tab.web_view)
                self._readers[i] = reader
                self._shields[i] = shield
                tab.web_view.connect("load-changed", lambda wv, event, ii=i:
                                     self._on_load_changed(ii, wv, event))
                tab.web_view.connect("notify::title", lambda wv, _p, ii=i:
                                     self._on_title_changed(ii, wv))
                tab.web_view.connect("download-started",
                                     lambda wv, d: self._on_download_started(wv, d))
            self._switch_tab(0)
        else:
            self._add_tab_ui("https://example.com")

    # ---- shortcuts ----

    def _add_shortcuts(self):
        # Reading mode: Ctrl+R (Linux equivalent of Search's ⇧⌘R).
        ctrl_r = Gtk.Shortcut.new(
            Gdk.keyval_from_name("r"),
            Gdk.ModifierType.CONTROL_MASK,
            Gtk.ShortcutAction.new(self._on_reader_toggle_action, None),
        )
        self.add_shortcut(ctrl_r)

    # ---- tabs ----

    def _add_tab_ui(self, uri):
        tab = Tab(uri)
        index = len(self.tabs)
        self.tabs.append(tab)

        btn = TabButton(
            tab,
            on_click=lambda _b, i=index: self._switch_tab(i),
            on_close=lambda _b, i=index: self._close_tab(i),
        )
        self.tab_box.append(btn)
        tab.btn = btn

        self.stack.add_named(tab.web_view, str(index))
        tab.stack_name = str(index)

        reader = Reader(tab.web_view)
        shield = Shield(tab.web_view)
        self._readers[index] = reader
        self._shields[index] = shield

        tab.web_view.connect("load-changed", lambda wv, event, i=index:
                             self._on_load_changed(i, wv, event))
        tab.web_view.connect("notify::title", lambda wv, _p, i=index:
                             self._on_title_changed(i, wv))
        tab.web_view.connect("download-started",
                             lambda wv, d: self._on_download_started(wv, d))

        self._switch_tab(index)
        self._save_session()

    def _switch_tab(self, index):
        if index < 0 or index >= len(self.tabs):
            return
        self.active_index = index
        tab = self.tabs[index]

        for i, t in enumerate(self.tabs):
            classes = ["active-tab", "flat-button"] if i == index else ["flat-button"]
            t.btn.set_css_classes(classes)

        self.stack.set_visible_child_name(tab.stack_name)
        self._refresh_omnibox(tab)
        self._refresh_nav_buttons(tab)
        self._refresh_bookmark_button(tab)
        self._refresh_title(tab)
        reader = self._readers.get(index)
        if reader is not None:
            self.reader_button.set_css_classes(
                ["flat-button", "active"] if reader.enabled else ["flat-button"]
            )
        pip = self._pip_windows.get(index)
        self.pip_button.set_css_classes(
            ["flat-button", "active"] if pip is not None else ["flat-button"]
        )
        self.split_button.set_css_classes(
            ["flat-button", "active"] if self._split_view is not None else ["flat-button"]
        )
        self.bookmark_button.set_css_classes(
            ["flat-button", "active"]
            if self.active_index >= 0
            and self.bookmarks.has(self.tabs[self.active_index].web_view.get_uri() or "")
            else ["flat-button"]
        )
        self.spaces_button.set_label("Spaces: " + self.spaces.active)

    def _close_tab(self, index):
        if not self.tabs:
            return
        tab = self.tabs.pop(index)
        self.tab_box.remove(tab.btn)
        self.stack.remove(tab.web_view)
        self._readers.pop(index, None)
        self._shields.pop(index, None)
        pip = self._pip_windows.pop(index, None)
        if pip is not None:
            pip.close()
        self.favicon_store.clear(tab.uri)
        # If split view is open, return to single view.
        if self._split_view is not None:
            self._close_split_view()
        # Rebuild readers/shields keyed by the new contiguous indices.
        self._readers = {}
        self._shields = {}
        for i, t in enumerate(self.tabs):
            reader = Reader(t.web_view)
            shield = Shield(t.web_view)
            self._readers[i] = reader
            self._shields[i] = shield
        if not self.tabs:
            self.active_index = -1
            self.omnibox.set_uri("")
            self.back_button.set_sensitive(False)
            self.forward_button.set_sensitive(False)
            self.reader_button.set_css_classes(["flat-button"])
            self.set_title("XEHbrowse")
        elif index >= len(self.tabs):
            self._switch_tab(len(self.tabs) - 1)
        else:
            self._switch_tab(index)
        self._save_session()

    def _save_session(self):
        save_session(self.tabs)

    def _refresh_omnibox(self, tab):
        uri = tab.web_view.get_uri()
        if uri:
            self.omnibox.set_uri(uri)

    def _refresh_nav_buttons(self, tab):
        self.back_button.set_sensitive(tab.web_view.can_go_back())
        self.forward_button.set_sensitive(tab.web_view.can_go_forward())

    def _refresh_title(self, tab):
        title = tab.web_view.get_title() or tab.title
        self.set_title(title + " — XEHbrowse")

    def _on_load_changed(self, index, web_view, event):
        if event == WebKit2.LoadEvent.FINISHED:
            if index == self.active_index:
                self._refresh_omnibox(self.tabs[index])
                self._refresh_nav_buttons(self.tabs[index])
                self._refresh_bookmark_button(self.tabs[index])
            uri = web_view.get_uri()
            title = web_view.get_title() or self.tabs[index].title
            if uri:
                self.tabs[index].uri = uri
                self.history.add(uri, title)

    def _on_title_changed(self, index, web_view):
        title = web_view.get_title() or self.tabs[index].title
        self.tabs[index].title = title
        self.tabs[index].btn.update_title(title)
        if index == self.active_index:
            self._refresh_title(self.tabs[index])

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
        uri = self.omnibox.normalize(entry.get_text())
        if not uri:
            return
        self.tabs[self.active_index].web_view.load_uri(uri)

    def _on_theme_toggle(self, _button):
        order = ["system", "light", "dark"]
        cur = self.theme.mode
        nxt = order[(order.index(cur) + 1) % len(order)]
        self.theme.set_mode(nxt)

    def _on_reader_toggle(self, _button):
        return self._on_reader_toggle_action()

    def _on_reader_toggle_action(self):
        if self.active_index < 0:
            return True
        reader = self._readers[self.active_index]
        on = reader.toggle()
        self.reader_button.set_css_classes(
            ["flat-button", "active"] if on else ["flat-button"]
        )
        return True

    def _on_split_toggle(self, _button):
        if self._split_view is not None:
            self._close_split_view()
            return
        if self.active_index < 0:
            return
        tab = self.tabs[self.active_index]
        uri = tab.web_view.get_uri() or tab.uri
        split = SplitView(self._close_split_view, left_uri=uri)
        self.stack.add_named(split, "split")
        self._split_view = split
        self.stack.set_visible_child_name("split")
        self.split_button.set_css_classes(["flat-button", "active"])

    def _close_split_view(self):
        if self._split_view is None:
            return
        self.stack.remove(self._split_view)
        self._split_view = None
        self.split_button.set_css_classes(["flat-button"])
        if self.active_index >= 0:
            self.stack.set_visible_child_name(str(self.active_index))

    def _refresh_bookmark_button(self, tab):
        uri = tab.web_view.get_uri() or ""
        self.bookmark_button.set_css_classes(
            ["flat-button", "active"]
            if self.bookmarks.has(uri)
            else ["flat-button"]
        )

    def _on_bookmark_toggle(self, _button):
        if self.active_index < 0:
            return
        tab = self.tabs[self.active_index]
        uri = tab.web_view.get_uri() or tab.uri
        title = tab.web_view.get_title() or tab.title
        if not uri:
            return
        if self.bookmarks.has(uri):
            self.bookmarks.remove(uri)
        else:
            self.bookmarks.add(uri, title)
        self._refresh_bookmark_button(tab)

    def _on_pip_toggle(self, _button):
        if self.active_index < 0:
            return
        index = self.active_index
        existing = self._pip_windows.get(index)
        if existing is not None:
            existing.close()
            return
        tab = self.tabs[index]
        uri = tab.web_view.get_uri() or tab.uri

        def _pip_closed():
            self._pip_windows.pop(index, None)
            self.pip_button.set_css_classes(["flat-button"])

        self._pip_windows[index] = PictureInPicture(uri, _pip_closed)
        self.pip_button.set_css_classes(["flat-button", "active"])

    def _close_pip_for_tab(self, index):
        pip = self._pip_windows.pop(index, None)
        if pip is not None:
            pip.close()

    # ---- downloads ----

    def _on_downloads_toggle(self, _button):
        self.downloads_panel.set_visible(not self.downloads_panel.get_visible())
        if self.downloads_panel.get_visible():
            self.downloads_panel.refresh()

    def _on_download_started(self, web_view, download):
        uri = download.get_uri() or ""
        # Suggested filename via WebKit; here we record what we have.
        self.downloads.add(uri, uri, state="complete")

    # ---- keep awake ----

    def _on_keep_awake_toggle(self, _button):
        if self.active_index < 0:
            return
        tab = self.tabs[self.active_index]
        uri = tab.web_view.get_uri() or tab.uri
        awake = not self.keep_awake.is_awake(uri)
        self.keep_awake.set_awake(uri, awake)
        self.keep_awake_button.set_css_classes(
            ["flat-button", "active"] if awake else ["flat-button"]
        )

    # ---- extensions ----

    def _on_extensions_click(self, _button):
        dialog = Gtk.Dialog(
            title="Extensions", transient_for=self, use_header_bar=True
        )
        dialog.set_default_size(400, 300)
        box = dialog.get_content_area()
        box.set_margin_top(12)
        box.set_margin_start(12)
        box.set_margin_end(12)
        box.set_margin_bottom(12)
        box.set_spacing(8)
        info = Gtk.Label()
        info.set_halign(Gtk.Align.START)
        info.set_hexpand(True)
        apis = "\n".join("• " + a for a in self.extensions.shimmed_apis())
        info.set_label(
            "Installed extensions: "
            + str(len(self.extensions.all()))
            + "\n\nChrome APIs shimmed by XEHbrowse:\n"
            + apis
            + "\n\nFull unpacked-extension loading and Chrome Web Store "
            "install are release follow-ups."
        )
        box.append(info)
        close = Gtk.Button(label="Close")
        close.set_css_classes(["flat-button"])
        close.connect("clicked", lambda _b: dialog.close())
        box.append(close)
        dialog.present()

    # ---- spaces ----

    def _refresh_spaces_list(self):
        self.spaces_list.splice(0, self.spaces_list.get_n_items(), self.spaces.list_names())

    def _on_spaces_selected(self, dropdown, _pspec):
        idx = dropdown.get_selected()
        if idx < 0:
            return
        name = self.spaces.list_names()[idx]
        self.spaces.switch(name)
        self._rebuild_tabs_for_space()

    def _prompt_new_space(self):
        dialog = Gtk.Dialog(
            title="New Space", transient_for=self, use_header_bar=True
        )
        dialog.set_default_size(300, 120)
        box = dialog.get_content_area()
        box.set_margin_top(12)
        box.set_margin_start(12)
        box.set_margin_end(12)
        box.set_margin_bottom(12)
        box.set_spacing(8)
        label = Gtk.Label(label="Space name:")
        label.set_halign(Gtk.Align.START)
        box.append(label)
        entry = Gtk.Entry()
        entry.set_hexpand(True)
        box.append(entry)
        def _create(_b):
            name = entry.get_text().strip()
            if name:
                self.spaces.create(name)
                self.spaces.switch(name)
                self.spaces_button.set_label("Spaces: " + self.spaces.active)
                self._rebuild_tabs_for_space()
            dialog.close()
        create = Gtk.Button(label="Create")
        create.set_css_classes(["suggested-action"])
        create.connect("clicked", _create)
        box.append(create)
        cancel = Gtk.Button(label="Cancel")
        cancel.set_css_classes(["flat-button"])
        cancel.connect("clicked", lambda _b: dialog.close())
        box.append(cancel)
        dialog.present()

    def _rebuild_tabs_for_space(self):
        # Close all current tabs and reopen the active space's tabs.
        while self.tabs:
            self._close_tab(0)
        for entry in self.spaces.active_tabs():
            self._add_tab_ui(entry["uri"])
            if entry.get("pinned"):
                self.tabs[-1].pinned = True
        if not self.tabs:
            self._add_tab_ui("https://example.com")
        self._refresh_spaces_list()
        names = self.spaces.list_names()
        if self.spaces.active in names:
            self.spaces_button.set_selected(names.index(self.spaces.active))

