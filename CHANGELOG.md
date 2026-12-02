# Changelog

All notable changes to XEHbrowse will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this
project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Initial release of XEHbrowse, rebranded from Search (Office Commun). Search
  is the UI inspiration, not the code origin; XEHbrowse is written by xeh and
  the XEHHQ team.
- GTK4 + WebKitGTK browser shell using the platform's native web renderer.
- Lightweight minimal modern UI: compact tab strip, omnibox (address + search
  bar), back/forward/reload, custom-styled (no default-widget chrome).
- Multiple tabs with title/favicon tracking and close.
- Reading mode (Ctrl+R): strips the page to the article.
- Ad blocker / content rules (Shield): on by default, blocks trackers at the
  network level.
- Theme: light / dark / system.
- Picture-in-picture: float a tab's page in an always-on-top window.
- Split view: two pages side by side with a draggable divider.
- Passwords & keyring: Secret Service (libsecret) vault with in-memory fallback.
- Bookmarks & history: stored locally (XDG_DATA_HOME/xeHbrowse), history
  recorded on page load.
- Auto-updater: daily check against GitHub releases (like Search).
- Session restore: open tabs + pinned state restored on launch.
- Chrome extensions scaffolding: Extensions service + shimmed Chrome API list
  (full unpacked loading / Web Store install is a follow-up).
- Spaces scaffolding: named tab groups persisted across restarts (split-view
  widths per space is a follow-up).
- CI/CD: GitHub Actions `build-binary` job builds a release tarball
  (`xehbrowse-linux.tar.gz`) containing the `xehbrowse` launcher and the
  `xeHbrowse` Python package on every push to `dev`, `pre-prod`, and `prod`,
  and publishes it to a release channel: `dev` → alpha, `pre-prod` → beta,
  `prod` → stable.
- Installer/updater: `install.sh` — `curl | sh` install and `--upgrade`; lets
  the user choose a channel (stable from prod, beta from pre-prod, alpha from
  dev) via `--stable`/`-s`, `--beta`/`-b`, `--alpha`/`-a`, or `--channel`;
  installs the command as `xehb` (stable), `xehb-beta` (beta), or
  `xehb-alpha` (alpha) in `~/.local/bin`, adds a desktop entry, and installs
  GTK4 + WebKitGTK system dependencies.
- Launcher: `xehbrowse` shell launcher bundles the `xeHbrowse` Python package
  and sets PYTHONPATH, so PyGObject/`gi` works correctly on every distro
  (no PyInstaller bundle).
- Desktop entry: `xehbrowse.desktop` installed to
  `$XDG_DATA_HOME/applications` for application menu integration.
- Version numbering: `xeHbrowse/version.py` derives a Semantic Version
  (Major.Minor.Patch) from git tags plus commits since the last tag, with
  channel pre-release tags: stable (prod) = 1.2.3, beta (pre-prod) =
  1.2.3-beta.N, alpha (dev) = 1.2.3-alpha.N. CI publishes each push to the
  matching channel release. `xehb --version` reports the running version.
- Project documentation: README, CREDITS, CONTRIBUTING, SECURITY, .env.example.
- GitHub Actions CI workflow for Linux build and test.
- RULES.md workspace rule: no local builds, tests, or heavy/long-running tasks.
- LICENSE under the XEH Product License (from XEHHQ DEVdots repo).

### Changed
- Rebranded from "Search" to "XEHbrowse" across README, docs, and code.
- Switched the rendering stack from macOS SwiftUI/AppKit + WKWebView to Linux
  GTK4 + WebKitGTK (the system's native web rendering engine on Linux).
- Pinned CI system dependencies to the WebKit2GTK 4.1 package names shipped on
  the Ubuntu runner.
- Replaced the LICENSE placeholder with the real XEH Product License text from
  the XEHHQ DEVdots repo (personal use free, public showcase requires credit,
  commercial use requires a paid license).

### Removed
- Claim that XEHbrowse is a code port of Search; it is now UI inspiration
  only ("inspired by Search"), written by xeh and the XEHHQ team.

### Security
- None yet.

