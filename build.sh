#!/usr/bin/env bash
# build.sh — build the xehbrowse release tarball (intended for CI).
#
# Usage: ./build.sh
#
# Produces dist/xehbrowse-linux.tar.gz containing the xehbrowse launcher and
# the xeHbrowse Python package, so the launcher works on any distro with
# GTK4, WebKitGTK, and PyGObject installed.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

echo "building xehbrowse release tarball..." >&2

BUILD_DIR="dist/xehbrowse-pkg"
rm -rf "$BUILD_DIR" dist/xehbrowse-linux.tar.gz
mkdir -p "$BUILD_DIR"

# Copy the xeHbrowse Python package.
cp -r xeHbrowse "$BUILD_DIR/xeHbrowse"

# Launcher script: resolves symlinks (readlink -f) so PYTHONPATH points to the
# directory that actually contains the xeHbrowse package, not the symlink
# location in ~/.local/bin.
cat > "$BUILD_DIR/xehbrowse" <<'EOF'
#!/bin/sh
SCRIPT="$(readlink -f "$0")"
DIR="$(cd "$(dirname "$SCRIPT")" && pwd)"
export PYTHONPATH="$DIR"
exec python3 -m xeHbrowse.app "$@"
EOF
chmod +x "$BUILD_DIR/xehbrowse"

# Create the tarball.
tar -czf dist/xehbrowse-linux.tar.gz -C dist xehbrowse-pkg
rm -rf "$BUILD_DIR"

echo "tarball: $ROOT/dist/xehbrowse-linux.tar.gz" >&2
ls -lh "$ROOT/dist/xehbrowse-linux.tar.gz"
