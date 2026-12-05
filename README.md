# XEHbrowse

A small, fast, quiet web browser for Linux, developed by the XEHHQ team.

XEHbrowse is a small, fast, quiet web browser for Linux, developed by the
XEHHQ team. It takes inspiration from the minimal, quiet UI of
[Search](https://github.com/driceroland/Search.git) (Office Commun) — tabs
that stay out of the way, one address/search field, no toolbar, nothing that
wants your attention — reimagined for Linux using GTK4 for the shell and
WebKitGTK/WebKit2GTK for pages instead of bundling a second copy of Chromium.
Search is the UI inspiration, not the code origin; XEHbrowse is written by
xeh and the XEHHQ team.

## Attribution

Inspired by [Search](https://github.com/driceroland/Search.git) by Office
Commun (Copyright (c) 2026 Office Commun, MIT licensed). See
[CREDITS.md](CREDITS.md).

## Contributors

This repository is maintained under the XEHHQ organization by:
- bitzzzdev (GitHub / GitLab)
- bitzzdev (GitHub / GitLab)

## Status

Early release. XEHbrowse is under active development and is not yet
feature-complete. The goal is to keep every Search feature intact on Linux,
ported incrementally on `dev`.

### Feature status

Done:
- Native GTK4 shell + WebKitGTK page rendering
- Multiple tabs (new tab, close, switch, title/favicon tracking)
- Back / forward / reload
- Omnibox: address bar that doubles as a search bar
- Page title and URI tracking
- Reading mode (Ctrl+R): strips the page to the article
- Ad blocker / content rules (Shield): on by default, blocks trackers at the network level
- Theme: light / dark / system
- Picture-in-picture: float a tab's page in an always-on-top window
- Split view: two pages side by side with a draggable divider
- Passwords & keyring (Linux: Secret Service/libsecret vault, in-memory fallback)
- Bookmarks & history: stored locally (XDG), history recorded on page load
- Downloads panel: recorded downloads shown in a toggleable panel
- Keep-awake: keep selected sites awake (system inhibitor wiring is release follow-up)
- Auto-updater: daily check against GitHub releases
- Session restore: open tabs + pinned state restored on launch

### UI design (Search-inspired)

XEHbrowse's shell takes direct visual and interaction inspiration from
[Search](https://github.com/driceroland/Search.git) (Office Commun):

- **Tabs down the left** — a sidebar row of tabs stays out of the way of
  the page content; each tab shows an icon, a title, and a close button.
- **One omnibox field** — a single address/search bar at the top of the
  content area; no toolbar, no start page, no suggestion sidebar.
- **Minimal, elegant styling** — light theme with rounded corners, subtle
  borders, and hover states; light/dark/system theme resolution via the
  `Theme` module.
- **Nothing in the way** — the page takes the rest of the window; the
  shell only exists to navigate between tabs and enter addresses.

In progress / not yet done (scaffolding added):
- Chrome extensions via WebKit's extension engine (Extensions service +
  shimmed API list; full unpacked loading / Chrome Web Store install follow-up)
- Spaces (named tab groups persisted across restarts; split-view widths per
  space and drag-a-tab-between-spaces follow-up)
- iCloud-style sync (Linux equivalent)

None of the not-yet-ported features are claimed as implemented. They are ported incrementally on `dev`.

## Getting started

XEHbrowse is built and tested in GitHub Actions. Do not run builds, tests, or other heavy/long-running tasks locally — see [RULES.md](RULES.md).

### Install the binary (recommended)

The CI pipeline builds a release tarball on every push to `dev`, `pre-prod`, and `prod`, and publishes it to a release channel:

- **stable** — built from `prod`, installs as command `xehb`
- **beta** — built from `pre-prod`, installs as command `xehb-beta`
- **alpha** — built from `dev`, installs as command `xehb-alpha`

Install with curl:

```
curl -fsSL https://raw.githubusercontent.com/XEHhq/XEHbrowse/dev/install.sh | sh
```

The installer prompts you to pick a channel. To pick non-interactively:

```
curl -fsSL ... | sh -s -- --stable   # installs xehb   (latest stable, from prod)
curl -fsSL ... | sh -s -- -s         # shorthand for --stable
curl -fsSL ... | sh -s -- --beta     # installs xehb-beta (latest beta, from pre-prod)
curl -fsSL ... | sh -s -- -b         # shorthand for --beta
curl -fsSL ... | sh -s -- --alpha    # installs xehb-alpha (latest alpha, from dev)
curl -fsSL ... | sh -s -- -a         # shorthand for --alpha
```

To upgrade to the latest build of your chosen channel:

```
curl -fsSL ... | sh -s -- --upgrade
```

The installer places `xehb` (stable), `xehb-beta` (beta), or `xehb-alpha`
(alpha) in `~/.local/bin` and installs the GTK4 + WebKitGTK system libraries
the launcher depends on. Releases are public, so no token is needed to fetch
them.

### Build from source (maintainers)

```
./build.sh   # runs in CI; produces dist/xehbrowse-linux.tar.gz
```

Do not run `build.sh` locally — builds happen in CI only.

### Running (unverified locally)

```
xehb         # stable channel
xehb-beta    # beta channel
xehb-alpha   # alpha channel
# or, from a source checkout:
python3 -m xeHbrowse.app
```

These commands have not been run locally (builds and tests are CI-only by workspace rule). Treat them as unverified until CI passes.

## License

XEHbrowse is released under the XEH Product License. See [LICENSE](LICENSE).

The original Search code remains MIT licensed (Copyright (c) 2026 Office Commun) and is attributed in [CREDITS.md](CREDITS.md).

## Security

Please report security issues privately. See [SECURITY.md](SECURITY.md).
