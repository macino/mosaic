#!/bin/bash
set -e

REPO="https://raw.githubusercontent.com/macino/mosaic/main"
BIN="$HOME/.local/bin"
TARGET="$BIN/mosaic"

# check python
if ! command -v python3 &>/dev/null; then
    echo "error: python3 not found" >&2
    exit 1
fi

PY_VER=$(python3 -c 'import sys; print(sys.version_info >= (3,6))')
if [ "$PY_VER" != "True" ]; then
    echo "error: python3.6+ required" >&2
    exit 1
fi

# install / update
mkdir -p "$BIN"
if [ -f "$TARGET" ]; then
    echo "→ updating mosaic"
else
    echo "→ installing mosaic"
fi
curl -fsSL "$REPO/mosaic.py" -o "$TARGET"
chmod +x "$TARGET"

echo "✓ done: $TARGET"

# PATH hint
if ! echo "$PATH" | grep -q "$BIN"; then
    echo ""
    echo "  add to your shell profile:"
    echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
fi
