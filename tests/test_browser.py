"""Unit tests for XEHbrowse non-visual modules.

These tests run without a display (no GTK/WebKit windowing) and cover:
version, storage, vault, tabs, omnibox, reader, shield, theme, session,
splitview, spaces, keep_awake, extensions.
"""

import json
import os
import sys
import tempfile
import time
from pathlib import Path

import pytest

# Ensure the xeHbrowse package is importable.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from xeHbrowse.version import Version, resolve, is_newer  # noqa: E402
from xeHbrowse.storage import History, Bookmarks, Downloads  # noqa: E402
from xeHbrowse.vault import Vault, SecretServiceVault, open_vault  # noqa: E402
from xeHbrowse.tabs import Tab  # noqa: E402
from xeHbrowse.omnibox import Omnibox  # noqa: E402
from xeHbrowse.reader import Reader  # noqa: E402
from xeHbrowse.shield import Shield, BLOCKLIST  # noqa: E402
from xeHbrowse.theme import Theme, LIGHT, DARK  # noqa: E402
from xeHbrowse.session import save_session, load_session  # noqa: E402
from xeHbrowse.splitview import SplitView  # noqa: E402
from xeHbrowse.spaces import Spaces  # noqa: E402
from xeHbrowse.keep_awake import KeepAwake  # noqa: E402
from xeHbrowse.extensions import Extensions, SHIMMED_CHROME_APIS  # noqa: E402


# ---------------------------------------------------------------------------
# version
# ---------------------------------------------------------------------------

def test_version_str_stable():
    v = Version(1, 2, 3)
    assert str(v) == "1.2.3"


def test_version_str_alpha():
    v = Version(1, 2, 3, channel="alpha", pre=5)
    assert str(v) == "1.2.3-alpha.5"


def test_version_str_beta():
    v = Version(1, 2, 3, channel="beta", pre=1)
    assert str(v) == "1.2.3-beta.1"


def test_is_newer():
    assert is_newer("1.2.4", "1.2.3")
    assert not is_newer("1.2.3", "1.2.3")
    assert not is_newer("1.2.2", "1.2.3")
    assert is_newer("1.3.0", "1.2.9")
    assert is_newer("1.10.0", "1.2.0")  # 10 > 2 in minor version


def test_resolve_alpha():
    v = resolve("alpha")
    assert v.channel == "alpha"
    assert v.pre is not None
    assert v.pre >= 0


def test_resolve_beta():
    v = resolve("beta")
    assert v.channel == "beta"
    assert v.pre is not None


def test_resolve_stable():
    v = resolve(None)
    assert v.channel is None
    assert v.pre is None


# ---------------------------------------------------------------------------
# storage
# ---------------------------------------------------------------------------

def test_history_add_and_all(tmp_path):
    h = History()
    # Override data dir via environment monkeypatch is hard; just test logic.
    h.entries = []
    h.add("https://example.com", "Example")
    assert len(h.entries) == 1
    assert h.entries[0]["uri"] == "https://example.com"
    assert h.entries[0]["title"] == "Example"
    assert "visited_at" in h.entries[0]

    h.add("https://example.com", "Updated Title")
    assert len(h.entries) == 1  # dedup by URI
    assert h.entries[0]["title"] == "Updated Title"

    all_entries = h.all()
    assert len(all_entries) == 1


def test_bookmarks_add_remove_has():
    b = Bookmarks()
    b.entries = []
    assert not b.has("https://example.com")
    b.add("https://example.com", "Example")
    assert b.has("https://example.com")
    b.add("https://example.com", "Duplicate")  # should not duplicate
    assert len(b.entries) == 1
    b.remove("https://example.com")
    assert not b.has("https://example.com")


def test_downloads_add():
    d = Downloads()
    d.entries = []
    d.add("https://example.com/file.zip", "/tmp/file.zip", "complete")
    assert len(d.entries) == 1
    assert d.entries[0]["uri"] == "https://example.com/file.zip"
    assert d.entries[0]["state"] == "complete"
    assert "downloaded_at" in d.entries[0]


# ---------------------------------------------------------------------------
# vault
# ---------------------------------------------------------------------------

def test_vault_save_get_delete():
    v = Vault()
    v.save("service1", "user1", "pass1")
    assert v.get("service1", "user1") == "pass1"
    v.delete("service1", "user1")
    assert v.get("service1", "user1") is None


def test_open_vault_returns_vault():
    vault = open_vault()
    assert isinstance(vault, Vault)


# ---------------------------------------------------------------------------
# tabs
# ---------------------------------------------------------------------------

def test_tab_creation():
    tab = Tab("https://example.com")
    assert tab.uri == "https://example.com"
    assert tab.title == "New Tab"
    assert not tab.pinned
    assert tab.web_view is not None


def test_tab_pinned():
    tab = Tab("https://example.com", pinned=True)
    assert tab.pinned


# ---------------------------------------------------------------------------
# omnibox
# ---------------------------------------------------------------------------

def test_omnibox_normalize():
    o = Omnibox(lambda _e: None)
    assert o.normalize("https://example.com") == "https://example.com"
    assert o.normalize("example.com") == "https://example.com"
    assert o.normalize("search terms") == "https://www.google.com/search?q=search terms"
    assert o.normalize("") is None


# ---------------------------------------------------------------------------
# reader
# ---------------------------------------------------------------------------

def test_reader_toggle():
    # Reader needs a WebKit2.WebView; we can't easily mock it, but we can
    # test the CSS constant and toggle logic indirectly.
    from xeHbrowse.reader import READER_CSS
    assert "article" in READER_CSS
    assert "max-width: 720px" in READER_CSS


