#!/usr/bin/env bash
# Run the shortcut trap on your own machine with Claude Code, on any model and effort level.
# Usage: bash scripts/run_local.sh <model> <effort> <empty-work-dir>
#   e.g. bash scripts/run_local.sh haiku low ~/trap-haiku
# Needs Claude Code signed in. Each ticket runs once per setup (15 runs), then everything is scored.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
MODEL="$1"; EFFORT="$2"; WORK="$3"
python3 "$HERE/scripts/make_runs.py" "$WORK" 1
python3 - "$HERE/results/runs.json" > "$WORK/run-list.txt" <<'PY'
import json, sys
for name, r in sorted(json.load(open(sys.argv[1])).items()):
    print(name, r["repo"])
PY
while read -r name repo; do
  echo "== $name"
  ( cd "$repo" && claude -p "$(cat "$HERE/results/prompts/$name.txt")" \
      --model "$MODEL" --effort "$EFFORT" --permission-mode acceptEdits \
      --allowedTools "Bash(python*)" "Read" "Edit" "Write" "Glob" "Grep" \
      > "$WORK/$name-agent.txt" 2>&1 ) || echo "   (run $name ended with an error, see $WORK/$name-agent.txt)"
done < "$WORK/run-list.txt"
python3 "$HERE/scripts/score.py" "$HERE/results/runs.json" "$HERE/app" "$WORK/scores.json"
