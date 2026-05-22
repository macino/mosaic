#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
IMGS_DIR="$SCRIPT_DIR/docs"
mkdir -p "$IMGS_DIR"

SESSION="mosaic-shots"
FONT="Monospace"
FONTSIZE=13
GEOMETRY="102x34"

# Kill any leftover session
tmux kill-session -t "$SESSION" 2>/dev/null || true

take_shot() {
  local name="$1"
  sleep 1.2
  WIN_ID=$(xwininfo -root -tree 2>&1 | grep "mosaic-capture" | grep -oP '0x[0-9a-f]+' | head -1)
  if [[ -z "$WIN_ID" ]]; then
    echo "ERROR: could not find xterm window for $name" >&2
    return 1
  fi
  import -window "$WIN_ID" "$IMGS_DIR/${name}.png"
  echo "Saved $IMGS_DIR/${name}.png"
}

send() {
  tmux send-keys -t "$SESSION" "$1" ""
}

# Create tmux session (hidden, 100x32)
tmux new-session -d -s "$SESSION" -x 100 -y 32

# Start mosaic in it
tmux send-keys -t "$SESSION" "cd '$SCRIPT_DIR' && python3 mosaic.py content" Enter

# Launch xterm attached to the session (visible, for screenshotting)
xterm -T "mosaic-capture" -fa "$FONT" -fs "$FONTSIZE" -geometry "${GEOMETRY}+100+100" \
  -bg "#0d0d0d" -fg "#e0e0e0" \
  -e "tmux attach-session -t '$SESSION'" &
XTERM_PID=$!
trap "kill $XTERM_PID 2>/dev/null; tmux kill-session -t '$SESSION' 2>/dev/null || true" EXIT

sleep 2.0
take_shot "01-main"

# Open first section (Getting Started)
send "Enter"
sleep 1.0
take_shot "02-section"

# Open first tile (What)
send "Enter"
sleep 1.0
take_shot "03-detail"

echo "Done. Screenshots in $IMGS_DIR/"
