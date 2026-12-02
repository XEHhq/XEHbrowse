#!/usr/bin/env bash
# install.sh — install or update XEHbrowse via curl.
#
#   curl -fsSL https://raw.githubusercontent.com/XEHhq/XEHbrowse/dev/install.sh | sh
#     (prompts to pick stable / beta / alpha; use a flag to skip)
#   curl -fsSL ... | sh -s -- --stable   # latest stable (from prod)
#   curl -fsSL ... | sh -s -- -s         # shorthand for --stable
#   curl -fsSL ... | sh -s -- --beta     # latest beta (from pre-prod)
#   curl -fsSL ... | sh -s -- -b         # shorthand for --beta
#   curl -fsSL ... | sh -s -- --alpha    # latest alpha (from dev)
#   curl -fsSL ... | sh -s -- -a         # shorthand for --alpha
#   curl -fsSL ... | sh -s -- --upgrade  # upgrade to latest build of channel
#
# Installs the xehbrowse launcher to ~/.local/bin/xehbrowse and the
# system GTK4 + WebKitGTK libraries it depends on. Releases are public,
# so no token is needed to fetch them.
set -euo pipefail

BIN_NAME="xehbrowse"
INSTALL_DIR="${XEHBROWSE_INSTALL_DIR:-$HOME/.local/bin}"
REPO="XEHhq/XEHbrowse"

upgrade=0
channel=""
while [ $# -gt 0 ]; do
    case "$1" in
        --upgrade|-u) upgrade=1 ; shift ;;
        --stable|-s) channel="stable" ; shift ;;
        --beta|-b) channel="beta" ; shift ;;
        --alpha|-a) channel="alpha" ; shift ;;
        --channel|-c) channel="$2"; shift 2 ;;
        --help|-h)
            echo "Usage: $0 [--upgrade] [--stable|--beta|--alpha|--channel <name>]"; exit 0 ;;
        *) echo "unknown option: $1" >&2; exit 2 ;;
    esac
done

have() { command -v "$1" >/dev/null 2>&1; }

echo "==> XEHbrowse installer"

# --- system dependencies (GTK4 + WebKitGTK) ---
if have apt-get; then
    echo "==> installing system dependencies (GTK4 + WebKitGTK)..."
    sudo apt-get update -y
    sudo apt-get install -y libgtk-4-0 libwebkit2gtk-4.1-0 gir1.2-webkit2-4.1 python3-gi
elif have dnf; then
    sudo dnf install -y gtk4 webkit2gtk-4.1 python3-gobject
elif have pacman; then
    echo "==> installing system dependencies (GTK4 + WebKitGTK)..."
    sudo pacman -Sy --needed --noconfirm gtk4 webkit2gtk-4.1 python-gobject
elif have zypper; then
    sudo zypper install -y gtk4 webkit2gtk-4-1 python3-gobject
else
    echo "==> warning: no supported package manager found; install GTK4 + WebKitGTK and Python GObject manually" >&2
fi

# --- choose a release channel ---
# Channel mapping: stable <- prod, beta <- pre-prod, alpha <- dev
if [ -z "$channel" ]; then
    # Try to prompt interactively. When run via `curl ... | sh`, stdin is a
    # pipe, so read from the controlling terminal (/dev/tty) if available.
    if [ -t 0 ]; then
        tty_in=0
    elif [ -r /dev/tty ]; then
        tty_in=/dev/tty
    else
        tty_in=""
    fi

    if [ -n "$tty_in" ]; then
        echo "Select a release channel:"
        echo "  1) stable  (latest from prod)"
        echo "  2) beta    (latest from pre-prod)"
        echo "  3) alpha   (latest from dev)"
        printf "Choice [1-3]: "
        if [ "$tty_in" = "0" ]; then
            read -r choice
        else
            read -r choice < "$tty_in"
        fi
        case "$choice" in
            1) channel="stable" ;;
            2) channel="beta" ;;
            3) channel="alpha" ;;
            *) echo "invalid choice: $choice" >&2; exit 2 ;;
        esac
    else
        # Non-interactive (no terminal available): default to stable.
        echo "Non-interactive session: defaulting to stable channel (use --stable/--beta/--alpha to override)."
        channel="stable"
    fi
fi

case "$channel" in
    stable) TAG="stable"; SOURCE_BRANCH="prod" ;;
    beta)   TAG="beta";   SOURCE_BRANCH="pre-prod" ;;
    alpha)  TAG="alpha";  SOURCE_BRANCH="dev" ;;
    *) echo "unknown channel: $channel" >&2; exit 2 ;;
esac

echo "==> channel: $channel (built from $SOURCE_BRANCH)"

mkdir -p "$INSTALL_DIR"

# --- download the launcher for the chosen channel ---
# Prefer the GitHub CLI (gh) to download the release asset. Fall back to curl
# when gh is unavailable (releases are public, so a token is optional).
ASSET_URL="https://github.com/$REPO/releases/download/$TAG/xehbrowse"
DOWNLOADED=0

if command -v gh >/dev/null 2>&1; then
    echo "==> downloading $BIN_NAME ($channel) via gh"
    if gh release download "$TAG" \
        --repo "$REPO" \
        --pattern "xehbrowse" \
        --dir "$INSTALL_DIR" \
        --clobber 2>/dev/null; then
        mv -f "$INSTALL_DIR/xehbrowse" "$INSTALL_DIR/$BIN_NAME" 2>/dev/null || true
        chmod +x "$INSTALL_DIR/$BIN_NAME"
        DOWNLOADED=1
    else
        echo "==> gh download failed; trying curl..." >&2
    fi
fi

if [ "$DOWNLOADED" -eq 0 ]; then
    # Releases are public; no token is required. GITHUB_TOKEN is optional.
    TOKEN="${GITHUB_TOKEN:-${XEHBROWSE_GITHUB_TOKEN:-}}"
    echo "==> downloading $BIN_NAME ($channel) from $ASSET_URL"
    if [ -n "$TOKEN" ]; then
        curl -fsSL -H "Authorization: token $TOKEN" -L -o "$INSTALL_DIR/$BIN_NAME" "$ASSET_URL"
    else
        curl -fsSL -L -o "$INSTALL_DIR/$BIN_NAME" "$ASSET_URL"
    fi
    chmod +x "$INSTALL_DIR/$BIN_NAME"
fi

# --- desktop entry ---
DESKTOP_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
mkdir -p "$DESKTOP_DIR"
cat > "$DESKTOP_DIR/xehbrowse.desktop" <<DESKTOP
[Desktop Entry]
Name=XEHbrowse
GenericName=Web Browser
Comment=A small, fast, quiet web browser for Linux
Exec=$INSTALL_DIR/xehbrowse
Icon=web-browser
Terminal=false
Type=Application
Categories=Network;WebBrowser;
Keywords=web;browser;xeHbrowse;xehbrowse;
DESKTOP

INSTALLED_VERSION=$("$INSTALL_DIR/$BIN_NAME" --version 2>/dev/null || echo "unknown")
echo "==> installed $BIN_NAME v$INSTALLED_VERSION to $INSTALL_DIR/$BIN_NAME (channel: $channel)"
echo "==> desktop entry: $DESKTOP_DIR/xehbrowse.desktop"
if ! echo "$PATH" | tr ':' '\n' | grep -qx "$INSTALL_DIR"; then
    echo "==> add $INSTALL_DIR to your PATH, then run: xehbrowse" >&2
fi

if [ "$upgrade" -eq 1 ]; then
    echo "==> upgrade complete (channel: $channel)"
else
    echo "==> install complete. Run: xehbrowse"
fi
