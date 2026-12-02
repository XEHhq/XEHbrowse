#!/usr/bin/env bash
# build.sh — build a standalone XEHbrowse Linux binary (intended for CI).
#
# Usage: ./build.sh
#
# Produces dist/xeHbrowse — a single executable that still requires the host
# system to provide GTK4 and WebKitGTK (installed by install.sh / CI).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if ! command -v pyinstaller >/dev/null 2>&1; then
    echo "installing pyinstaller..." >&2
    pip install --quiet pyinstaller
fi

echo "building xeHbrowse binary..." >&2
pyinstaller --clean xeHbrowse/xeHbrowse.spec

echo "binary: $ROOT/dist/xeHbrowse" >&2
ls -lh "$ROOT/dist/xeHbrowse"
