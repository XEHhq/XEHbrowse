# Changelog

All notable changes to XEHbrowse will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this
project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Initial Linux port of XEHbrowse, rebranded from Search (Office Commun, MIT).
- GTK4 + WebKitGTK browser shell using the platform's native web renderer.
- Lightweight minimal modern UI: compact tab strip, omnibox (address + search
  bar), back/forward/reload, custom-styled (no default-widget chrome).
- Multiple tabs with title/favicon tracking and close.
- Reading mode (Ctrl+R): strips the page to the article.
- Ad blocker / content rules (Shield): on by default, blocks trackers at the
  network level.
- Theme: light / dark / system.
- Project documentation: README, CREDITS, CONTRIBUTING, SECURITY, .env.example.
- GitHub Actions CI workflow for Linux build and test.
- RULES.md workspace rule: no local builds, tests, or heavy/long-running tasks.
- LICENSE under the XEH Product License (placeholder pending full legal text).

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
