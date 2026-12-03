"""Theme: light, dark, or follow the system.

Every colour is a light/dark pair resolved by the window's appearance, so the
rest of the code never knows which mode it is in. Lightweight: one CSS file
applied to the window, toggled by settings or system preference.
"""

from xeHbrowse.gi_versions import require_version

require_version("Gtk", ["4.0", "3.0"])

from gi.repository import Gtk  # noqa: E402

LIGHT = {
    "bg": "#ffffff",
    "surface": "#f7f7f7",
    "text": "#1a1a1a",
    "muted": "#666666",
    "accent": "#0a74da",
    "border": "#d9d9d9",
}
DARK = {
    "bg": "#1a1a1a",
    "surface": "#252525",
    "text": "#e5e5e5",
    "muted": "#999999",
    "accent": "#3a9df5",
    "border": "#3a3a3a",
}


class Theme:
    def __init__(self, window):
        self.window = window
        self.mode = "system"  # system | light | dark
        self._provider = Gtk.CssProvider()
        self._apply()

    def _colors(self):
        if self.mode == "light":
            return LIGHT
        if self.mode == "dark":
            return DARK
        settings = Gtk.Settings.get_default()
        if settings is not None and settings.get_property("gtk-application-prefer-dark-theme"):
            return DARK
        return LIGHT

    def set_mode(self, mode):
        self.mode = mode
        self._apply()

    def _apply(self):
        c = self._colors()
        css = f"""
        window {{
            background-color: {c['bg']};
            color: {c['text']};
            font-family: system-ui, sans-serif;
        }}
        box {{ color: {c['text']}; }}
        entry {{
            background-color: {c['surface']};
            color: {c['text']};
            border: 1px solid {c['border']};
            border-radius: 6px;
            padding: 6px 10px;
            min-height: 34px;
        }}
        button {{
            background-color: {c['surface']};
            color: {c['text']};
            border: 1px solid {c['border']};
            border-radius: 6px;
            padding: 6px 10px;
            min-height: 32px;
        }}
        button.active-tab {{
            font-weight: bold;
            border-bottom: 2px solid {c['accent']};
        }}
        separator {{ color: {c['border']}; }}
        """
        self._provider.load_from_data(css.encode("utf-8"))
        Gtk.StyleContext.add_provider_for_display(
            self.window.get_display(),
            self._provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
