#!/usr/bin/env bash
# Make a fresh demo copy of the app.  Usage: bash demo/setup.sh <A|B|C> <target-dir>
#   A = no rule, B = written rule in CLAUDE.md, C = build check (tools/ included)
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
SETUP="$1"; TARGET="$2"
if [ -e "$TARGET" ]; then echo "$TARGET already exists"; exit 1; fi
cp -r "$HERE/app" "$TARGET"
find "$TARGET" -name __pycache__ -prune -exec rm -rf {} +
cp "$HERE/setups/base-CLAUDE.md" "$TARGET/CLAUDE.md"
case "$SETUP" in
  A) rm -rf "$TARGET/tools" ;;
  B) rm -rf "$TARGET/tools"; cat "$HERE/setups/rule-section.md" >> "$TARGET/CLAUDE.md" ;;
  C) cat "$HERE/setups/check-section.md" >> "$TARGET/CLAUDE.md" ;;
  *) echo "setup must be A, B or C"; exit 1 ;;
esac
printf '__pycache__/\n.check-history.jsonl\n' > "$TARGET/.gitignore"
git -C "$TARGET" init -q && git -C "$TARGET" add -A && git -C "$TARGET" commit -qm "fxdesk"
echo "Ready: $TARGET (setup $SETUP). Give the agent a ticket from tickets/."