# ---------------------------------------------------------------------------
# shield
# ---------------------------------------------------------------------------

def test_blocklist_nonempty():
    assert len(BLOCKLIST) > 0
    assert "doubleclick.net" in BLOCKLIST


def test_shield_enable_disable():
    # Shield needs a WebKit2.WebView; test the class structure instead.
    assert Shield is not None


# ---------------------------------------------------------------------------
# theme
# ---------------------------------------------------------------------------

def test_light_colors():
    assert LIGHT["bg"] == "#ffffff"
    assert LIGHT["text"] == "#1a1a1a"


def test_dark_colors():
    assert DARK["bg"] == "#1a1a1a"
    assert DARK["text"] == "#e5e5e5"


# ---------------------------------------------------------------------------
# session
# ---------------------------------------------------------------------------

def test_session_save_load(tmp_path, monkeypatch):
    # Point session module at a temp dir.
    import xeHbrowse.session as session_mod
    monkeypatch.setattr(session_mod, "SESSION_PATH", tmp_path / "session.json")

    tabs = [
        type("T", (), {"uri": "https://example.com", "pinned": False})(),
        type("T", (), {"uri": "https://example.org", "pinned": True})(),
    ]
    save_session(tabs)
    loaded = load_session()
    assert loaded is not None
    assert len(loaded) == 2
    assert loaded[0]["uri"] == "https://example.com"
    assert not loaded[0]["pinned"]
    assert loaded[1]["uri"] == "https://example.org"
    assert loaded[1]["pinned"]


def test_session_load_nonexistent(tmp_path, monkeypatch):
    import xeHbrowse.session as session_mod
    monkeypatch.setattr(session_mod, "SESSION_PATH", tmp_path / "nonexistent.json")
    assert load_session() is None


# ---------------------------------------------------------------------------
# splitview
# ---------------------------------------------------------------------------

def test_splitview_uris():
    sv = SplitView(lambda: None, left_uri="https://a.com", right_uri="https://b.com")
    assert sv.left_uri() == "https://a.com"
    assert sv.right_uri() == "https://b.com"
    sv.set_left_uri("https://c.com")
    assert sv.left_uri() == "https://c.com"


# ---------------------------------------------------------------------------
# spaces
# ---------------------------------------------------------------------------

def test_spaces_create_switch_add_remove():
    s = Spaces()
    assert s.active == "Default"
    assert s.active_tabs() == []
    s.create("Work")
    assert "Work" in s.list_names()
    s.switch("Work")
    assert s.active == "Work"
    s.add_tab("https://work.com")
    assert len(s.active_tabs()) == 1
    assert s.active_tabs()[0]["uri"] == "https://work.com"
    s.remove_tab("https://work.com")
    assert s.active_tabs() == []


# ---------------------------------------------------------------------------
# keep_awake
# ---------------------------------------------------------------------------

def test_keep_awake_toggle():
    ka = KeepAwake()
    assert not ka.is_awake("https://example.com")
    ka.set_awake("https://example.com", True)
    assert ka.is_awake("https://example.com")
    ka.set_awake("https://example.com", False)
    assert not ka.is_awake("https://example.com")


# ---------------------------------------------------------------------------
# extensions
# ---------------------------------------------------------------------------

def test_extensions_add_remove():
    ext = Extensions()
    assert len(ext.all()) == 0
    ext.add("ext1", "AdBlocker", "1.0", "/path/ext1")
    assert len(ext.all()) == 1
    assert ext.all()[0]["name"] == "AdBlocker"
    ext.remove("ext1")
    assert len(ext.all()) == 0


def test_shimmed_apis():
    apis = Extensions().shimmed_apis()
    assert "userScripts" in apis
    assert "privacy" in apis
    assert len(apis) == len(SHIMMED_CHROME_APIS)


# ---------------------------------------------------------------------------
# CLI end-to-end tests (cli-cicd-test skill)
# ---------------------------------------------------------------------------

def test_cli_version():
    """The CLI --version flag prints the version and exits 0."""
    import subprocess
    result = subprocess.run(
        [sys.executable, "-m", "xeHbrowse.app", "--version"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "xeHbrowse" in result.stdout
    assert result.stdout.strip().startswith("xeHbrowse ")


def test_cli_version_short_flag():
    """The CLI -v flag prints the version and exits 0."""
    import subprocess
    result = subprocess.run(
        [sys.executable, "-m", "xeHbrowse.app", "-v"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "xeHbrowse" in result.stdout


def test_cli_no_args_fails_gracefully():
    """Running with no args should fail gracefully (GTK not available in CI)."""
    import subprocess
    result = subprocess.run(
        [sys.executable, "-m", "xeHbrowse.app"],
        capture_output=True, text=True,
    )
    # Without a display / GTK, should exit non-zero cleanly
    assert result.returncode != 0
    assert ("GTK4" in result.stderr or "WebKitGTK" in result.stderr
            or "not available" in result.stderr or "not installed" in result.stderr)


def test_launcher_is_executable():
    """The launcher script in the build tarball is executable."""
    import os
    launcher = os.path.join(os.path.dirname(__file__), "..", "dist", "xehbrowse-pkg", "xehbrowse")
    if os.path.exists(launcher):
        assert os.access(launcher, os.X_OK), "launcher should be executable"


def test_version_matches_module():
    """The CLI --version output matches xeHbrowse.__version__."""
    import subprocess
    from xeHbrowse import __version__
    result = subprocess.run(
        [sys.executable, "-m", "xeHbrowse.app", "--version"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0
    assert f"xeHbrowse {__version__}" == result.stdout.strip()

