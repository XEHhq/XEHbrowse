# XEHbrowse

A small, fast, quiet web browser for Linux, developed by the XEHHQ team.

XEHbrowse is a port of [Search](https://github.com/driceroland/Search.git) (Office Commun, MIT licensed) from macOS to Linux. The macOS original renders pages with WebKit/WKWebView inside a SwiftUI + AppKit shell. On Linux, XEHbrowse uses the platform's native web rendering engine (WebKitGTK, the system web engine used by the GNOME desktop) instead of bundling a second copy of Chromium.

## Attribution

The initial code is derived from https://github.com/driceroland/Search.git, branch `main`, commit `2cf0dddb`. From that point on it is completely developed by xeh and the XEHHQ team. See [CREDITS.md](CREDITS.md).

## Contributors

This repository is maintained under the XEHHQ organization by:
- bitzzzdev (GitHub / GitLab)
- bitzzdev (GitHub / GitLab)

## Status

Early port. The Linux version is under active development and is not yet feature-complete compared with the macOS original.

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
