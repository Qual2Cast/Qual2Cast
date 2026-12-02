#!/usr/bin/env bash
# The rest of the final check in one go, run outside a Claude Code session (Michael, 2026-12-02):
#   1. Fiona's agent on the holdout list pairs (official settings; resumes from the saved pairs)
#   2. its cli_error/timeout pairs re-run with --first-answer-at-turn-cap (supplementary, separate folder)
#   3. final_setups.py score --final-check (results_<stamp>/)
#   4. v2/09_analysis/selector_overlap.ipynb rebuilt and run (section 9 reads the newest results)
# Log: outputs-local/v2/10_final_holdout/final_check/setups_20261202/logs/final_overnight.log
set -u
cd "$(dirname "$0")/../../.."
S=v2/10_final_holdout/scripts
O=outputs-local/v2/10_final_holdout/final_check/setups_20261202
echo "=== start $(date -u +%FT%TZ)"
bash $S/agent_runner.sh agent_pairs_holdout.csv agent_v3_holdout 5
uv run python -c "
import pandas as pd
v = pd.read_csv('$O/agent_v3_holdout/verdicts.csv', dtype={'target': str, 'comp': str})
f = v.loc[v['status'].isin(['cli_error', 'timeout']), ['target', 'comp']]
f.to_csv('$O/agent_pairs_holdout_turncap.csv', index=False)
print(len(f), 'failed pairs to re-run with the turn-cap fix')"
if [ "$(wc -l < $O/agent_pairs_holdout_turncap.csv)" -gt 1 ]; then
  bash $S/agent_runner.sh agent_pairs_holdout_turncap.csv agent_v3_holdout_turncap 5 --first-answer-at-turn-cap
fi
echo "=== score $(date -u +%FT%TZ)"
uv run python $S/final_setups.py score --final-check
echo "=== notebook $(date -u +%FT%TZ)"
uv run python v2/09_analysis/scripts/build_selector_overlap_nb.py .
uv run python -c "
import nbclient, nbformat
p = 'v2/09_analysis/selector_overlap.ipynb'
nb = nbformat.read(p, as_version=4)
nbclient.NotebookClient(nb, timeout=1800, kernel_name='python3', resources={'metadata': {'path': 'v2/09_analysis'}}).execute()
nbformat.write(nb, p)
print('notebook ran')"
echo "=== finished $(date -u +%FT%TZ)"
