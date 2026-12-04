"""Main browser window — lightweight minimal native UI.

Native Linux shell: GTK4 for the shell, WebKitGTK (WebKit2GTK) for pages.
Linux equivalent of Search's SwiftUI/AppKit + WKWebView shell.

Design: minimal modern UI — compact tab strip across the top, one omnibox
(address + search bar), back/forward/reload, and the page filling the rest.
No default-widget chrome — every colour and spacing is set by theme.py so the
UI feels deliberate, not like a stock GTK dialog.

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

from gi.repository import Gtk, WebKit2, Gdk, Pango  # noqa: F401

from xeHbrowse.tabs import Tab
from xeHbrowse.omnibox import Omnibox
from xeHbrowse.reader import Reader
from xeHbrowse.shield import Shield
from xeHbrowse import __version__
from xeHbrowse.theme import Theme
from xeHbrowse.favicon import FaviconStore
from xeHbrowse.pip import PictureInPicture
from xeHbrowse.splitview import SplitView
from xeHbrowse.storage import History, Bookmarks
from xeHbrowse.vault import open_vault
from xeHbrowse.updater import Updater
from xeHbrowse.session import load_session, save_session
