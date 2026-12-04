#!/usr/bin/env bash
# build.sh — build XEHbrowse release binaries (intended for CI).
#
# Usage: ./build.sh
#
# Produces dist/xehbrowse-linux-<target>.tar.gz containing the xehbrowse
// launcher binary and supporting files, built with Rust for Linux.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

TARGET="${1:-x86_64-unknown-linux-gnu}"

echo "building xehbrowse release binary for ${TARGET}..." >&2

cargo build --release --target "${TARGET}"

BUILD_DIR="dist/xeHbrowse-pkg-${TARGET}"
rm -rf "$BUILD_DIR" "dist/xehbrowse-linux-${TARGET}.tar.gz"
mkdir -p "$BUILD_DIR"

# Copy the compiled binaries
cp "target/${TARGET}/release/xehb" "$BUILD_DIR/xehb"
cp "target/${TARGET}/release/xehb-beta" "$BUILD_DIR/xehb-beta" 2>/dev/null || true
cp "target/${TARGET}/release/xehb-alpha" "$BUILD_DIR/xehb-alpha" 2>/dev/null || true

# Launcher wrapper script (wraps the binary with any env setup if needed)
cat > "$BUILD_DIR/xehbrowse" <<'EOF'
#!/bin/sh
SCRIPT="$(readlink -f "$0")"
DIR="$(cd "$(dirname "$SCRIPT")" && pwd)"
exec "${DIR}/xehb" "$@"
EOF
chmod +x "$BUILD_DIR/xehbrowse"

# Create the tarball
tar -czf "dist/xehbrowse-linux-${TARGET}.tar.gz" -C dist "xeHbrowse-pkg-${TARGET}"
rm -rf "$BUILD_DIR"

echo "tarball: ${ROOT}/dist/xehbrowse-linux-${TARGET}.tar.gz" >&2
ls -lh "${ROOT}/dist/xehbrowse-linux-${TARGET}.tar.gz"
