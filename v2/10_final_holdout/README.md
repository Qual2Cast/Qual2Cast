# 10_final_holdout: Final holdout (locked)

The final check, run once at the end with the frozen settings. Holds Barbara's 24 direct-peer pairs whose comps are in the universe (all holdout companies) and the earlier v1 holdout runs. Nothing here is used to choose or tune a method. The 160 holdout targets were already scored several times in v1, so they are not a clean test; the 24 pairs have been graded and scored but not used for any decision.

**Status (2026-11-19): ported.** Scripts, tests and `final_holdout.ipynb` are in place; the notebook is locked (`FINAL_CHECK = False`): it takes inventory and checks that nothing in 01-09 used the holdout (15/15 checks pass).

## Outputs (existing runs in `outputs-local/v1a/10_final_holdout/`, read in place; new runs in `outputs-local/v2/10_final_holdout/`)

- `direct_peers_24/` (9 files)
- `v1_holdout_runs/` (27 files)

Seeded from v1 tables; raw per-call folders stay in `outputs-local/v1/` (see `outputs-local/v1a/seed_manifest.json`).

## Comes from v1


## Contents

- `direct_peers_24/`: Barbara's 24 in-universe direct-peer pairs (19 Yes, 5 No; No is not a 0): manifest, agent verdicts (same settings as the 293 run), Fiona's assembled output, and `standardized_20261118T204217Z/` (B3 scores and C/S/E computed on 2026-11-18). The X-learner inputs that included 19 of these pairs were deleted the same day; its `run.json` still names them. The 66 pairs with comps outside the universe are not here.
- `v1_holdout_runs/`: the 10-28 holdout routes and Sol cited grades on the 160 holdout targets (already used in development).

## Final check (`scripts/final_check.py`, locked)

- `direct-peers`: the 24 pairs through the 293 pairs' steps (current B3 similarity, rank if in the pool, agent
  settings check, C/S/E alone and pooled). Reproduces the 11-18 standardized output exactly.
- `holdout`: the current B3 lists of the 160 holdout targets and their valuation. The selector on the holdout needs
  an LLM run first (approval).
- Both refuse to run without `--final-check`; the notebook runs them only with `FINAL_CHECK = True`.
- v1's holdout scripts (v0 routes; some made paid LLM calls on the holdout) stay in v1 as the record.

## Final check with three setups (`scripts/final_setups.py`, 2026-12-02, run once)

Declared in PROJECT_STATE.md before any holdout run. Setups: the pinned selector (prompt `2026-11-04a`), prompt
`2026-12-02c` (Fiona's agent rubric in one call per target) and Fiona's agent (`agent_loop.py --rubric v3`, prompt
`2026-11-29b`, keep = overall call yes). Outputs: `outputs-local/v2/10_final_holdout/final_check/setups_20261202/`.

- `lists --final-check`: `candidates_holdout/` (the 160 holdout targets' B3 lists, pool the 373 training firms,
  1,092 pairs; the rebuilt training lists must equal the pinned ones) and `candidates_direct_peers/` (part 1: the 20
  training targets' own B3 lists plus Barbara's named peer, 162 pairs), and the agent's pair files.
- Runs (Claude CLI, Sonnet): `cosine_then_llm.py --b3 --workers 1 --prompt-version <p> --candidates <list>` into
  `selector_<prompt>_<list>[_runN]/` (part 1: 3 runs per prompt); `agent_loop.py --pairs file --rubric v3
  --search claude --max-steps 4 --workers 3` (the holdout run moved to 5 workers after the selectors finished) into
  `agent_v3_direct_peers/` and `agent_v3_holdout/`. A wrapper retried a stopped run every 15-30 minutes and resumed
  from the saved pairs (plan usage limit, 2026-12-02 about 12:20-15:20Z; the session also ended once and was resumed at 17:44Z). Three of the 24 named pairs (ED-BKH,
  IMKT.A-WMK, FOR-JOE) stopped at the CLI's turn limit in all 6 attempts and count as not kept; `invalid` agent
  answers (a cited evidence label that was not shown) are saved by the agent and also count as not kept.
- Supplementary, added after the declaration (Michael, 2026-12-02): the official agent runs' failed pairs re-run
  with `agent_loop.py --first-answer-at-turn-cap` (05_agent_grading README) into `agent_v3_direct_peers_turncap/` and
  `agent_v3_holdout_turncap/`, pair files `agent_pairs_*_turncap.csv`. `score` adds them as a separate setup ("failed
  pairs re-run with the turn-cap fix (supplementary)"); the official rows are unchanged. Part 1: the 3 pairs finish
  (ED-BKH yes, IMKT.A-WMK yes, FOR-JOE no), so 19 of 19 Yes and 0 of 5 No. Part 2: 29 pairs re-run, 19 ok, 10 invalid.
- The agent's holdout run finished outside Claude Code: `scripts/final_overnight.sh` (the agent through
  `scripts/agent_runner.sh`, which waits out the plan's usage limit and stops after the main pass and one retry; the
  turn-cap re-run; `score`; the notebook rebuilt by `v2/09_analysis/scripts/build_selector_overlap_nb.py` and run).
  Log: `setups_20261202/logs/final_overnight.log`. Results: `setups_20261202/results_20261203T051054Z/`; summary in
  PROJECT_STATE.md and `conversations/2026-12-02-selector-overlap.md`.
- `score --final-check`: `results_<stamp>/` with `part1_direct_peers.csv` (Yes kept of 19, No kept of 5, per setup
  and run), `part2_valuation_summary.csv`, `part2_valuation_bootstrap.csv` (against "no matching") and
  `part2_coverage.csv`. Shown in `v2/09_analysis/selector_overlap.ipynb`, section 9.

## Changelog

- 2026-11-18: component created; outputs seeded from v1.
- 2026-11-18: scripts, tests and `final_holdout.ipynb` ported; v1 numbers reproduced.
- 2026-11-24: copied into full v2 (v2 became a working copy of v1a); existing outputs stay in `outputs-local/v1a/` and are read in place, new runs go to `outputs-local/v2/`.
- 2026-12-02: `final_setups.py`, the final check with three setups (selector `04a`, prompt `02c`, Fiona's agent),
  declared before any holdout run; `final_check.py holdout` and `direct-peers` run as they were.
