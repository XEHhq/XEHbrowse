"""Downloads panel.

Search has a downloads panel (searchable, one keystroke away). This is the
lightweight first pass: a list of downloads with uri, path, state and time,
shown in a popover/panel. Downloads are recorded via storage.Downloads.
"""

import gi

gi.require_version("Gtk", "4.0")

from gi.repository import Gtk  # noqa: E402


class DownloadsPanel(Gtk.Box):
    def __init__(self, downloads):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.set_spacing(0)
        self.set_margin_top(6)
        self.set_margin_start(6)
        self.set_margin_end(6)
        self.set_margin_bottom(6)

        label = Gtk.Label(label="Downloads")
        label.set_xalign(0)
        label.set_hexpand(True)
        label.set_margin_bottom(4)
        self.append(label)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_hexpand(True)
        scrolled.set_vexpand(True)
        scrolled.set_min_content_height(260)
        self.append(scrolled)

        self.list_box = Gtk.ListBox()
        self.list_box.set_selection_mode(Gtk.SelectionMode.NONE)
        scrolled.set_child(self.list_box)

        self.downloads = downloads
        self.refresh()

    def refresh(self):
        for child in self.list_box.get_children():
            self.list_box.remove(child)
        for d in reversed(self.downloads.all()):
            row = Gtk.ListBoxRow()
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
            box.set_margin_top(4)
            box.set_margin_bottom(4)
            box.set_margin_start(6)
            box.set_margin_end(6)
            info = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            info.set_hexpand(True)
            name = Gtk.Label(label=d.get("uri", ""))
            name.set_xalign(0)
            name.set_ellipsize(Pango.EllipsizeMode.END)
            meta = Gtk.Label(label=d.get("path", "") + "  ·  " + d.get("state", ""))
            meta.set_xalign(0)
            meta.set_margin_top(2)
            meta.add_css_class("caption")
            info.append(name)
            info.append(meta)
            box.append(info)
            row.set_child(box)
            self.list_box.append(row)
        self.list_box.show()


import gi  # noqa: E402

gi.require_version("Pango", "1.0")
from gi.repository import Pango  # noqa: E402
