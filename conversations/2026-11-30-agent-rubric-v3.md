# Agent grader on rubric v3 — 2026-11-28 to 11-30

Fiona, with Claude Code. Branch `fiona/agent-rubric-v3` (from `main` at `dc20b0da`). Model-improvement group
(`v2/EVAL_METHOD.md` step 7, `v2/09_analysis/PROGRESS.md`); `GRADING_REVIEW.md` next step 3.

## What changed

| file | what |
|---|---|
| `v2/05_agent_grading/scripts/agent_loop.py` | `--rubric v3`: the agent answers the rubric v3 overall call and the four questions, each with citations from both companies, and names the target business graded; the 0/1/2 is derived (`rubric_v2.derive_score`). The guide (questions, 11-27 rulings, 12 anchors) is read from `06_labels/scripts/judge_v3_prompt.py`; unlike the judge, the agent uses only the evidence lines it is shown. `--targets-file`. `--rubric v2` (default) is unchanged. Prompt `2026-11-29a`, then `2026-11-29b` (one added paragraph on reading "the same kind" in question 1). |
| `v2/05_agent_grading/scripts/agent_v3_eval.py` | `pairs` (labelled pairs of a half), `score` (keeps for the ledger: `agent_2`, `agent_ge1`, `agent_overall`; per-question agreement with Matthew, Barbara, the judge and their agreed answer; grade confusion) |
| `v2/05_agent_grading/tests/test_agent_loop_v3.py` | offline tests (model mocked) |
| `outputs-local/v2/05_agent_grading/v3_*` | the five runs below, every prompt and answer kept |
| `outputs-local/v2/09_analysis/progress/ledger.csv` | three rows on the checking half |

Split: `outputs-local/v2/09_analysis/progress/splits/` (pushed to main 11-28, commit `0cb1c0ee`).

## Runs (Sonnet through the Claude CLI, web search on)

| run | targets | pairs | prompt |
|---|---|---|---|
| `v3_pilot6_2026-11-29a` / `_29b` | 6 tuning (CSL BDL THRY CRVL APG CURA) | 36 | 29a / 29b |
| `v3_batch2_2026-11-29a` / `_29b` | 6 other tuning (CR BUKS AFG SHEN GIII CDNL) | 46 | 29a / 29b |
| `v3_checking_2026-11-29b` | the 33 checking targets, run once | 155 (154 ok, 1 invalid) | 29b |

## Tuning (12 tuning targets, 34 direct pairs)

- Derived score 2: 29a 24/34 direct (24 of 25 kept), 29b 25/34 (25 of 25); old agent 13/34; selector 28/34 (28 of 30).
- Question 1 (same product) is the weak question: agent yes-rate ~20-25% vs Matthew ~36%, Barbara ~64%; most missed
  direct peers are a question-1 "no" (APG vs FIX/IESC/LGN/TIC). The reviewers answered under the earlier wording
  ("any material business"), the agent under the 11-27 ruling (main business). The 29b paragraph did not move APG
  (7/12 either way); 29a vs 29b is within rerun noise.
- The agent's own overall call kept 31/34 direct (35 kept, 34 at least adjacent). Decision (Fiona, 11-29): record
  the overall call as its own profile, `v3_agent_overall`. It was not tuned (prompt changes targeted question 1).

## Checking half, recorded once (33 targets, 155 pairs; target means, 95% target-bootstrap intervals)

| profile | kept | direct precision | direct recall | direct kappa | any-peer precision / recall |
|---|---:|---|---|---:|---|
| `v3_agent_overall` (overall call yes) | 55 | 88.2% (75.8-97.1) | 91.2% (81.0-99.4) | 0.86 | 100% / 66.4% |
| `v3_agent_2` (derived 2) | 37 | 100% | 73.7% (58.2-88.4) | 0.75 | 100% / 49.4% |
| `v3_agent_ge1` (derived >= 1) | 76 | 68.3% | 93.8% | 0.65 | 95.7% / 78.9% |
| selector (current, 2026-11-04a) | 47 | 80.2% | 81.8% | 0.71 | 92.6% / 62.1% |
| agent grade 2 (old, 2026-11-05b) | 27 | 94.4% | 62.1% | 0.55 | 100% / 47.0% |
| agent grade >= 1 (old) | 102 | 54.4% | 100% | 0.43 | 81.5% / 90.1% |

Coverage (targets with at least one comp): overall 75.8%, selector 81.8%. Per question vs the agreed answer
(kappa): overall call 0.92, revenue model 0.90, chain step 0.85, customers 0.82, product 0.71.

## Open issues

- The selector and old-agent rows are the saved baseline runs, not reruns on the same day; selector reruns alone
  move direct recall by several points (`v2/04_selection/README.md`).
- Question 1 under the 11-27 ruling is stricter than the labels it is scored on (reviewers used the earlier wording).
- Two runs needed a resume: a 5-hour CLI usage limit (pilot6 29b) and one malformed structured answer (checking).
- The agent looks things up rarely (about 85% of pairs with no lookup).

## Next

- Review and merge; if adopted, point `current.toml [agent_grading]` at the checking/full run and add the overall-call
  profile to `progress.py`'s built-ins.
- Site: the agent section (people write it); numbers from `latest.csv`.
