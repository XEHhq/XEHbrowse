# XEHbrowse

A small, fast, quiet web browser for Linux, developed by the XEHHQ team.

XEHbrowse is a port of [Search](https://github.com/driceroland/Search.git) (Office Commun, MIT licensed) from macOS to Linux. The macOS original renders pages with WebKit/WKWebView inside a SwiftUI + AppKit shell. On Linux, XEHbrowse uses the platform's native web rendering engine — GTK4 for the shell and WebKitGTK/WebKit2GTK for pages — instead of bundling a second copy of Chromium. The UI is a lightweight, minimal modern design (tabs across the top, one address/search bar, the page filling the rest), native to Linux rather than a macOS look carried over.

## Attribution

The initial code is derived from https://github.com/driceroland/Search.git, branch `main`, commit `2cf0dddb`. From that point on it is completely developed by xeh and the XEHHQ team. See [CREDITS.md](CREDITS.md).

## Contributors

This repository is maintained under the XEHHQ organization by:
- bitzzzdev (GitHub / GitLab)
- bitzzdev (GitHub / GitLab)

## Status

Early port. The Linux version is under active development and is not yet feature-complete compared with the macOS original.

### Feature porting status (goal: every Search feature intact)

Done:
- Native GTK4 shell + WebKitGTK page rendering
- Multiple tabs (new tab, close, switch, title/favicon tracking)
- Back / forward / reload
- Omnibox: address bar that doubles as a search bar
- Page title and URI tracking
- Reading mode (Ctrl+R): strips the page to the article
- Ad blocker / content rules (Shield): on by default, blocks trackers at the network level
- Theme: light / dark / system

Port in progress / not yet done (Search had these; the aim is to keep every one):
- Picture-in-picture video
- Passwords & keyring (Linux: libsecret/Secret Service, not macOS keychain)
- Chrome extensions via WebKit's extension engine
- Split view / spaces
- Bookmarks, history, downloads panels
- Auto-updater
- Pinned-tab persistence and session restore
- iCloud-style sync (Linux equivalent)

None of the not-yet-ported features are claimed as implemented. They are ported incrementally on `dev`.

## Getting started

XEHbrowse is a Linux port and is built and tested in GitHub Actions. Do not run builds, tests, or other heavy/long-running tasks locally — see [RULES.md](RULES.md).

1. Fork or clone this repository (make your fork private if desired — GitHub repository visibility is set on GitHub, not in git).
2. Install the GTK4 and WebKitGTK development packages for your distribution, plus Python 3 and PyGObject.
3. Review `.github/workflows/ci.yml` for the exact build and test commands run in CI.

### Running (unverified locally)

```
python3 -m xeHbrowse.app
```

This command has not been run locally (builds and tests are CI-only by workspace rule). Treat it as unverified until CI passes.

## License

XEHbrowse is released under the XEH Product License. See [LICENSE](LICENSE).

The original Search code remains MIT licensed (Copyright (c) 2026 Office Commun) and is attributed in [CREDITS.md](CREDITS.md).

## Security

Please report security issues privately. See [SECURITY.md](SECURITY.md).
