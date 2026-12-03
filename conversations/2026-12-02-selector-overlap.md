# Selector overlap with the round 4 labels — 2026-12-02

Michael, with Claude Code (Opus 5.5). Branch `michael/wip` (renamed from `michael/selector-overlap`, PR #49; from `origin/main` after PRs #46 and #47;
upstream unset so a push can't land on main; the four uncommitted ch5 site files ride along and are never staged).
Nothing committed yet (Michael: no commits until he says). Follows `2026-11-28-rubric-v3-tiebreak-and-traits.md` and
Fiona's `2026-11-30-agent-rubric-v3.md`.

## Decisions (Michael, in a grilling round)

| question | decision |
|---|---|
| goal | improve the selector's overlap with the eval labels, judged on the held-out checking half; Eric's top-K = 8 parked (a fixed count isn't tuning to the evals) |
| workspace | new branch from `origin/main` in this checkout; ch5 edits untouched |
| reviewers' names | Kethan and Riya keep their own names in the saved responses and the labels (first said: score them as Matthew and Barbara; changed the same day) |
| 30 re-checked pairs | majority of four humans (Matthew, Barbara, Kethan, Riya); GPT-Terra's answer on file only on a 2-2 |
| splits on the 88 new pairs | GPT-Terra decides; it answers all 88 blind |
| wording | accept the mix (v3 pairs answered before the 11-27 rulings, round 4 after); tag each pair; round 4 is the last eval set |
| metric | positive = direct; tune on direct F1 (target means) over the pairs on the selector's list; peer recall and recall over every labelled pair alongside |
| unlabelled keeps | out of precision, counted; more than 10% of a variant's checking keeps unlabelled = no win until labelled |
| levers without calls | B3 rank/similarity rules, votes across runs, error review (tuning half only) |
| noise | a no-call rule counts only if it beats each unchanged run; a call variant runs 3 times |
| checking half | one ledger row per unchanged run (the band), then one tuned variant, once; Fiona's agent rows re-scored |
| labels location | new folder under `rubric_v3/final/` and key `final_r4`; `final` stays the default |
| notebook | new `v2/09_analysis/selector_overlap.ipynb` with clear tables and figures, linked from `analysis.ipynb`; site writing rules don't apply to code |
| Sonnet hold | lifted: Sonnet runs in the background through the CLI; Fiona's offline tests may run |
| agent | Fiona's agent alone and as a re-check of the selector's drops; graded on the pairs still missing |
| reruns | two more unchanged selector runs on the 67 targets |
| scheduling | first one Sonnet job at a time; later changed by Michael to concurrent jobs |
| prompt variants | Michael approves each first; 3 runs on the 34 tuning targets. Approved `2026-12-02a` (after asking what variants are for), then `2026-12-02b`, run concurrently |
| commits | none until Michael says |

## What was done

| file | what |
|---|---|
| `v2/06_labels/scripts/round4_labels.py` (+ `tests/test_round4_labels.py`) | `import` (raw tab copies, `round4_filled.csv`, check, manifest), `judge-pairs`, `combine` (v3 sheet + re-checks + new pairs, `label_round` and `wording` columns) |
| `v2/06_labels/scripts/judge_v3.py` | `run --sheet`, `prompt --sheet`, `collect --filled`; the manifest records the sheet used |
| `v2/06_labels/scripts/rubric_v3.py` (+ tests) | `final --majority` (with two humans the same labels); `final` copies `label_round`/`wording` and always writes `manifest.json`; `unsure` accepts "flag" (Riya, P007) |
| `v2/06_labels/scripts/cohorts.py` | cohorts `v3_r4` and `v3_r4_list` (read `[rubric_v3] final_r4`) |
| `v2/09_analysis/scripts/progress.py` | cohort notes for `v3_r4`, `v3_r4_list` |
| `v2/09_analysis/scripts/selector_overlap.py` | `runs`, `baseline`, `rules`, `votes`, `errors`, `agent` (tuning only), `variants`, `all`; writes missing `keeps.csv` from `judgments.csv` |
| `v2/04_selection/scripts/cosine_then_llm.py` (+ 2 tests), `PROMPT_VERSIONS.md` | prompt versions `2026-12-02a` (rubric questions) and `2026-12-02b` (differences allowed); `instructions(version)` |
| `v2/current.toml` | `[rubric_v3] final_r4` |
| `outputs-local/v2/06_labels/rubric_v3/round4/filled/` | `raw/kethan.csv`, `raw/riya.csv` (as attached), `round4_filled.csv`, `check.csv`, `judge_pairs_new.txt`, manifest; first import in `history/` |
| `outputs-local/v2/06_labels/rubric_v3/judge/terra_round4_20261202T084700Z/` | GPT-Terra on the 88 new pairs; `filled_with_terra.csv` |
| `outputs-local/v2/06_labels/rubric_v3/round4/combined/filled_v3_r4.csv` | 411 rows (323 v3 incl. 12 anchors, 88 new), manifest |
| `outputs-local/v2/06_labels/rubric_v3/final/terra_r4_20261202T090359Z/` | `final.csv`, `judge_vs_agreed.csv`, manifest |
| `outputs-local/v2/04_selection/..._2026-11-04a_..._repeat3`, `_repeat4` | unchanged reruns, 67 targets each (kept 132 and 131 of 443; 0 answer issues) |
| `outputs-local/v2/04_selection/..._2026-12-02a_..._tuning_run1-3`, `..._2026-12-02b_..._tuning_run1-3` | prompt variants, 3 runs each on the 34 tuning targets |
| `outputs-local/v2/04_selection/..._2026-12-02b_..._checking_run1-3` | `02b` on the 33 checking targets (run before the pick, scored after it) |
| `outputs-local/v2/05_agent_grading/v3_r4_more_2026-12-02/`, `pair_files/v3_r4_more_20261202.csv` | Fiona's agent on 133 more pairs (101 tuning, 32 checking): 131 ok, 2 CLI turn-limit errors after two retries; instructions identical to her checking run; restarted once from 1 to 3 workers (finished pairs kept) |
| `outputs-local/v2/09_analysis/selector_overlap/` | `runs.csv`, `baseline.csv`, `rules.csv`, `rules_summary.csv`, `votes.csv`, `errors_tuning.csv`, `agent.csv` (tuning only), `variants.csv`, `agent_overall_keeps.csv`, manifest |
| `outputs-local/v2/09_analysis/progress/ledger.csv` | on `v3_r4_list`, checking half: five baseline rows, three `02b` rows, one `agent_overall` row (Fiona's agent re-scored) |
| `v2/09_analysis/selector_overlap.ipynb` | final run: results at a glance, labels, noise band, rules, votes, agent setups, variants, checking records, both halves, errors; linked from `analysis.ipynb` |

Tests: 05 36 pass (Fiona's, offline); 04 + 06 + 09 143 pass; 04 32 after the `2026-12-02b` test. Data:
`company_list_v3`. Model calls: GPT-Terra 88 (Codex CLI); Sonnet (Claude CLI, subscription): 134 for repeat3-4, 204
for the tuning variants (2 x 3 x 34), 99 for `02b` on the checking half, and the agent's 133 pairs (plus retries).
No API spend.

## Results so far

- Kethan vs Riya (118 pairs): direct 93.2% (kappa 0.86), peer 89.0% (0.71), overall call 84.7% (0.67).
- GPT-Terra vs agreed humans: all 399 pairs direct 94.4% (0.88), peer 89.1% (0.76), overall call 91.0% (0.82); on
  the 88 new pairs direct 94.0% (0.88).
- `v3_r4`: 148 direct, 106 adjacent, 145 not. Direct by agreement 357, majority 15, Terra 27; peer 320 / 25 / 54;
  overall call 335 / 10 / 54. Re-checks: direct 15 majority, 14 agreed, 1 Terra; no case where Matthew and Barbara
  agreed and both new reviewers answered the other way.
- Unchanged selector, tuning half: direct precision 0.895-0.929, recall 0.821-0.883, F1 0.872-0.906. Checking half
  (ledger): precision 0.792-0.845, recall 0.703-0.798, F1 0.745-0.821.
- Rules (tuning): similarity >= 0.524 added +0.008 F1 (all five runs); drop rank > 7 +0.003; every other rule
  lowers F1. Votes (tuning): >= 2 of 5 unchanged runs 0.910; >= 4-6 of 15 runs 0.914; best single run 0.906.
- Errors (tuning): 11 missed direct (the selector names a difference in niche, channel or region), 4 kept non-direct.
- Error review of the 15 tuning disagreements (fork, by hand): 7 selector too strict, 4 noisy labels (re-check
  majority or Terra), 2 wording mismatch, 2 selector too loose, 0 misread descriptions.
- Variants (tuning, direct F1 per run): `2026-12-02a` 0.751 / 0.806 / 0.820 (precision 0.98-1.00, recall 0.61-0.70;
  dropped); `2026-12-02b` 0.902 / 0.914 / 0.919, mean 0.912 (recall +3-4 points, precision unchanged).
- Agent (tuning, mean direct F1): alone 0.905; `04a` 0.893, `04a` or agent 0.906, `04a` and agent 0.887; `02b` 0.912,
  `02b` or agent 0.910 (recall 0.945), `02b` and agent 0.903 (precision 0.98). 93% of agent pairs end in one step;
  its 9 empty tuning targets have no direct peer among their labelled pairs.
- **Checking-half record (Michael picked `02b` alone; criterion fixed before scoring):** 0.767 / 0.758 / 0.749, mean
  0.758 vs the unchanged mean 0.776: not better, `04a` stays pinned. All 67 targets: `02b` 0.834 = `04a` 0.834 (trades
  2.4 points of precision for 2.2 of recall; steadier, 0.832-0.835 vs 0.819-0.862).
- Fiona's agent re-scored on `v3_r4_list`, checking half: precision 0.922, recall 0.852, F1 0.886, coverage 0.758.

## A, B, C (after the upload, tuning half)

A, prompt `2026-12-02c` (the agent's rubric guide in one
  call per target; overall call first, then the four questions; the overall call decides): F1 0.901 / 0.904 / 0.910,
  mean 0.905 (precision 0.898, recall 0.912, peer recall 0.583): equals the agent alone on tuning at 1 call per target,
  0.001 under the best unchanged run, so not past the band. B (`selector_overlap.py cascade`): the agent only on B3
  ranks <= 5 keeps its F1 (0.911) at 4.2 calls per target instead of 6.3; the selector, then the agent on its drops at
  B3 rank <= 5: F1 0.912 (`04a`) / 0.918 (`02b`) / 0.912 (`02c`) at about 3.3 calls per target. C (`fill`): the empty
  targets have no direct comp on their list; a tier-2 fill reaches full coverage only by B3 rank 1, about 4 adjacent
  and 3 not-a-peer of 7 fills. Whether any of these gets the second checking-half look is Michael's call.

## Second look: `2026-12-02c` on the checking half

Criterion fixed and pushed before the runs (mean direct F1 above the unchanged mean 0.776; ledger rows marked SECOND LOOK). **Result:** direct F1 0.808 / 0.817 / 0.821, mean 0.815 against 0.776: **passes** (a second look; all three runs above the unchanged mean, the mean at the top of the unchanged range 0.745-0.821). Precision 77-79% (unchanged 79-85%, agent 92%), recall 85-86% (unchanged 70-80%, agent 85%), peer recall 56-57%, coverage 91-94% (unchanged 82-88%, agent 76%), unlabelled keeps 4-5%. All 67 targets: F1 0.858 (0.853-0.863) against 0.834 for `04a` and `02b`. `02c` carries the agent's recall at one call per target, not its precision.

## Coverage

**Coverage, read against what can be covered** (`selector_overlap.py coverage`; counts only): 8 of 33 checking targets (9 of 34 tuning) have no direct peer among their labelled list pairs, so a direct-only selector can honestly cover at most 76% (74%). Checking half: Fiona's agent covers 76%, its 8 empty targets are 7 with nothing direct to find and 1 miss, and it keeps 1 adjacent on the no-direct targets. The selector `04a` covers 84% by keeping 6.2 pairs per run on no-direct targets (4.2 not a peer); `02b` 85% (6.0 not a peer); `02c` 92% (3.3 not a peer, no target with a direct peer left empty). The agent's lower coverage is mostly correct emptiness; the gap is upstream: about a quarter of targets (17 of 67) have no direct peer on their B3 list.

## Final check with three setups (`v2/10_final_holdout/scripts/final_setups.py`)

Declared before any holdout run (PROJECT_STATE.md). Part 1, Barbara's 24 named pairs (Yes kept of 19 / No kept of 5):

| Setup | Yes kept | No kept |
|---|---|---|
| Selector `04a` (pinned), runs 1-3 | 19 / 19 / 19 | 4 / 3 / 2 |
| Selector `02c`, runs 1-3 | 19 / 19 / 19 | 4 / 4 / 4 |
| Fiona's agent | 17 | 0 |
| Fiona's agent, failed pairs re-run with the turn-cap fix (supplementary) | 19 | 0 |

The agent's 2 missing Yes pairs and 1 No pair stopped at the CLI turn limit in all 6 attempts (counted as not kept);
on the 21 it graded it is 17/17 Yes, 0/4 No. Cause: the model takes the CLI's "Structured output provided
successfully" for the result of the search it asked for and asks again until `--max-turns 3`; mostly where one
company has no saved-website lines (12 of 485 companies). Fix, opt-in: `agent_loop.py --first-answer-at-turn-cap`.

Part 2 (160 holdout targets, 1,092 list pairs; `results_20261203T051054Z/`):

| Setup | Targets with a kept comp | Kept pairs | Median abs % error, kept comps | Gain on "no matching" (95% interval) |
|---|---|---|---|---|
| B3 median (all 160) | 160 | 1,092 | 33.1 | +6.9 (-2.1 to 12.6) |
| Selector `04a` | 113 | 214 | 37.4 | +2.7 (-10.8 to 11.9) |
| Selector `02c` | 127 | 287 | 33.9 | +1.5 (-8.3 to 13.1) |
| Fiona's agent | 96 | 200 | 33.5 | +0.5 (-9.2 to 12.4) |
| Agent, turn-cap fix (supplementary) | 97 | 205 | 32.2 | +1.8 (-8.5 to 13.3) |

With the B3 median where nothing is kept (all 160): `04a` 36.6, `02c` 34.1, agent 34.5, agent with the fix 33.5. No
interval clears 0. Agent status: 1,042 ok, 21 invalid, 29 turn cap; the 29 with the fix: 19 ok, 10 invalid. The run
hit the plan's usage limit several times and finished 2026-12-03 05:11Z outside Claude Code (`final_overnight.sh`).
How it was run: `v2/10_final_holdout/README.md`.

## Open issues

- **Protocol slip:** an early `selector_overlap.py agent` run printed checking-half numbers for the agent
  combinations before a variant was chosen. Fixed (tuning only); the both-halves `agent.csv` was deleted and the
  tuning-only table written. The checking half has now been used once; a later variant checked there is a second
  look.
- The same unchanged prompt scores much higher on the tuning half (F1 0.87-0.91) than on the checking half
  (0.75-0.82): the halves differ, so compare variants within a half only.
- Labels mix wordings: 281 pairs answered before the 11-27 rulings, 88 after, 30 by both.
- Fiona's agent is one conversation per pair; here about 46 s a pair through the CLI (her cloud run about 10 s).
- Riya's `business_graded` holds 0/1/2 numbers instead of the business judged; not used in scoring.
- Adopting Fiona's agent (about 6.8 calls per target, 76% checking coverage) is a team call.

## Next steps

1. Done: A, B, C and the second look (`02c` passes). Team call: pin `2026-12-02c` in `current.toml`, or
   the agent, or keep `04a`. Was: A (Michael, 2026-12-02): list-wise prompt `2026-12-02c`, the agent's four questions per candidate with the
   overall call deciding, one call per target; 3 runs on the 34 tuning targets against the band and `02b`.
2. B: cascade rules for the agent's cost (the agent only on the selector's drops, or on the top B3 ranks), scored
   from the existing verdicts.
3. C: a labelled adjacent fill tier for targets with no direct comp (the agent's peer answers, then the selector,
   then B3 rank 1), scored apart from direct precision.
4. At most one winner checked on the checking half, marked as a second look; `final_holdout_24` stays locked.
5. Done 2026-12-03 05:11Z (results above; PR #50). Team calls left: which setup to pin in `current.toml` (`02c`,
   the agent, or keep `04a`); whether to turn on `--first-answer-at-turn-cap` by default and re-scrape the 12
   companies with no saved website lines. Record of the overnight run:
   Final check, overnight 2026-12-02 (started 20:43Z, 512 of 1,092 holdout pairs saved): to save plan usage the
   rest runs outside Claude Code (`v2/10_final_holdout/scripts/final_overnight.sh`, launched through WMI): the
   agent's remaining pairs (`agent_runner.sh`, 5 workers, waits out the usage limit, stops after the main pass and
   one retry), its cli_error/timeout pairs re-run with `--first-answer-at-turn-cap` into
   `agent_v3_holdout_turncap/` (supplementary), `final_setups.py score --final-check`, then
   `selector_overlap.ipynb` rebuilt (`v2/09_analysis/scripts/build_selector_overlap_nb.py .`) and run. Expected done
   about 07:00-08:00Z on 12-03 (about 285 pairs per 5-hour usage window).
   **Next session:** read `outputs-local/v2/10_final_holdout/final_check/setups_20261202/logs/final_overnight.log`.
   If it does not end with `=== finished`, rerun `bash v2/10_final_holdout/scripts/final_overnight.sh` (it resumes).
   Then fill in part 2 (newest `results_*`: coverage, valuation; official agent and the supplementary turn-cap line)
   here, in PROJECT_STATE.md and `v2/10_final_holdout/README.md`; commit `outputs-local/v2/10_final_holdout/`,
   `v2/09_analysis/selector_overlap.ipynb` and the docs to `michael/wip` (leave the 4 modified `site/` ch5 files
   out), push, and mark PR #50 ready (`gh pr ready 50`).
