#!/usr/bin/env bash
# install.sh — install or update XEHbrowse via curl.
#
#   curl -fsSL https://raw.githubusercontent.com/XEHhq/XEHbrowse/main/install.sh | sh
#   curl -fsSL ... | sh -s -- --upgrade   # update to the latest build
#
# Installs the standalone XEHbrowse binary to ~/.local/bin/xeHbrowse and the
# system GTK4 + WebKitGTK libraries it depends on (apt, Debian/Ubuntu).
set -euo pipefail

BIN_NAME="xeHbrowse"
INSTALL_DIR="${XEHBROWSE_INSTALL_DIR:-$HOME/.local/bin}"
REPO="XEHhq/XEHbrowse"
BRANCH="main"

upgrade=0
while [ $# -gt 0 ]; do
    case "$1" in
        --upgrade|-u) upgrade=1 ; shift ;;
        --help|-h)
            echo "Usage: $0 [--upgrade]"; exit 0 ;;
        *) echo "unknown option: $1" >&2; exit 2 ;;
    esac
done

have() { command -v "$1" >/dev/null 2>&1; }

echo "==> XEHbrowse installer"

# --- system dependencies (GTK4 + WebKitGTK) ---
if have apt-get; then
    echo "==> installing system dependencies (GTK4 + WebKitGTK)..."
    sudo apt-get update -y
    sudo apt-get install -y libgtk-4-0 libwebkit2gtk-4.1-0 gir1.2-webkit2-4.1
elif have dnf; then
    sudo dnf install -y gtk4-webkit2gtk
elif have pacman; then
    sudo pacman -S --needed gtk4 webkit2gtk
else
    echo "==> warning: no supported package manager found; install GTK4 + WebKitGTK manually" >&2
fi

mkdir -p "$INSTALL_DIR"

# --- download the latest binary ---
# For a private repo this requires a GitHub token with repo read access, set
# via GITHUB_TOKEN or XEHBROWSE_GITHUB_TOKEN, e.g.:
#   GITHUB_TOKEN=ghp_xxx curl ... | sh
TOKEN="${GITHUB_TOKEN:-${XEHBROWSE_GITHUB_TOKEN:-}}"
AUTH_FLAG=""
if [ -n "$TOKEN" ]; then
    AUTH_FLAG="-H \"Authorization: token $TOKEN\""
fi

# Resolve the latest release asset URL for the Linux binary.
API_URL="https://api.github.com/repos/$REPO/releases/latest"
if [ -n "$TOKEN" ]; then
    release_json=$(curl -fsSL -H "Authorization: token $TOKEN" "$API_URL" || true)
else
    release_json=$(curl -fsSL "$API_URL" || true)
fi

asset_url=""
if [ -n "$release_json" ]; then
    asset_url=$(echo "$release_json" \
        | grep '"browser_download_url"' \
        | grep "xeHbrowse" \
        | head -n 1 \
        | cut -d '"' -f 4)
fi

if [ -z "$asset_url" ]; then
    # Fallback: build from source is not supported by this installer; tell the
    # user to clone and run build.sh instead.
    echo "==> no release asset found for $REPO." >&2
    echo "==> clone the repo and run ./build.sh to build locally, or publish a release first." >&2
    exit 1
fi

echo "==> downloading $BIN_NAME from $asset_url"
if [ -n "$TOKEN" ]; then
    curl -fsSL -H "Authorization: token $TOKEN" -o "$INSTALL_DIR/$BIN_NAME" "$asset_url"
else
    curl -fsSL -o "$INSTALL_DIR/$BIN_NAME" "$asset_url"
fi
chmod +x "$INSTALL_DIR/$BIN_NAME"

echo "==> installed $BIN_NAME to $INSTALL_DIR/$BIN_NAME"
if ! echo "$PATH" | tr ':' '\n' | grep -qx "$INSTALL_DIR"; then
    echo "==> add $INSTALL_DIR to your PATH, then run: xeHbrowse" >&2
fi

if [ "$upgrade" -eq 1 ]; then
    echo "==> upgrade complete"
else
    echo "==> install complete. Run: xeHbrowse"
fi
