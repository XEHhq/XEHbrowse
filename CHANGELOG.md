# Changelog

All notable changes to XEHbrowse will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this
project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Initial Linux port of XEHbrowse, rebranded from Search (Office Commun, MIT).
- GTK4 + WebKitGTK browser shell using the platform's native web renderer.
- Project documentation: README, CREDITS, CONTRIBUTING, SECURITY, .env.example.
- GitHub Actions CI workflow for Linux build and test.
- RULES.md workspace rule: no local builds, tests, or heavy/long-running tasks.
- LICENSE under the XEH Product License (placeholder pending full legal text).

### Changed
- Rebranded from "Search" to "XEHbrowse" across README, docs, and code.
- Switched the rendering stack from macOS SwiftUI/AppKit + WKWebView to Linux
  GTK4 + WebKitGTK (the system's native web rendering engine on Linux).

### Removed
- None yet (initial port).

### Security
- None yet.
