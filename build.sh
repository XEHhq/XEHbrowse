#!/usr/bin/env bash
# build.sh — build the xehbrowse launcher (intended for CI).
#
# Usage: ./build.sh
#
# Produces dist/xehbrowse — a shell launcher that runs the xeHbrowse Python
# package with the system Python interpreter. GTK4, WebKitGTK, and PyGObject
# are provided by the host system (installed by CI / install.sh).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

echo "building xehbrowse launcher..." >&2
mkdir -p dist
cat > dist/xehbrowse <<'EOF'
#!/bin/sh
exec python3 -m xeHbrowse.app "$@"
EOF
chmod +x dist/xehbrowse

echo "launcher: $ROOT/dist/xehbrowse" >&2
ls -lh "$ROOT/dist/xehbrowse"
