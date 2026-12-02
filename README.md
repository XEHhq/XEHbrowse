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

In progress / not yet done (scaffolding added):
- Chrome extensions via WebKit's extension engine (Extensions service +
  shimmed API list; full unpacked loading / Chrome Web Store install follow-up)
- Spaces (named tab groups persisted across restarts; split-view widths per
  space and drag-a-tab-between-spaces follow-up)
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
