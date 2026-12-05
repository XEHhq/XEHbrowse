#!/usr/bin/env bash
# install.sh — install or update XEHbrowse via curl.
#
#   curl -fsSL https://raw.githubusercontent.com/XEHhq/XEHbrowse/dev/install.sh | sh
#     (prompts to pick stable / beta / alpha; use a flag to skip)
#   curl -fsSL ... | sh -s -- --stable   # installs xehb   (latest from prod)
#   curl -fsSL ... | sh -s -- -s         # shorthand for --stable
#   curl -fsSL ... | sh -s -- --beta     # installs xehb-beta (latest from pre-prod)
#   curl -fsSL ... | sh -s -- -b         # shorthand for --beta
#   curl -fsSL ... | sh -s -- --alpha    # installs xehb-alpha (latest from dev)
#   curl -fsSL ... | sh -s -- -a         # shorthand for --alpha
#   curl -fsSL ... | sh -s -- --upgrade  # upgrade to latest build of channel
#
# Installs the xehbrowse binary to ~/.local/bin/<command> and creates a
# desktop entry. Releases are public, so no token is needed to fetch them.
set -euo pipefail

REPO="XEHhq/XEHbrowse"
BIN_DIR="${XEHBROWSE_INSTALL_DIR:-$HOME/.local/bin}"
DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/xehbrowse"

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
    sudo apt-get install -y libgtk-4-0 libwebkit2gtk-4.1-0 gir1.2-webkit2-4.1
elif have dnf; then
    sudo dnf install -y gtk4 webkit2gtk-4.1
elif have pacman; then
    echo "==> installing system dependencies (GTK4 + WebKitGTK)..."
    sudo pacman -Sy --needed --noconfirm gtk4 webkit2gtk-4.1
elif have zypper; then
    sudo zypper install -y gtk4 webkit2gtk-4-1
else
    echo "==> warning: no supported package manager found; install GTK4 + WebKitGTK manually" >&2
fi

# --- choose a release channel ---
# Channel mapping: stable <- prod, beta <- pre-prod, alpha <- dev
# Command name: stable -> xehb, beta -> xehb-beta, alpha -> xehb-alpha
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
        echo "  1) stable  (latest from prod)   -> xehb"
        echo "  2) beta    (latest from pre-prod) -> xehb-beta"
        echo "  3) alpha   (latest from dev)    -> xehb-alpha"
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
    stable) TAG="stable"; SOURCE_BRANCH="prod"; CMD="xehb" ;;
    beta)   TAG="beta";   SOURCE_BRANCH="pre-prod"; CMD="xehb-beta" ;;
    alpha)  TAG="alpha";  SOURCE_BRANCH="dev"; CMD="xehb-alpha" ;;
    *) echo "unknown channel: $channel" >&2; exit 2 ;;
esac

echo "==> channel: $channel (built from $SOURCE_BRANCH) -> command: $CMD"

mkdir -p "$DATA_DIR" "$BIN_DIR"

# --- download the release tarball for the chosen channel ---
# Prefer the GitHub CLI (gh) to download the release asset. Fall back to curl
# when gh is unavailable (releases are public, so a token is optional).
ASSET_URL="https://github.com/$REPO/releases/download/$TAG/xehbrowse-linux-x86_64-unknown-linux-gnu.tar.gz"
DOWNLOADED=0

if command -v gh >/dev/null 2>&1; then
    echo "==> downloading xehbrowse ($channel) via gh"
    if gh release download "$TAG" \
        --repo "$REPO" \
        --pattern "xehbrowse-linux-*.tar.gz" \
        --dir "$DATA_DIR" \
        --clobber 2>/dev/null; then
        # gh keeps the original asset filename; normalize to expected name
        TARBALL=$(find "$DATA_DIR" -maxdepth 1 -type f -name 'xehbrowse-linux-*.tar.gz' | head -1)
        if [ -n "$TARBALL" ] && [ "$TARBALL" != "$DATA_DIR/xehbrowse-linux.tar.gz" ]; then
            mv "$TARBALL" "$DATA_DIR/xehbrowse-linux.tar.gz"
        fi
        DOWNLOADED=1
    else
        echo "==> gh download failed; trying curl..." >&2
    fi
fi

if [ "$DOWNLOADED" -eq 0 ]; then
    # Releases are public; no token is required. GITHUB_TOKEN is optional.
    TOKEN="${GITHUB_TOKEN:-${XEHBROWSE_GITHUB_TOKEN:-}}"
    echo "==> downloading xehbrowse ($channel) from $ASSET_URL"
    if [ -n "$TOKEN" ]; then
        curl -fsSL -H "Authorization: token $TOKEN" -L -o "$DATA_DIR/xehbrowse-linux.tar.gz" "$ASSET_URL"
    else
        curl -fsSL -L -o "$DATA_DIR/xehbrowse-linux.tar.gz" "$ASSET_URL"
    fi
fi

# --- extract the tarball ---
echo "==> extracting xehbrowse to $DATA_DIR"
tar -xzf "$DATA_DIR/xehbrowse-linux.tar.gz" -C "$DATA_DIR"
# Tarball contains: xeHbrowse-pkg/xehb  (or xeHbrowse-pkg-<target>/xehb)
EXTRACTED_DIR=$(find "$DATA_DIR" -maxdepth 1 -type d \( -name 'xeHbrowse-pkg-*' -o -name 'xeHbrowse-pkg' \) | head -1)
LAUNCHER="$EXTRACTED_DIR/xehb"

# --- install command binary ---
BIN_PATH="$BIN_DIR/$CMD"
rm -f "$BIN_PATH"
cp "$LAUNCHER" "$BIN_PATH"
chmod +x "$BIN_PATH"

# --- desktop entry ---
DESKTOP_DIR="$DATA_DIR/applications"
mkdir -p "$DESKTOP_DIR"
cat > "$DESKTOP_DIR/xehbrowse.desktop" <<DESKTOP
[Desktop Entry]
Name=XEHbrowse
GenericName=Web Browser
Comment=A small, fast, quiet web browser for Linux ($channel channel)
Exec=$BIN_PATH
Icon=web-browser
Terminal=false
Type=Application
Categories=Network;WebBrowser;
Keywords=web;browser;xehbrowse;xehb;
DESKTOP

# --- report version ---
INSTALLED_VERSION=$("$BIN_PATH" --version 2>/dev/null || echo "unknown")
echo "==> installed xehbrowse v$INSTALLED_VERSION as $BIN_PATH (channel: $channel)"
echo "==> desktop entry: $DESKTOP_DIR/xehbrowse.desktop"
if ! echo "$PATH" | tr ':' '\n' | grep -qx "$BIN_DIR"; then
    echo "==> add $BIN_DIR to your PATH, then run: $CMD" >&2
fi

if [ "$upgrade" -eq 1 ]; then
    echo "==> upgrade complete (channel: $channel, command: $CMD)"
else
    echo "==> install complete. Run: $CMD"
fi
