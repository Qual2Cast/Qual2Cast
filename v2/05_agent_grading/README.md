# 05_agent_grading: Agent grading

The agent loop grades each target-comp pair 0/1/2 with citations from both companies, in up to four steps (search either saved website, search the web, or answer). With facet scores it also rates 11 facets 0-100; `agent_ranking.py` turns those into coverage C, observed similarity S and evidence points E (Barbara's scoring standard) and the final order.

**Status (2026-11-19): ported.** Scripts, tests and `agent_grading.ipynb` are in place; the notebook reproduces the saved v1 numbers (5/5 checks pass).

## Current setting (`v2/current.toml`)

- `run` = `outputs-local/v1a/05_agent_grading/ranking_45targets_sonnet`
- `model` = `sonnet`
- `prompt_version` = `2026-11-05b`
- `facet_scores` = `True`

## Outputs (existing runs in `outputs-local/v1a/05_agent_grading/`, read in place; new runs in `outputs-local/v2/05_agent_grading/`)

- `ranking_45targets_sonnet/` (6 files)

Seeded from v1 tables; raw per-call folders stay in `outputs-local/v1/` (see `outputs-local/v1a/seed_manifest.json`).

## Comes from v1

- `v1/scripts/agent_loop.py` (script): Fiona/Riya agent loop
- `v1/scripts/agent_loop_eval.py` (script)
- `v1/scripts/agent_ranking.py` (script): Fiona/Barbara C/S/E ranking
- `v1/scripts/direct_peer_pairs.py` (script): prepare/assemble; standardize (11-18) -> 10_final_holdout/scripts/final_check.py direct-peers, without the X-learner inputs
- `v1/scripts/tests/test_agent_loop.py` (test)
- `v1/scripts/tests/test_agent_ranking.py` (test)
- `v1/scripts/tests/test_direct_peer_pairs.py` (test)
- `v1/scripts/policy/barbara_scoring_policy_v3.json` (policy)
- `v1/scripts/policy/README.md` (policy)
- `v1/AGENT_LOOP.md` (doc)

Commit authors of these files (git): Fiona Shao, Riya Mhatre, EFL-YL.

## Notes

- Current run `ranking_45targets_sonnet` (Sonnet agent, prompt `2026-11-05b`, facet scores): the 293 dev pairs.
  The saved ranking and its evaluation rebuild exactly.
- **Reviewed (Michael, 2026-11-19), see [GRADING_REVIEW.md](GRADING_REVIEW.md):** the 0/1/2 grade stays as
  the any-peer filter (grade ≥ 1: precision 91.8%, recall 83.2%, kappa 0.63 vs Barbara; the selector keeps
  32.7% of her peers and acts as a direct-peer filter). C/S/E and `final_rank` / `e_rank` are not used
  downstream until the ranking is reworked; no 0/25/50/75/100 facet scale in new work.
- `scripts/filter_comparison.py`: agent grade vs selector vs B3 against Barbara and Matthew (rubric v2), Cohen's
  kappa between raters, peer rate by B3 rank. Saved runs only, no model calls.
- Valuation of these lists moved to `08_valuation/scripts/agent_valuation.py` (this component never reads EV/EBITDA).
- `direct_peer_pairs.py` prepares and assembles Barbara's direct-peer pairs; its 11-18 `standardize` step is now
  `10_final_holdout/scripts/final_check.py direct-peers`.
- Default candidates are the current B3 list (v1 defaulted to the Haiku B3 run), so WEN has 7 comps, not 6.

## Rubric v3 agent (`--rubric v3`, prompt `2026-11-29b`; Fiona)

The agent answers the rubric v3 sheet instead of giving a 0/1/2 itself: the overall call, then the four
yes/no questions (same product, same customers, same revenue model, same chain step), each with at least one
cited label from each company, and the target business it graded. The score comes from the answers by the
rubric's rule (`rubric_v2.derive_score`): 2 = all four yes, 1 = product or customers yes, 0 = neither. The
guide text, the 2026-11-27 rulings and the twelve worked examples are read from the LLM judge's prompt
(`06_labels/scripts/judge_v3_prompt.py`), so the agent and the judge apply the same guide; unlike the judge,
the agent uses only the evidence lines it is shown (saved website, its own lookups). This is
`GRADING_REVIEW.md` next step 3 and `RUBRIC_V2.md` "The agent grader". `--rubric v2` (default) is unchanged
(prompt `2026-11-05b`, same fingerprints, saved runs still resume).

Tune on a tuning half, record once on the checking half (`09_analysis/PROGRESS.md`):

```bash
# pairs: the labelled v3_final pairs of one half
uv run python v2/05_agent_grading/scripts/agent_v3_eval.py pairs --targets tuning_half.txt --out tuning_pairs.csv
# free first: writes each pair's first prompt
uv run python v2/05_agent_grading/scripts/agent_loop.py --rubric v3 --pairs file --pair-file tuning_pairs.csv --dry-run
# run (Claude CLI on the subscription; resume by passing the same --out)
uv run python v2/05_agent_grading/scripts/agent_loop.py --rubric v3 --pairs file --pair-file tuning_pairs.csv \
    --model sonnet --workers 2 --out outputs-local/v2/05_agent_grading/v3_tuning_2026-11-29a
# keeps for the ledger + per-question agreement with Matthew, Barbara, the judge and their agreed answer
uv run python v2/05_agent_grading/scripts/agent_v3_eval.py score --run outputs-local/v2/05_agent_grading/v3_tuning_2026-11-29a \
    --targets tuning_half.txt
uv run python v2/09_analysis/scripts/progress.py score --cohort v3_final --targets tuning_half.txt \
    --keeps outputs-local/v2/05_agent_grading/v3_tuning_2026-11-29a/eval_v3/keeps_agent_2.csv \
    --profile agent_v3_2 --component "05 agent grading"
```

`--targets-file` on `agent_loop.py` also limits any `--pairs` source to the listed targets. Notes: the
anchor pairs are not in `v3_final`, but some anchor targets have other labelled pairs, which the guide's
worked examples describe (the judge saw the same text). Revenue model and chain step need a citation from
each company too, which can cost a retry when the lines only show the product.

## Changelog

- 2026-11-18: component created; outputs seeded from v1.
- 2026-11-18: scripts, tests and `agent_grading.ipynb` ported; v1 numbers reproduced.
- 2026-11-19: review of the grade and Barbara's C/S/E ranking (`GRADING_REVIEW.md`); new
  `filter_comparison.py` + test; run `filter_comparison/20261119T033731Z`.
- 2026-11-19: section 3.4 from `peer_evaluation.ipynb` 7.2 (outcome counts, fit dimensions) on the agent's verdicts,
  0-2 rubric, plus the dimensions by Barbara's grade.
- 2026-11-24: copied into full v2 (v2 became a working copy of v1a); existing outputs stay in `outputs-local/v1a/` and are read in place, new runs go to `outputs-local/v2/`.
- 2026-11-29: `agent_loop.py --rubric v3` (prompt `2026-11-29a`: rubric v3 questions, score derived), `--targets-file`;
  new `agent_v3_eval.py` (pairs of a half, ledger keeps, per-question agreement) + `tests/test_agent_loop_v3.py`.
- 2026-11-30: prompt `2026-11-29b`; keeps `agent_overall` (the agent's overall call); tuning runs on 12 targets and one
  checking-half run (`v3_checking_2026-11-29b`): overall call direct 88%/91% vs selector 80%/82%. Handoff
  `conversations/2026-11-30-agent-rubric-v3.md`.
- 2026-12-02 (Michael): `--first-answer-at-turn-cap` (off by default; `common/cli_models.py`). The model sometimes
  takes the Claude CLI's "Structured output provided successfully" for the result of the search it asked for and
  asks again, until the CLI stops at `--max-turns 3` and the pair fails (`cli_error`). Seen mostly where one company
  has no saved-website lines (12 of 485 companies: AVA, MSM, EMN, AIOT, BKH, FTNT, BBWI, DORM, WMK, SSD, IAC, CARS),
  so the only way to cite it is a web search. With the option, the call logs the CLI's stream and, at the turn cap
  only, uses the first answer the CLI accepted (`recovered.json` in the call folder). Tested on the final check's 3
  failed named pairs: all 3 finish, matching Barbara. Added to the pair fingerprint only when on.
