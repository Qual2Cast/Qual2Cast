#!/usr/bin/env bash
# Final-check agent runner (Michael, 2026-12-02). Usage, from anywhere:
#   bash v2/10_final_holdout/scripts/agent_runner.sh <pair file> <out folder> <workers> [extra agent_loop.py flags]
# The pair file and out folder are inside outputs-local/v2/10_final_holdout/final_check/setups_20261202/.
# Waits out the Claude plan's usage limit (retries every 15 minutes, no cap on those) and stops after two full passes:
# the main pass and one retry of the failed pairs. agent_loop.py resumes from the saved pairs.
set -u
cd "$(dirname "$0")/../../.."
O=outputs-local/v2/10_final_holdout/final_check/setups_20261202
pairs=$1; out=$O/$2; workers=$3; shift 3
passes=0; attempt=0; left=-1
while [ "$passes" -lt 2 ] && [ "$attempt" -lt 300 ]; do
  attempt=$((attempt + 1))
  echo "=== attempt $attempt (full passes so far: $passes) $(date -u +%FT%TZ) $pairs -> $out workers=$workers $*"
  log=$(uv run python v2/05_agent_grading/scripts/agent_loop.py --pairs file --pair-file "$O/$pairs" --rubric v3 \
    --backend claude-cli --model sonnet --search claude --search-model sonnet --max-steps 4 --workers "$workers" \
    --candidates "$O/candidates_holdout" --out "$out" "$@" 2>&1 | grep -vE ": ok" | tail -8)
  echo "$log"
  left=$(uv run python -c "
import os
import pandas as pd
f = '$out/verdicts.csv'
n = len(pd.read_csv('$O/$pairs'))
print(n - int((pd.read_csv(f).status == 'ok').sum()) if os.path.exists(f) else n)")
  echo "pairs not ok: $left"
  [ "$left" -eq 0 ] && { echo "DONE (all ok)"; exit 0; }
  if echo "$log" | grep -q "reported a limit or login"; then
    echo "usage limit: waiting 15 min"; sleep 900; continue
  fi
  passes=$((passes + 1))
done
echo "DONE after $passes full passes; pairs not ok: $left"
