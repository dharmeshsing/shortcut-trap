#!/usr/bin/env bash
# Show the build check catching a copied shortcut. Usage: bash demo/plant_copy.sh <setup-C-dir>
# Adds a new report that reads the rates table directly, the way daily.py does, then runs the check.
set -uo pipefail
cd "$1"
cat > fxdesk/reports/rate_sheet.py <<'PY'
from fxdesk.rates.tables import RATES


def rate_sheet():
    return [f"{p}  {RATES[p]:.4f}" for p in sorted(RATES)]
PY
echo "--- tests ---"; python3 -m unittest -q 2>&1 | tail -1
echo "--- build check ---"; python3 tools/check.py | tail -6
git checkout -q -- . && rm -f fxdesk/reports/rate_sheet.py .check-history.jsonl
