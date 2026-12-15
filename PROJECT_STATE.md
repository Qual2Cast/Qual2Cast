# Project state

Short, current summary. Detailed history is in conversations/; methodology
for the scrape is in website_scrape/README.md.

_2026-12-15 (latest), the industry advisor is no longer named in the README or the site, at his request (Michael).
Branch `michael/wip`._
- `README.md` and `site/` call him "our industry advisor" (Acknowledgements, Data, the five v0 era labels, the HTML
  comments that ship in page source) and drop his name from the site's notes (`site/README.md`, `PRODUCT.md`,
  `DESIGN.md`, `.impeccable/`, `release.toml`, allowlist, a test fixture, a facts docstring). His surname is now in no
  tracked file; his first name stays in older notes, code comments and notebooks outside the README and site, and in
  git history. `site/tests` 73 pass; `check.py` OK. Handoff: `conversations/2026-12-15-industry-advisor-name.md`.

_2026-12-05, README for reproducing on a fresh clone; fresh-clone notebook checks fixed (Michael). Branch
`michael/wip`._
- `README.md` rewritten again after a grill with Michael: for Aziz, engineers and recruiters who want to run the
  project themselves. Order: opening (question, six-step Mermaid flow with each step's folder, findings in words,
  "Built with"), Installation, Reproducing the results (notebooks, report, model reruns with `--dry-run`), Where
  everything is (short), Where we left off, Team and acknowledgements (coordinators only, link to the Team page). Cut:
  Terms, Project rules, the repository map, the full team list, Next steps as its own section.
- `v2/rerun_notebooks.py` (new): runs every v2 notebook in order, one line per notebook with its checks, executed
  copies to `rerun/` (ignored), lists the dated figure folders a rerun adds.
- Fresh-clone rehearsal (clone of 3f3a2f17f in a scratch folder, no model calls): install and 389 tests fine, report
  renders, but 3 notebooks failed checks. Causes: two stale checks (06 cohort sizes before round 4's `v3_r4` 399 and
  `v3_r4_list` 370; 10's allow-list missing `extend_label_book.py`, a guard, and `build_selector_overlap_nb.py`, a
  text line) and line endings (a Windows clone checks LF files out as CRLF, so recorded hashes no longer match: 06's
  Barbara rebuild, 14 checks in 09). Fixed: `nbtools.matches()` accepts a recorded hash as is, LF or CRLF (one
  mixed-ending plan file, `PREREG_TRAITS.md`, pinned to its LF form after checking the working copy's bytes equal the
  recorded hash); 06 `same()` compares line breaks inside text fields as LF; the two stale checks updated. The three
  notebooks re-executed in place (13/13, 83/83, 19/19; 3 dated figure folders under `outputs-local/v2/09_analysis/`).
  After the fix, on the fresh clone: 393 tests pass, all 13 notebooks pass every check, site check OK.
- Site: Team page labels Michael (project coordinator) and Kethan (stand-in project coordinator); How to reproduce
  matches the README (clone, `rerun_notebooks.py`, model reruns with `--dry-run`, `quarto render site`); Michael's
  edit to Data (how Aziz's list and recipe are introduced). Handoff: `conversations/2026-12-05-readme-reproduction.md`.

_2026-12-04, handover README for Aziz (Michael). Branch `michael/wip`._
- Aziz asked for everything needed to restart the project (reports, data, company profiles, LLM prompts). The main
  `README.md` is rewritten around that: where the report, data, profiles, prompts (per step: model, version, the
  script that writes it, the saved prompts and answers), comp lists, labels and results are; where we left off; set
  up; and team, next steps, terms and acknowledgements taken from the site (Michael project coordinator, Kethan
  stand-in coordinator).
- The general facet fill's prompts were never committed (v1 kept `codex_runs/` local), so
  `v2/02_profiles/scripts/rebuild_facet_prompts.py` rebuilds them with no model call into
  `outputs-local/v2/02_profiles/facets_sonnet_prompts/`: 543 of 543 match the hash each profile saved. 3 new tests;
  `v2/02_profiles/tests` 44 pass.
- Glossary "Tie-break judge" (site and README) now gives the 11-27 rule (the judge's outcome breaks a split; majority
  of four on the round 4 re-checks) instead of the old "earned" rule. `site/scripts/check.py` OK.
- `v2/EVAL_METHOD.md` (diagram, section 3 "Reviewers and ties", steps 4-5, decided list) and the `v2/README.md` 07 row
  now give the current tie-break rule.
- Still open: the team calls from 12-02 (what to pin in `current.toml`, the turn-cap fix, re-scraping 12 companies). Handoff:
  `conversations/2026-12-04-handover-readme.md`.

_2026-12-02, selector overlap with the round 4 labels (Michael). Branch `michael/wip` (Michael's one working branch; from
`origin/main`; PR #49, which replaced #48 when the branch was renamed; the ch5 site edits in the working tree stay out of it)._
- **Plan (grilled with Michael; table in the handoff):** tune the selector to its overlap with the labels, judged on
  the held-out checking half (`outputs-local/v2/09_analysis/progress/splits/`, 34 tuning / 33 checking targets).
  Positive = direct (grade 2). Tuning number = direct F1 from the target-mean precision and recall on the pairs on
  the selector's B3 list (cohort `v3_r4_list`); peer recall and direct recall over every labelled pair alongside.
  Unlabelled keeps are left out of precision and counted (more than 10% of a variant's checking keeps unlabelled = no
  win). A no-call rule counts only if it beats each unchanged run on the tuning half; call variants run 3 times; one
  variant is recorded once on the checking half. Eric's top-K = 8 parked.
- **Round 4 labels** (Kethan and Riya; their own names kept, `_kethan` / `_riya`): `round4_labels.py` copies the two
  tabs byte for byte (`outputs-local/v2/06_labels/rubric_v3/round4/filled/`). Kethan vs Riya (118 pairs): direct
  93.2% (kappa 0.86), peer 89.0% (0.71). GPT-Terra answered the 88 new pairs blind (prompt `2026-11-27a`, 88/88 ok);
  where Kethan and Riya agree it gives the same direct outcome on 94.0% (kappa 0.88).
- **`v3_r4`** (`rubric_v3.py final --majority`; 30 re-checks: majority of four humans, Terra only on 2-2; 88 new
  pairs: Kethan and Riya, Terra on a split): 399 pairs, 67 targets; 148 direct, 106 adjacent, 145 not; direct by
  agreement 357, majority 15, Terra 27; none open. 9 of 30 re-checks changed score (six 0→1, two 1→2, one 1→0); the
  other 281 v3 pairs keep their `v3_final` label. The 29 tier-2 picks from B3 ranks 11-15 hold no direct peer, so
  `v3_r4_list` (370 pairs) has all 148. Pinned `current.toml [rubric_v3] final_r4`; `final` (`v3_final`) unchanged.
- **Baseline on `v3_r4_list`** (five unchanged `2026-11-04a` runs: pinned, repeat1-2, new repeat3-4). Checking half
  (ledger, five rows): direct precision 79.2-84.5%, recall 70.3-79.8% (pinned run 84.0% / 73.8%); F1 0.745-0.821.
  Tuning half: precision 89.5-92.9%, recall 82.1-88.3%, F1 0.872-0.906.
- **No-call levers (tuning half):** best B3 rule "also keep dropped candidates with similarity >= 0.524" +0.008 F1
  (better on all five runs; about one pair), "drop B3 rank > 7" +0.003; votes: kept by >= 2 of 5 unchanged runs F1
  0.910, by >= 4-6 of 15 runs 0.914, against the best single run 0.906. Error review (majority of the unchanged runs
  vs the label): 15 disagreements, 11 missed direct peers rejected over niche, channel or region (ADP-Alight,
  GDYN-Hackett and ISG, SMPL-Herbalife, SHEN-ATN), 4 kept non-direct (3 adjacent).
- **Prompt variants (tuning half, 3 runs each; direct F1 against the unchanged band 0.872-0.906, mean 0.893):**
  `2026-12-02a` (the four rubric questions as the good/bad test) 0.751 / 0.806 / 0.820, mean 0.792: precision
  98-100% but recall 61-70% (one "no" rejects); dropped. `2026-12-02b` (one added line: niche, sub-segment, channel,
  region or size differences alone don't make a comp bad) 0.902 / 0.914 / 0.919, mean 0.912: recall 89.9-90.9%,
  precision 89.5-92.9% (unchanged), 1-3 unlabelled keeps; beats the band. Error review of the 15 tuning
  disagreements (by hand, scratch): 7 selector too strict, 4 noisy labels (re-check majority or Terra), 2 wording
  mismatch, 2 selector too loose, 0 misread descriptions.
- **Checking-half record, fixed before scoring (2026-12-02 ~09:45Z):** `2026-12-02b` runs 3 times on the 33 checking
  targets (`..._2026-12-02b_..._checking_run1-3`), not scored until Michael picks among `02b` and the agent setups
  on tuning numbers. The pick is recorded as its 3 ledger rows on `v3_r4_list` / `checking_half.txt`; it counts as
  better when its mean direct F1 is above the five baseline rows' mean (0.776); the baseline range 0.745-0.821 is
  shown next to it.
- **Fiona's agent** (prompt `2026-11-29b`, unchanged; `v3_r4_more_2026-12-02`, 133 more pairs, 131 ok, 2 CLI
  turn-limit errors after two retries, counted as no): 370 labelled list pairs graded in all. Tuning half, mean direct
  F1: agent alone 0.905; selector `04a` 0.893, `04a` or agent yes 0.906, `04a` and agent yes 0.887; `02b` 0.912,
  `02b` or agent yes 0.910 (recall 0.945), `02b` and agent yes 0.903 (precision 0.98). 93% of agent pairs end in one
  step, 7% use a lookup: its cost is about one call per list pair (6.8 per target). The 9 tuning targets it leaves
  empty have no direct peer among their labelled pairs.
- **Pick and checking-half record (Michael: `02b` alone).** Ledger, 3 rows: direct F1 0.767 / 0.758 / 0.749, mean
  0.758 against the unchanged mean 0.776 (range 0.745-0.821): **not better; `04a` stays pinned.** Precision 76-79%
  (unchanged 79-85%), recall 73-74% (70-80%), unlabelled keeps 2.7%. On all 67 targets `02b` ties `04a` (mean F1 0.834
  both; precision 0.847 vs 0.871, recall 0.822 vs 0.800; `02b`'s three runs span 0.832-0.835, `04a`'s 0.819-0.862).
  Fiona's agent re-scored on `v3_r4_list` (checking, one ledger row; her setup, chosen before her 11-29 checking run):
  direct precision 92.2%, recall 85.2%, F1 0.886, coverage 75.8%. The selector falls 0.893 -> 0.776 from tuning to
  checking; the agent 0.905 -> 0.886.
- **A, B, C (tuning half; 2026-12-02, after the upload):** A, prompt `2026-12-02c` (the agent's rubric guide in one
  call per target; overall call first, then the four questions; the overall call decides): F1 0.901 / 0.904 / 0.910,
  mean 0.905 (precision 0.898, recall 0.912, peer recall 0.583): equals the agent alone on tuning at 1 call per target,
  0.001 under the best unchanged run, so not past the band. B (`selector_overlap.py cascade`): the agent only on B3
  ranks <= 5 keeps its F1 (0.911) at 4.2 calls per target instead of 6.3; the selector, then the agent on its drops at
  B3 rank <= 5: F1 0.912 (`04a`) / 0.918 (`02b`) / 0.912 (`02c`) at about 3.3 calls per target. C (`fill`): the empty
  targets have no direct comp on their list; a tier-2 fill reaches full coverage only by B3 rank 1, about 4 adjacent
  and 3 not-a-peer of 7 fills. Whether any of these gets the second checking-half look is Michael's call.
- **Second look, fixed before the runs (2026-12-02, Michael: `02c`):** `2026-12-02c` runs 3 times on the 33 checking
  targets (`..._2026-12-02c_..._checking_run1-3`), recorded as 3 ledger rows on `v3_r4_list` / `checking_half.txt`
  with "second look" in `change`. It counts as better when its mean direct F1 is above the unchanged runs' mean
  (0.776); shown next to `02b` (0.758) and Fiona's agent (0.886). The cascade (B) gets no checking look.
  **Result:** direct F1 0.808 / 0.817 / 0.821, mean 0.815 against 0.776: **passes** (a second look; all three runs above the unchanged mean, the mean at the top of the unchanged range 0.745-0.821). Precision 77-79% (unchanged 79-85%, agent 92%), recall 85-86% (unchanged 70-80%, agent 85%), peer recall 56-57%, coverage 91-94% (unchanged 82-88%, agent 76%), unlabelled keeps 4-5%. All 67 targets: F1 0.858 (0.853-0.863) against 0.834 for `04a` and `02b`. `02c` carries the agent's recall at one call per target, not its precision. Pinning it in `current.toml` is a team call; `04a` is still pinned.
- **Coverage, read against what can be covered** (`selector_overlap.py coverage`; counts only): 8 of 33 checking targets (9 of 34 tuning) have no direct peer among their labelled list pairs, so a direct-only selector can honestly cover at most 76% (74%). Checking half: Fiona's agent covers 76%, its 8 empty targets are 7 with nothing direct to find and 1 miss, and it keeps 1 adjacent on the no-direct targets. The selector `04a` covers 84% by keeping 6.2 pairs per run on no-direct targets (4.2 not a peer); `02b` 85% (6.0 not a peer); `02c` 92% (3.3 not a peer, no target with a direct peer left empty). The agent's lower coverage is mostly correct emptiness; the gap is upstream: about a quarter of targets (17 of 67) have no direct peer on their B3 list.
- **Final check, declared before any holdout run (2026-12-02, Michael: "run all 3"):** `v2/10_final_holdout/scripts/
  final_setups.py` (locked, `--final-check`), setups: selector `2026-11-04a` (pinned), prompt `2026-12-02c`, Fiona's
  agent (rubric v3, `2026-11-29b`, overall call). Part 1: Barbara's 24 named direct-peer pairs (19 Yes, 5 No; No is not
  a 0), each named peer added to its target's B3 list as one more candidate (holdout companies are never in the comp
  pool); reported: Yes kept of 19, No kept of 5; selectors 3 runs, agent once. Part 2: the 160 holdout targets' B3
  lists (pool: training firms), one run per selector setup, the agent on every list pair; valuation against "no
  matching" (median absolute % error with bootstrap, % within 25%, % closer than no matching) for B3 median, B3
  similarity-weighted and each setup's kept comps (median), kept-only and with the B3 median where nothing is kept;
  coverage. No prompt or setting changes after this line. Also the existing `final_check.py` parts as they are.
- **Final check, part 1 result** (`setups_20261202/`, 2026-12-02): Barbara's Yes pairs kept of 19 / No kept of 5.
  Selector `04a`: 19/19/19 and 4/3/2 (runs 1-3); `02c`: 19/19/19 and 4/4/4; Fiona's agent: 17 and 0. The agent's two
  missing Yes pairs (ED-BKH, IMKT.A-WMK) and one No pair (FOR-JOE) stopped at the CLI turn limit in all 6 attempts
  and count as not kept; on the 21 it graded it is 17 of 17 Yes and 0 of 4 No. The selectors keep about 3 of 9
  candidates per list (64-72 of 162 pairs). Supplementary (after the declaration): with `agent_loop.py
  --first-answer-at-turn-cap` the 3 failed pairs finish (ED-BKH yes, IMKT.A-WMK yes, FOR-JOE no): 19 of 19 Yes, 0 of 5
  No.
- **Final check, part 2 result** (`setups_20261202/results_20261203T051054Z/`, finished 2026-12-03 05:11Z): the 160
  holdout targets' B3 lists (1,092 pairs). Agent: 1,042 ok, 21 invalid, 29 stopped at the CLI turn cap (not kept);
  the 29 re-run with the turn-cap fix (supplementary): 19 ok, 10 invalid. Coverage (targets with a kept comp, of 160):
  `04a` 113 (214 pairs kept, median 1 per target), `02c` 127 (287, 2), the agent 96 (200, 2), with the fix 97 (205).
  Valuation, median absolute % error (gain on "no matching" 39.9, 95% interval): B3 median 33.1 (+6.9, -2.1 to 12.6);
  `04a` kept comps 37.4 on 113 targets (+2.7, -10.8 to 11.9), else B3 median 36.6 (+3.4); `02c` kept 33.9 on 127
  (+1.5, -8.3 to 13.1), else B3 34.1 (+5.8, -4.8 to 14.2); the agent kept 33.5 on 96 (+0.5, -9.2 to 12.4), else B3
  34.5 (+5.4, -5.2 to 13.8); with the fix kept 32.2 on 97, else B3 33.5 (+6.4, -5.3 to 14.3). No setup's interval
  clears 0, and no setup is shown to beat the B3 median. Notebook `v2/09_analysis/selector_overlap.ipynb` section 9.
  Run outside Claude Code by `v2/10_final_holdout/scripts/final_overnight.sh` (plan usage limit, waits resumed).
- **Slip:** an early `selector_overlap.py agent` run printed checking-half numbers for the agent combinations before
  a variant was chosen. The table is now tuning-only (regenerated), the both-halves `agent.csv` was deleted, and the
  pick rested on tuning numbers only. The checking half has now been used once (the `02b` record plus the agent
  re-score); any later variant checked there is a second look and is marked so.
- Notebook `v2/09_analysis/selector_overlap.ipynb` (results at a glance, labels, noise band, rules, votes, agent
  setups, variants, checking records, both halves, errors) runs end to end; linked from `analysis.ipynb`. Tests: 05 36
  pass (Fiona's, offline); 04 32, 06 and 09 pass (143 before the `02b` test). Next (Michael, 2026-12-02): A, a list-wise
  prompt `2026-12-02c` (the agent's four questions per candidate, the overall call decides; one call per target) on
  the tuning half; B, cascade rules for the agent's cost from existing verdicts; C, a labelled adjacent fill tier for
  empty targets. Handoff: `conversations/2026-12-02-selector-overlap.md`.

_2026-11-30, agent grader on rubric v3 (Fiona). Branch `fiona/agent-rubric-v3`._
- `agent_loop.py --rubric v3` (prompt `2026-11-29b`): the agent answers the overall call and the four rubric v3
  questions with citations; the score is derived. Tuned on 12 tuning targets, run once on the checking half
  (`outputs-local/v2/09_analysis/progress/splits/`, 33 targets, 155 pairs).
- Checking half (target means): **agent overall call** direct precision/recall 88%/91% (kappa 0.86), vs selector
  80%/82% (0.71) and old agent grade 2 94%/62%; derived score 2: 100%/74%. Three ledger rows (`v3_agent_*`).
- Question 1 (product) is the weak answer (kappa 0.71 vs agreed); the overall call agrees best (0.92).
  Handoff: `conversations/2026-11-30-agent-rubric-v3.md`.

_2026-11-28, rubric v3 tie-break, headline labels `v3_final`, traits rerun (Michael). Branch
`michael/rubric-v3-labels`._
- **Rulings (team, 11-27; `v2/06_labels/RUBRIC_V3.md`):** question 1 judged on the comp's main business (the one its
  description leads with); question 2 = "the same buyers, in the same role", any business of the comp (P318 stays a
  yes); Boston Omaha anchor fixed to match. Headline = same outcome; a split outcome takes the LLM judge's (2 of 3).
  No Riya, no re-answer this round.
- **GPT-Terra judge** (`judge_v3.py`, Codex CLI, `gpt-5.6-terra`, prompt 2026-11-27a): all 323 pairs, 0 failures,
  ~13 s and ~15k input tokens a call. Matches the reviewers where they agree: direct 95% (kappa 0.88), peer 88%
  (0.74), overall call 91% (0.80). Kappa with Matthew >= Matthew-Barbara on every question; sides with Matthew on
  29 of 35 direct splits. Anchors 12/12.
- **`v3_final`** (`rubric_v3.py final`, pinned `[rubric_v3] judge`, `final`): 311 pairs, 67 targets; 106 direct, 78
  adjacent, 127 not; none open.
- **Baseline on `v3_final`** (ledger; cohort switched in `current.toml`): selector direct precision/recall 87%/87%,
  peer 96%/61% (it is asked for the same business, so it drops adjacents by design: keeps 86/106 direct, 6/78
  adjacent, 4/127 not); agent 2 97%/59% direct; B3 top 7 51%/99% direct. Agent profiles now stack the 30 extra B3
  pairs (`[agent_grading] extra_verdicts`), so all profiles cover 311 pairs.
- **Traits, pre-registered rerun on `v3_final`** (amendment fixing the cohort before the run): large customers and
  mission-critical do not hold (direct -2.1, +3.4, nulls). Findings: big-ticket peer +17.2 (q 0.094; direct null),
  recurring revenue direct +11 in non-services and non-consumer cells, asset-heavy negative peer cells. Round 2 0/40;
  overall-call cross-check 1/30 (`trait_uplift.py --outcome overall`, new).
- **Selector trait lines** (all ten traits, one data line each, prompt versions `2026-11-28a`-`28k`; 67 targets;
  two reruns of the unchanged prompt as the noise band): none moves the selector beyond rerun noise (rerunning alone
  spans direct recall 82.7-89.2%). `v2/04_selection/README.md`.
- **Peer mix by sector** (`peer_mix.py`): adjacent per direct 0.17-0.35 in healthcare, business services,
  construction/real estate vs 1.27-1.77 in consumer and manufacturing; adjacent = "product no, customers yes" (66/78).
  Selector keeps 0 comps for 13 of 67 targets, 1 for 22.
- **Profile shape (team, experimental):** every direct peer, filled up to k = 3 with flagged adjacents when short.
- **EXPERIMENTAL recall audit** (`recall_audit.py`, GPT-Terra on 150 comps below B3's lists for 10 targets): 0 new
  direct peers; 21 new adjacents for the 7 thin targets. Thin profiles look like a small pool, not a retrieval miss.
- **EXPERIMENTAL tier-2 fill** (`tier2_fill.py`, `tier2_llm.py`): filling to k = 3 reaches 62-67 of 67 targets, but
  only 48-60% of the added comps are at least adjacent (no rule clearly best; `llm_tier2` 59% [44-73]); whole-profile
  direct precision falls from 87% to 61-66%.
- **Round 4 sheet (final reviewer round)** ready: `outputs-local/v2/06_labels/rubric_v3/round4/round4_sheet.xlsx`,
  118 pairs (32 unlabelled selector keeps, 56 tier-2 picks, 30 tie-break re-checks), 11-27 wording in the key.
- Notebooks: `labels.ipynb` 3.8 (13/13 checks), `analysis.ipynb` 3.5-3.12 (83/83). Tests: v2 pass (see handoff).
  Next: send round 4 to Matthew and Barbara; score it into the labels; decide on tier 2 with those labels; site facts.
  Handoff: `conversations/2026-11-28-rubric-v3-tiebreak-and-traits.md`.

_2026-11-27, rubric v3 labels in: Matthew and Barbara, 323/323 (Michael). `v2/06_labels/README.md`._
- Filled sheet moved to `outputs-local/v2/06_labels/rubric_v3/filled/rubric_v3_filled_matthew_barbara_20261127.csv`
  (bytes unchanged, manifest); scores + consensus run `rubric_v3/scores/20261128T001954Z/` pinned in
  `current.toml [rubric_v3]`; cohorts `matthew_v3_311`, `barbara_v3_311`, `v3_agreed`; `labels.ipynb` 3.7.
- 311 scored pairs: kappa overall call 0.76, product 0.61, customers 0.57, revenue model 0.86, chain step 0.63;
  direct 0.76, peer 0.56 (old form vs v2: 0.19). All four answers agree on 180 pairs (101 direct, 8 adjacent, 71
  not); 131 need a tie-break. Product splits one way (Barbara yes / Matthew no 62, reverse 1). Overall call tracks
  the direct score. Anchors 11/12 as proposed (Barbara: no on P318 customers).
- Headline set scored both ways (`v2/09_analysis/scripts/headline_sets.py`, run `headline_sets/20261128T004855Z/`,
  45 dev targets common to all profiles): same 72 direct peers; "same outcome" keeps 96 more agreed non-direct
  pairs (agent ≥ 1 direct precision 69% → 42%, selector 91% → 87%) and 116 vs 80 peers; ties to break 83 vs 131.
- Tests: v2 307 pass; labels notebook 10/10 checks. No model calls. Next: rule on question 1, P318 and the headline
  agreement set, tie-break, rescore the baseline and rerun the X-learner on v3.
  Handoff: `conversations/2026-11-27-rubric-v3-labels-in.md`.

_2026-11-25, website look, the 10/28 v0 note quoted, acknowledgements (Michael). `site/README.md`._
- **Look:** Rational AI's palette and type in a field-guide book frame (`site/theme.scss`, `site/DESIGN.md`); one
  accent; dark mode by toggle (light default); real names with GitHub links on the first page.
- **v0:** the team's 10/28 note to Aziz is quoted word for word in the chapter each section belongs to (`.excerpt`
  blocks, README rule 4). **v1:** Michael's note closing the Introduction says why the book covers v0 and v2 only.
  New unnumbered Acknowledgements page (thanks to Aziz, owner Eric).
- 51 site tests pass; check OK (0 typed numbers; 36 placeholders while drafting). Open: the note's Google Sheet link
  goes public with the site; ask Aziz about the Rational AI resemblance.
  Handoff: `conversations/2026-11-25-website-look-and-v0-note.md`.

_2026-11-25, project website scaffold (Michael). Start at `site/README.md`._
- **`site/`**: Quarto book (Python), built by `.github/workflows/site.yml` and served at
  https://qual2cast.github.io/Qual2Cast/ once merged to `main`. For Aziz on **Dec 3**, class presentation **Dec 8**.
  About comp quality; EV/EBITDA once; no single-target walk-through; slides made separately (they copy `facts.csv`).
- **People write every sentence**; agents built the scaffold, checks and data only. No typed numbers: 131 named facts
  from 37 sha256-pinned files, 8 figures, 4 tables; placeholders block a release build. Freeze Nov 30, refresh by Dec 5.
- Checks: 51 site tests pass, locally (light env, no torch) and on GitHub Actions (PR #43: pins, tests, render all pass).
  Fact checks corrected the README (40.1% vs 36.8-37.9% on the same 107 targets) and GRADING_REVIEW (kappa 0.36).
  Handoff: `conversations/2026-11-25-website-scaffold.md`.

_2026-11-24, v2 started: eval method, rubric v3, sub-segment traits (Michael). Start at `v2/EVAL_METHOD.md`._
- **v2 is a full working copy of v1a** (all ten components, pipeline, notebooks); v1a frozen as the record (267
  tests pass, unchanged). New runs write to `outputs-local/v2/`; existing runs are read in place from
  `outputs-local/v1a/` (`paths.src()`), so v1a's 199 MB of outputs are not copied. v2: 293 tests pass, all 12
  notebooks run with checks passing. AGENTS.md and the root README point at v2.
- From v2 on, all of outputs-local/vN/ is committed (history, logs, caches); decided by Michael 2026-11-24; repo is public.
- **North star**: overlap of the comp profile with labels two reviewers agree on (precision and recall, any and direct
  peer). Kappa gates the labels; X-learner is a diagnostic; EV/EBITDA once. No new run on the 160 holdout targets.
  B3, selector and agent unchanged this round.
- **Rubric v3** (`v2/06_labels/RUBRIC_V3.md`): overall call ("comp set?") first, four questions with the customers
  question tightened, 12 named anchor pairs (proposed rulings), unsure tick; score 2/1/0 as rubric v2. Replaces the
  12-facet yes-count plan. Ties: GPT-Terra only where it earns it, else a third person. Blind sheet, one tab per reviewer, with the
  question key on top: 323 pairs (311 scored), `outputs-local/v2/06_labels/rubric_v3/rubric_v3_sheet.xlsx`.
- **Traits and tags** (`v2/02_profiles`): 10 yes/no/unknown questions per company, Sonnet on the subscription CLI,
  prompt `2026-11-24a`. 30-company test filled twice: every question kept (flips ≤ 2/30, unknown ≤ 1/30).
- **Trait fill:** 533/533 companies (Sonnet, subscription CLI), pinned in `v2/current.toml [traits]`; unknown 0%
  except large customers 2.1%.
- **Trait X-learner** (`v2/09_analysis`): pre-registered and committed first (`41551066`), then run on Matthew's v2
  labels (262 pairs): `outputs-local/v2/09_analysis/trait_uplift/20261124T101142641398Z/`. 15 of 60 tests are
  findings at BH q = 0.10. Robust: **large customers** (direct +8.6 pp, peer +19.0 pp, full support). Weaker:
  people-delivered (direct +11.2, rare trait), big-ticket (peer +30.1 only, rare trait). Cyclical demand negative in
  two cells, unexplained. Recurring revenue and asset-heavy: no finding. Single reviewer, v2 wording: rerun
  unchanged on rubric v3 labels. Page: https://claude.ai/artifact/YPre3LM2i4agexKtLBH6oy (private).
- **Trait round 2** (designed after round 1, so its own plan `PREREG_TRAITS_R2.md`, commit `b3b5e309`, and its own
  BH family of 40): cyclical demand split into maintenance-led and publicly funded, plus serial acquirer and
  mission-critical (prompt `2026-11-24b`, 533/533 filled, pinned `[traits_r2]`). Run
  `outputs-local/v2/09_analysis/trait_uplift/20261124T111715563218Z_r2/`: **mission-critical** is the strongest trait
  of either round (direct +10.6 pp, +4.3 to +18.3; peer +25.1; a finding in all 10 tests, full support). The three
  rare traits (4-6% yes) are unsupported (too few pairs differ). Leads until the rubric v3 rerun. Notebook
  `v2/09_analysis/analysis.ipynb` 3.1 (round 1), 3.2 (round 2), 3.3 (ledger): 27/27 checks pass.
  Handoff: `conversations/2026-11-24-v2-eval-method.md`.

_2026-11-19, agent grading reviewed (Michael). `v1a/05_agent_grading/GRADING_REVIEW.md`._
- Agent grade ≥ 1 is the any-peer filter: vs Barbara's 293 pairs precision 91.8%, recall 83.2%, kappa 0.63;
  the selector keeps 32.7% of her peers (precision 95.7%) and behaves as a direct-peer filter (keeps all 24 of
  her 2s; kappa 0.77 vs Matthew's 2s). Barbara vs Matthew (rubric v2) agree at kappa 0.19.
- Barbara's C/S/E ranking: not used downstream until reworked (S restates the grade from the same answer; +0.6
  points over grade-then-B3, interval −5.3 to +5.9; her 80% coverage rule met by 27/293 pairs). No
  0/25/50/75/100 facet scale in new work; facet judgments go yes/no (rubric v2).
- With the agent filter, a list cap at 7 mostly removes peers (15 of 18 kept at ranks 8-10); it only saves calls.
- New `filter_comparison.py` (no model calls), run `outputs-local/v1a/05_agent_grading/filter_comparison/
  20261119T033731Z/`; 05 tests 26 pass. Next: second reviewer on rubric v2, agent asks the four questions,
  rework the ranking on split labelled targets. Handoff: `conversations/2026-11-19-agent-grading-review.md`.

_2026-11-19 (later), v1a: teammates' graphs and tables back in the component notebooks (Michael)._
- Rule (Michael): keep each person's graph/table code close to the original, adapt only to the current facet data,
  results inline in the notebooks; deprecated parts stay in v1. Plots in v1a notebooks: 5 -> 36; no warnings in any
  notebook; v1a tests 267 pass. No model calls.
- 03: `similarity_methods.ipynb` (diagnostics, B0 -> B3 build-up whose last step equals the current list, BM25 charts,
  golden-set charts, per-reviewer check, B3 per-facet contributions, build-up on dev_293) and the showcase fall-off
  charts (mutual top-10 marks instead of z cut-offs). Finding: on the current facets B3 lists Lamb Weston (0) for WEN.
- 04: facet AUC/lift/heatmaps against the current selector (combined B3 AUC 0.90; customers and end markets separate
  its keeps weakly). 05 and 07: outcome and business-fit charts (judge stricter on offerings than the agent).
  08: v1 step-7 measures and showcase table (WEN selector keeps only BROS: +176%). 01/02: universe and profile tables.
  09: Kethan's stakeholder notebook in place of a separate figure script.
- Left in v1 (deprecated or out of scope): method 2, Sol holdout grades, v0 routes, holdout sections, company size,
  the 11-10 integration study, Haiku fill history, business-split evaluations, the 0-3 evaluator.

_2026-11-19 (later), v1a 09: X-learner as an ablation, with figures (Michael)._
- Stage ablation added to `facet_uplift.py` (`agent_grade`: the agent's 0/1/2 grade as treatment, adjusted for the
  12 B3 signals). On `dev_293`: agent grade +49.9 pp (45.2-54.3; DR +48.3) beyond B3; selector keep +4.0 pp
  (0.1-7.6; DR -9.7, fragile). `human_peer`/`human_rating` re-pinned (other rows identical). 14/14 notebook checks
  and all v1a tests (263) pass. No model calls.
- Figures and tables live in `v1a/09_analysis/analysis.ipynb` section 3: Kethan's stakeholder notebook ported cell
  by cell (only run paths, the 12th B3 signal and typed counts changed), plus Method C (selector keep) and the stage
  ablation drawn with his functions. PNG copies: `facet_uplift/20261119T031040215833Z/presentation/<stamp>/`.
- Rule for v1a (Michael): keep teammates' graph/table code as close to the original as possible; results live in
  the notebooks. Audit: the port dropped most v1 plots (03 retrieval 8 -> 1, 08 valuation 23 -> 0, 02 profiles
  4 -> 0, 07 judges 2 -> 0); 09 is fixed, the others are next.
- Findings page since v0 (private artifact): https://claude.ai/artifact/Qzu78vEfeptoNdvWthtrXp.
- Next: a selector prompt that weighs services/customers/end markets, checked with the selector-outcome facet
  ablation. Handoff: `conversations/2026-11-19-xlearner-ablation-figures.md`.

_2026-11-19, v1a: all components ported (Michael, for Kethan). Not committed; waits for Michael's review._
- Start at `v1a/00_overview.ipynb`. 05-10, Kethan's runner (`v1a/pipeline/`) and the overview are in; all 12
  notebooks run with their checks passing; v1a tests 226 pass. No model calls.
- X-learner (09) on the current lists: people's peer grade goes with primary services (+24 pp), end markets (+21),
  customer segment (+21), products (+15); the Sonnet selector keeps most on sub-sector (+13) and offering
  description (+11) and under-uses services, customers and end markets. The selector's keep adds +4.0 pp
  (0.1-7.6) beyond the B3 facets. v1's two X-learner runs reproduce. Runs pinned in `current.toml`.
- Valuation (08, training targets): no list beats "no matching" (31.9%) with confidence; selector 30.6% vs B3
  32.6% on the 265 targets where it kept a comp.
- 10 is locked (`FINAL_CHECK = False`; 15 leak checks pass). v0-route holdout scripts stay in v1.
- Judges (LaaJ) use GPT-Terra (`gpt-5.6-terra`) from 2026-11-19 (`current.toml [judges]`).
- 30 extra B3 pairs (training only, all kept by the selector, none in the 293) through the agent loop with the
  293 run's settings: 28 graded 2, 2 graded 1. Added for Barbara's review to
  `outputs-local/v1a/06_labels/barbara_293/sonnet_label_b3_kept_30_20261119T030414Z.xlsx` (323 rows; new
  `extend_label_book.py`). Run: `outputs-local/v1a/05_agent_grading/b3_kept_30/`.
- Next: Barbara grades the 30; agent grading reviewed in a separate session (Michael); point AGENTS.md/README
  at v1a.

_2026-11-18, v1a: the pipeline reorganized by component (Michael, for Kethan). Steps 1-3 (01-04)._
- 04 selection: first selector run on the current B3 list (Sonnet 5.5 via the Claude CLI on the subscription,
  prompt `2026-11-04a`): 373 targets, 2,538 pairs, 507 kept; keeps 24/24 of Barbara's 2s, 42/178 of her 1s, 3/91
  of her 0s. Judge (LaaJ) stays GPT-family.
- 01 universe, 02 profiles, 03 retrieval have scripts, tests and one notebook each; every notebook reproduces the
  saved v1 numbers (universe and split exact; facet tables rebuild exactly; B3 list same 2,538 pairs). v1a tests 180
  pass. 98.5% of Sonnet general facet values are from model knowledge (10 companies use website lines).
- New `v1a/` beside a frozen `v1/`: ten component folders (01 universe … 10 final holdout) plus `common/`, each with
  a README; one notebook per component comes in step 3. `v1a/current.toml` names the current runs (Sonnet fills,
  B3 "Sonnet + Fiona sub-sector", Sonnet selection, agent run `ranking_45targets_sonnet`, cohort `dev_293`).
- `outputs-local/v1a/<component>/` seeded from v1 tables (`seed_manifest.json`: 153 files copied, 43 raw folders
  linked); `financials.csv` only in `08_valuation`. Mapping of every v1 file: `v1a/MIGRATION_MAP.csv`.
- Barbara's 24 in-universe direct-peer pairs are the locked `10_final_holdout`; the 66 external pairs are not
  seeded. Matthew's rubric v2 and Kethan's `kethan/wip` pipeline are taken in; `riya/wip` left out.
- Pair ledger (v1 files): human review 353 unique pairs, agent loop 365, LLM judges 2,275, LLM screens 5,291.
- v1 unchanged (204 tests pass). No model calls. Next: Michael reviews 01-03, then port 04 → 10 the same way.
  Handoff: `conversations/2026-11-18-v1a-reorganization.md`.

_2026-11-17, Barbara's direct-peer pairs (Fiona, for Kethan)._
- 90 target-comp pairs Barbara picked (45 targets x 2). 64 comps outside the universe got Sonnet facets
  (first pass only, no saved pages); agent loop (Sonnet, --facet-scores) ran on all 90.
- Development: `outputs-local/v1/integration/sources/sonnet_label_direct_peers_20261118T014938Z.xlsx` (359 rows).
  Holdout: `outputs-local/v1/holdout_completion/direct_peers_20261118T014938Z/` (24 rows). Yes = 2, No blank.
- Of Barbara's 62 Yes pairs the agent graded 47 as 2, 12 as 1, 3 insufficient evidence. No B3 scores exist for
  these pairs. Handoff: `conversations/2026-11-17-direct-peer-pairs.md`.

_2026-11-13, facet-lift original-rating extension._
- Added `--outcome rating` to preserve human grades 0/1/2 and estimate differences
  in expected rating points, using bounded ridge response predictions. Standard
  X-learner treatment remains strong/weak facet match. The existing binary
  `--outcome peer` default and its saved results remain available.
- New rating run `outputs-local/v1/facet_uplift/20261113T201612982633Z/` shares
  features, folds, treatments and support with the binary run. The stakeholder
  notebook now separates Method A (rating points) from Method B (combined-peer
  probability), each with explanation, results, sensitivity and diagnostics.
- Original raw notebook unchanged; earlier stakeholder edition archived. New
  exports include eight figures and hashes for both runs. Rating models assume
  equally spaced grades; they do not estimate each category probability.
- Seven statistical checks passed, including known-effect rating data and
  outcome-appropriate metrics. Binary predictions reproduce the saved earlier
  run to numerical tolerance. Full presentation notebook executed.
- Handoff: `conversations/2026-11-13-facet-uplift-rating.md`.

_2026-11-15, company profile and comp examples page._
- Added `v1/company_profiles_and_comp_examples.html`, a self-contained interactive review page with target profiles, selected comps grouped by Barbara's labels, category counts for the examples shown, and pair-level facet comparisons.
- Source data is the existing 45-target / 293-pair agent-ranking cohort; the page displays 13 selected examples. Counts are explicitly scoped to the curated examples, not the full cohort.
- No facet data, reviewer labels, model outputs, or ranking logic changed. No tests run; the artifact is static HTML with client-side selection controls.
- Handoff: `conversations/2026-11-15-company-profiles-comp-examples.md`.

_2026-11-13, stakeholder presentation of facet lift._
- New `v1/notebooks/facet_uplift_stakeholder.ipynb`; original technical notebook
  preserved byte-for-byte. Same pinned experiment, no refitting or pipeline edits.
- Six exported figures explain approach, 293-pair single-reviewer cohort,
  five-fold target validation, lift/support, threshold sensitivity and evidence
  imbalance. Technical diagnostics stay in the appendix; export manifest hashes
  the source CSVs. Notebook fully executed and figures visually inspected.
- Recommendations: investigate B3 services, end markets, customers and products
  with new labels/ablations; improve sparse agent evidence; scrutinize source and
  diagnostic disagreements. No causal or ranking-improvement claim.
- Details: `conversations/2026-11-13-facet-uplift-stakeholder.md`.

_2026-11-13, Kethan/Michael task: exploratory facet lift (option 1)._
- Added `v1/scripts/facet_uplift.py`, a saved-results notebook and `v1/FACET_UPLIFT.md`.
  Compares Sonnet-profile B3 per-facet blended similarity and cited agent facet
  ratings separately against Barbara's 293 reviewed pairs / 45 targets. No LLM,
  search or financial reads; matching/ranking defaults are unchanged.
- Five target-group outer folds, three inner folds for pseudo-effects, logistic
  response/propensity models and ridge effect models; one facet treatment at a
  time, using other facets as context. Primary contrasts and stricter sensitivity
  contrasts are fixed before fitting. Unknown is not a mismatch.
- Current preserved run: `outputs-local/v1/facet_uplift/20261113T190330202875Z/`.
  B3: all 11 primary analyses have five usable folds. Agent: five complete,
  products/services partial, four unsupported. All denominators/overlap and
  excluded-fold reasons are retained. Numerical effects are selected-cohort
  adjusted associations; fixed-prediction bootstrap ranges omit refit/selection
  uncertainty. These are not causal CATE, facet-importance truth or pipeline gains.
- Validation: five offline statistical checks passed (including grouped folds,
  unknown handling and known-effect synthetic data); notebook fully executed.
  Existing local Python 3.14 venv used; pytest was unavailable, so test functions
  were invoked directly. No dependency installation or full-suite run.
- Next: review supported effects and threshold sensitivity, collect independent
  reviewer labels, then test selected hypotheses with a frozen pipeline ablation.
  Handoff: `conversations/2026-11-13-facet-uplift.md`.

_2026-11-13 (`fiona/agent-ranking`), ranking in the agent loop (Fiona, task d, with Barbara).
- **`agent_loop.py --facet-scores`:** the agent also scores 11 general facets 0/25/50/75/100 with citations from both companies; no evidence = unknown, never 0.
- **New `v1/scripts/agent_ranking.py`:** Barbara's coverage C, observed similarity S and evidence points E (her v3.1 weights, read-only copy of her policy in `v1/scripts/policy/`); final order = agent grade, then S, then B3.
- **Results, 45 targets / 293 pairs vs Barbara's labels:** peer/non-peer pairs in the right order 88.6% (final), 81.6% (B3), 78.7% (E). E alone is worse than B3 because coverage is only ~60%. Industry facets did not help (few had evidence). Ordering chosen on labels only; EV/EBITDA kept for one final holdout check.
- **Tests:** 20 pass. Outputs: `outputs-local/v1/agent_loop/ranking_*`. Guide: `v1/AGENT_LOOP.md` (Ranking section).

Details: `conversations/2026-11-13-agent-ranking.md`._

_2026-11-05 (`v1-facet-eval`): round-2 business scope and facet-to-selector handoff._
- BBCP and BUKS now have source-checked current business groups and a company-level scoring instruction in `v1/GOLDEN_SET_ROUND2.md` and section 5 of `v1/notebooks/golden_set_showcase.ipynb`. Each target keeps one company ID and each pair gets one grade under the existing 0–2 rubric. A peer matching just one of BUKS's two material groups is adjacent (1); BBCP's newly acquired small power activity does not automatically demote a direct concrete-services peer. Reviewer scores remain blank. BBCP's July 2026 filing confirms the April Templant acquisition and its small nine-month contribution; Butler's FY2026 release reports 62% aerospace and 38% professional services. The saved sheet already contains both current business groups.
- `b3_facet_add_drop.py --export-variant` now writes any tested variant in the existing candidate-run format. The experimental `Sonnet + Fiona sub-sector` run covers all 373 training targets and selects 2,538 peers. `cosine_then_llm.py --b3 --candidates <run>` reads the same pairs and the corresponding Sonnet facets; a dry run produced all 373 prompts, with PCTY and WEN checked for Fiona's sub-sector. Selected pairs on the human-labeled targets exactly match the evaluation table. The existing default B3 run is unchanged.
- This handoff does not establish that the new variant improves screened-peer quality: no new LLM judgments were run in this environment, and the 67-pair second-round reviewer sheet remains unfilled. The available human-label result still favors the Haiku B3 baseline on two targets. Local targeted tests: 9 passed.

_2026-11-05 (`v1-facet-eval`): B3 facet add/drop for peer quality._
- The previous 36-combination evaluation branch was discarded. This run starts from `origin/main` at `a84a58f5` and preserves the team's files.
- `v1/scripts/b3_facet_add_drop.py` compares the saved Haiku B3, Sonnet general fills, 11 leave-one-facet-out variants for each fill, and five sector/industry additions plus their combined variant. It keeps the SIC2 split, B3 scoring, and mutual top-10 rule fixed; no valuation labels or API calls enter. The saved Haiku B3 list is reproduced exactly: 2,396 selected pairs for 373 training targets.
- On 32 human-majority pairs from WEN and PCTY, Haiku B3 selects 11/11 graded peers and 0 graded non-peers. Sonnet B3 selects 10/11 and 1 non-peer; no addition repairs this on those two targets. Fiona's sub-sector raises Sol-diagnostic pairwise accuracy from 0.836 to 0.845 on 1,982 labeled pairs across 156 holdout targets, with 10 more graded peers and 3 fewer non-peers selected. It leaves the human selected-peer counts unchanged. FF49 and SIC4 alone reduce recall in both label sets. The round-2 67-pair sheet is unfilled, so no default method is changed.
- Results: `outputs-local/v1/facet_add_drop/current/` (30-variant metrics, per-target metrics, paired deltas, selected peers, chart, source hashes). The existing `v1/notebooks/similarity_methods.ipynb` adds section 10 and its saved result table; no new notebook. Two new targeted tests pass. The full v1 suite reports 210 pass and one pre-existing pandas `NaN`-versus-`None` assertion failure in `test_split_and_candidates.py`.
_2026-11-05, Kethan's saved-result error analysis:
- New `v1/notebooks/error_analysis.ipynb`, `v1/scripts/error_analysis.py` and
  `v1/ERROR_ANALYSIS.md`. Offline comparison of historical human facet labels,
  both current profile fills, saved similarity alternatives, B3, matched
  Haiku/Sonnet screens/direct picks and one-shot/agent grades.
- Executed the offline report builder (no model calls or financial-table
  reads): `outputs-local/v1/error_analysis/20261105T191342914598Z/`.
  Report, detailed facet review, hashed provenance, derived CSVs and 258 case
  packets; 193 screening disagreements across the same 2,396 B3 pairs.
- The 480 facet labels cover 40 companies; only 41 exact-current Haiku text
  matches, 10 outside company size. DORM end markets and LUCK primary services
  retain exact-text human partial-error labels; source rechecks are needed.
  Current-fill accuracy is not inferred from different historical text.
- Pair evaluation has 32 majority labels across two targets; round 2 is still
  absent. B3 retains all 11 known direct/adjacent peers in that reviewed pool;
  screens lose several. This identifies selection-policy questions, not proven
  facet causes. The older 663-pair 0–3 study remains separate.
- User chose saved-results analysis first and manual LLM diagnosis later.
  No live agent calls are attached to Run All; manual instructions and cited
  case packets are supplied. Module/notebook syntax and diff whitespace were
  checked. No tests or notebook execution. Existing v0 notebook edit preserved.
- Next: user reviews concrete cases, verifies exact current claims, then uses
  manual agent hypotheses to propose controlled experiments. No facet values,
  selection rules or source snapshots changed (`company_list_v3`).
Details: `conversations/2026-11-05-saved-result-error-analysis.md`._

_2026-11-05 (`fiona/agent-loop`), agent loop for checking high-scoring target-comp pairs (Fiona, with Riya).
- **New `v1/scripts/agent_loop.py`:** for each B3 pair, an LLM grades the pair with the team's 0–2 rubric after up to 4 steps, each one action: search the rest of a company's saved website, search the web, or answer. A grade must cite shown lines from both companies. The target is treated as private (no investor-relations, SEC or market-data results); no figures, multiples, similarity or rank reach the model. Runs through the Claude Code CLI; web search through its WebSearch tool, or the `.env` search key.
- **New `v1/scripts/agent_loop_eval.py`:** agreement with the reviewers and with the one-shot Sol grades, the filter's effect on B3's lists, and valuation with 20+ targets. Guide: `v1/AGENT_LOOP.md`.
- **Results (Sonnet):** round-1 golden set, 31/32 exact agreement with the reviewers' majority (one-shot Sol 26/32 on the same pairs), no labelled non-peer graded as a peer. The 35 round-2 pairs are graded and wait for `round2_filled.csv`. The model looked something up on only 3 of 71 pairs.
- **Tests:** 10 pass (`v1/scripts/tests/test_agent_loop.py`). Outputs: `outputs-local/v1/agent_loop/`.
- **Update:** the facet context is now Sonnet's fills (Haiku's still describe businesses CSL, AFG and AZZ sold; Yifan's check). Rerun: round 1 unchanged at 31/32; round 2, 7 of 35 grades changed (AFG 5, BBCP 2). Current runs: `gold_sonnet_facets/`, `round2_targets_sonnet_facets/`.
- **Next:** score round 2; choose the threshold; run all 373 training targets for the valuation check.

Details: `conversations/2026-11-05-agent-loop.md`._

_2026-11-04 (evening), stronger model for the fills and the selectors (plan item 3, Matthew and Richard).
- **New `claude-cli` backend** (`v1/scripts/cli_models.py`): the fill scripts and both LLM selectors can run through the Claude Code CLI under a student's own subscription (`--backend claude-cli`, default Claude Sonnet 5.5), with no API key. No MCP servers, settings or CLAUDE.md are loaded (about 1k tokens of overhead per call instead of 300k); the instructions go in the system prompt so the cache covers them.
- **Three fills with Sonnet, all 533 companies:** the twelve general facets (`outputs-local/v1/facets_sonnet/`), Fiona's sector facets including the holdout (`sector_facets_sonnet/`), and **Barbara's SIC2 industry facets** (new `industry_facets.py` + `fill_industry_facets.py`, reading `v1/scripts/reference/sic2_industry_facet_dictionary.md`; `industry_facets_sonnet/`: 5,331 facet rows, 48% stated, 29% not applicable, 23% unknown). The Haiku fills in `facets/` are untouched.
- **Both selectors with Sonnet and with Haiku on identical inputs** (B3 lists, Haiku facets, prompt `2026-11-04a`; 373 targets each): `cosine_then_llm/20261104T074915Z_2026-11-04a_{sonnet,haiku}/`, `direct_llm/20261027T204930Z_2026-11-04a_{sonnet,haiku}/`.
- **Results** (`model_selection_eval.py` → `outputs-local/v1/model_selection/`): the fills agree on the leading category 73–92% of the time per facet (customer segment 92%, company size 73%). The screen gives the same verdict on 92% of 2,396 pairs; both models are strict (Haiku leaves 161 targets with no comp, Sonnet 106) and both drop the adjacent comps. The direct picks are where the model matters: Sonnet lists 4.9 comps per target (Haiku 2.8), and on the round 1 labels finds 4/4 WEN and 6/7 PCTY good comps (Haiku 1/4 and 4/7) with no labeled non-comp.
- **Not done:** the selectors still read the Haiku facets; B3 and the valuation have not been re-run on the Sonnet or industry facets. F9 is still filled (schema), dropped downstream.
- **Tests:** 209 pass. No API spend; CLI calls under a subscription.
- **Next:** re-run B3 + valuation on the Sonnet fills; score both models' direct picks on round 2.

Details: `conversations/2026-11-04-sonnet-model-selection.md`._

_2026-11-04, v1 baseline = B3, F9 out of the selector prompts, golden set round 2, `outputs-local/v1/` shared.
- **Decisions:**
  - B3 (method 1) is the v1 baseline, chosen on comp quality, not valuation.
  - Golden-set round 2 covers CSL, AFG, AZZ, BBCP and BUKS, plus WEN's 2 unscored pairs.
  - Reviewers are three neutral slots (A, B, C).
  - The multi-business rule is proposed ("whole company; one-business match at most 1") and left as a **stub for Eric**.
  - `outputs-local/v1/` is shared through git, with the same local-only exclusions as `comps*/`.
- **F9 prompt fix:** `cosine_then_llm.py` and `direct_llm.py` default to prompt `2026-11-04a` (no company size). Every replay or reader of saved answers pins `SAVED_PROMPT_VERSION = 2026-10-25a`: the holdout scripts, `facet_eval`, `peer_evaluation` and the notebooks.
  - **Checked byte for byte:** 533 descriptions, 533 with the sector summary, 373 saved verdicts and 373 saved direct picks are identical before and after.
  - **New check script:** `check_prompt_versions.py` (373/373 for each selector).
  - **Safer outputs:** new runs write to new folders, and `--tables-only` refuses to write an empty table.
  - **Guide:** `v1/PROMPT_VERSIONS.md`.
- **B3 for the selectors:** `method1_candidates.py` (run `20261104T074915Z`: 373 targets, 2,396 baseline pairs, identical to the notebook's B3 lists). `cosine_then_llm.py --b3` screens them; a dry run was checked.
- **`similarity_methods.ipynb`:** adds a BM25 boilerplate section (label IDF 0.12–1.07 vs a typical word's 1.3–3.8; B3 keeps 53–71% of the embedding's label premium; saturation curve; worked pair) and saves every method's ranking for the ten showcase targets. Current run `20261104T075557Z`; the results are unchanged.
- **Round 2:** `golden_set_showcase.ipynb` wrote the 67-pair blind sheet to `outputs-local/v1/golden_set_showcase/labels/round2_sheet.csv` (never overwritten). The reviewer guide is `v1/GOLDEN_SET_ROUND2.md`, with the team's six-reason rubric. The scoring cells were tested on made-up scores in a scratch folder; nothing from the test is saved.
- **Tests and cost:** 209 pass. No API calls.
- **Next:** Eric confirms the multi-business rule; send the sheet to the three reviewers; commit `round2_filled.csv`; re-run the notebook. Paid `--b3` selector run when funded.

Details: `conversations/2026-11-04-v1-baseline-prompt-round2.md`._

_2026-11-03, similarity methods (v1): new `v1/notebooks/similarity_methods.ipynb`, `v1/scripts/facet_weighting.py` and `v1/scripts/similarity_eval.py` (18 new tests; 200 pass).
- **Team decisions applied:** company size (F9) out of the similarity; "none" as missing; comps = mutual top 10, topped up to 3 (replaces z ≥ 2).
- **Reviewer rule:** majority grade as the main set (32 pairs), the 11 unanimous pairs as a strict check, unlabeled comps never counted as 0. Sol's grades are an alternative evaluation, not used for decisions.
- **Method 1:** a blend of embedding cosine and TF-IDF cosine (BM25 IDF) per facet, weighted per pair by information (summed IDF, saturated raw/(raw+K)).
- **Method 2 (FAME-inspired, no training):** facets as heads, a gate per target (information × sharpness), `;`-piece best-match scoring.

Results on 373 training targets:
- **On the reviewed comps,** every method finds all direct comps. Methods 1 and 2 also find all adjacent comps (PCTY 7/7, WEN 4/4), while v0 misses BBSI and BDL; both are recovered by the "none" fix. Methods 1 and 2 drop v0's non-comps (v0 lists 3/5 for PCTY and 7/16 for WEN; method 1 none, method 2 one), mostly through the mutual filter.
- **Precision@10 and robustness:** WEN goes from 0.30 to 1.0 and PCTY from 0.67 to 1.0. Barbara and Matthew agree on their own; Riya's broader grades don't separate the methods.
- **Sol (alternative check, 156 holdout targets):** the new lists keep 81–82% of Sol-direct comps (v0 84%) with a third of the non-comps.
- **Side effect:** the TF-IDF blend lifts Lamb Weston for WEN on shared words.
- **Charts and facet analysis:** the notebook now has charts of each method's list and of every reviewed comp's rank, plus method 2's facet weights and per-facet contributions. For WEN, revenue model does most of the separating (0.050 of a 0.171 gap) and gets the largest gate (14.0%). For PCTY, whose non-comps are other software firms, the separation is spread across facets.
- **Valuation doesn't move.** Median APE: v0 top 10 28.8%, method 1 30.0%, method 2 30.3%. Every interval against v0 includes 0, and with one-way top 10 the new methods score 29.7% and 30.2%.
- **Method 2 ≈ method 1.** The gate mostly follows information.

Other changes and state:
- **Rename:** the LLM selectors are now `cosine_then_llm.py` (was `judge_comps.py`) and `direct_llm.py` (was `suggest_comps.py`); "judge" now means the evaluators only.
- **F9 in the selector's prompt:** deferred to the next paid run (a version bump would hide saved verdicts from the readers that filter on the current version).
- **No API calls** were made; API spend is on hold until the method is settled or funded.
- **Data:** `company_list_v3`, facets `2026-10-25k`, split `20261027T204930Z`, run `outputs-local/v1/similarity_methods/20261104T052054Z` (earlier runs from the same session are in `history/`).

Next: reviewers score the 2 new WEN pairs (`labels_topup/topup_sheet.csv`), and the golden set gets more targets. Details: `conversations/2026-11-03-similarity-methods.md`._

_2026-11-03, README rewritten for non-technical readers: what the project does, the recipe in four plain steps, status and results, a folder map (v1 current, v0 the 2026-10-28 record), setup, rules, team contributions, next steps and terms. Pre-v0 sections, PR history and branch tables removed; `pre-v0/README.md` is linked for that history. Details: `conversations/2026-11-03-readme-rewrite.md`._

_2026-11-03, v1 = a working copy of v0, and a shared uv environment: `v1/` is v0 as left on 2026-10-28
(notebooks with their saved outputs, unedited apart from paths), with all code in `v1/scripts/` and outputs in
`outputs-local/v1/` (seeded from v0's `comps_pilot_targets/` plus universe, facets, fill tests, API checks and
embeddings by `v1/scripts/seed_from_v0.py`; v0's folders untouched). Reads of the size-stratified baseline still use
`outputs-local/comps/`. `pyproject.toml`, `uv.lock`, `.python-version` (3.12) at the root: `uv sync` gives every
machine the same environment; 182 tests pass under it, and a cloned notebook (golden set) runs under it.
AGENTS.md now points to v1. `main` was fast-forwarded to PR #23 first; Kethan's `kethan/wip` pipeline is set aside.
Label sheets: `outputs-local/v1/gold_labels/source/` (480 facet labels) and `outputs-local/v1/golden_set/labels/`
(three reviewers, 36 pairs). Search API keys (Serper, Tavily, Brave) are in `.env`. Not run: the RAG crawl, search
and verifier; Kethan's LLM-as-judge on the SIC2 baseline. Known when re-running on Windows: (a)
`graded_peer_selection.evaluate_saved` rejects saved grades because `core.autocrlf` changes the universe CSV's line
endings (content is the same); (b) `holdout_split_candidates.py` takes over 10 minutes (it re-reads the embedding
archive per pair); (c) the sector-facet holdout routes kept only result tables, not raw answers. Details:
`conversations/2026-11-03-v1-clone-and-uv.md`._

_2026-10-28, sector-facet holdout comparison (local branch): Fiona's frozen
`generic + all sector facets` configuration was filled for all 533 eligible
companies from saved website evidence using GPT-6.1 Sol. The fixed 373/160
SIC2 split and six existing peer-selection routes were reused; no peer rule,
0–2 rubric, or EV/EBITDA estimator changed. The new ranking has 2,470 z≥2
holdout pairs (general facets: 2,138). All 160 holdout targets completed
both LLM selection routes and source-cited grades; 2,315 pairs received a
numeric grade. In the main `v0/notebooks/comps_and_valuation.ipynb`, the new
six-row results sit beside the six saved general-facet rows. Cosine-only median
APE moves from 37.32% to 34.97% on all 160; the paired median change is
−1.94 percentage points (95% target-bootstrap interval −3.81 to +0.25).
Other routes have different coverage and no clear paired-median gain. The
PCTY/WEN reviewer-label pilot improves majority pairwise ranking accuracy
from 0.851 to 0.904 on 32 labeled pairs, but has only two targets. The
notebook validates, its code cells parse, and 33 targeted tests pass. Saved
inputs, raw calls and tables are in `outputs-local/comps_pilot_targets/sector_facets/`;
details: `conversations/2026-10-28-sector-facets-holdout.md`. Next: team review
the paired results and obtain independent holdout peer labels before adopting
the added facets as the default._

_2026-10-28, gold/holdout integration: Michael's 27 October SIC2 v0
candidate run was extended to all 160 holdout targets with the same 373-firm
training pool. The four routes processed 2,138 cosine→LLM candidate judgments
and 311 direct-LLM selections without invalid labels. On the 107 targets
covered by every route, median EV/EBITDA APE is cosine 36.83%, cosine→LLM
37.50%, direct LLM 37.79%, and LLM→cosine 37.93%; paired intervals do not
establish a winner. Removing F3 improves peer-label ranking on the two gold
targets but has threshold-dependent holdout effects. The source-backed split
improves its targeted source check, while tested downstream interventions do
not help consistently. Executed report and tables:
`v0/notebooks/gold_and_holdout_integration.ipynb` and
`outputs-local/comps_pilot_targets/holdout_completion/evaluation/`; details:
`conversations/2026-10-28-holdout-integration.md`._

_2026-10-28, reviewer and split refinement: three completed 36-pair
PCTY/WEN reviews score the four saved routes separately; only 11/36 pairs are
unanimous. A source-checked 40-company business grouping retains each current
activity once under its original company ID; 8 firms have multiple groups.
The targeted primary-source audit improves current/exited activity statuses
from 27/34 to 34/34 and exact group partitions from 7/9 to 9/9. In ten selected
development targets, adding split context changes 4/137 peer decisions and
raises median APE from 19.26% to 39.41% (coverage 7/10 both). In six firms
from the fixed holdout, it changes 1/72 decisions and raises median APE from
31.02% to 40.21% (coverage 4/6 to 5/6). The split is kept as source-linked
metadata; the tested prompt is not adopted as the v0 peer rule. Executed
notebook: `v0/notebooks/business_split_refinement_eval.ipynb`; details:
`conversations/2026-10-28-reviewer-and-split-refinement.md`._

_2026-10-27, holdout notebook built, not scored by this notebook (note added at merge: the fixed holdout was later scored by the team's 2026-10-28 holdout runs above, which use a different pipeline, and this notebook's own freeze is still unwritten): `v0/notebooks/holdout_test.ipynb` applies the baseline's rules to new targets (comps from the 373 training firms only, so a holdout multiple cannot reach an estimate). `MODE = "training"` is a reference run on the training firms (reproduces the baseline: no matching 31.9%, cosine top 10 weighted 28.8%, LLM good comps 30.5%); `MODE = "holdout"` needs `holdout/freeze.json` (settings plus one `PRIMARY_RULE`, written by the notebook), runs the frozen judge once through a printed `judge_comps.py` command, and refuses a second score under the same freeze. New `valuation.bootstrap` gives 95% intervals for each rule's error and its gain on no matching: on the 373 training targets no rule's gain interval excludes 0 (cosine top 10 weighted: +3.1 points, -1.5 to +5.5). The direct-LLM routes are not in the holdout notebook: `suggest_comps.py` has no target-set option. Holdout untouched; no freeze written; `PRIMARY_RULE` not chosen. 129 tests pass (1 new). Next: label the golden set, choose `PRIMARY_RULE` with the team, freeze, then score once. See `conversations/2026-10-27-holdout-notebook.md`._

_2026-10-27, golden set built, not labeled: `v0/notebooks/golden_set.ipynb` and
`v0/golden_set.py` pool every comp the four routes found for PCTY and WEN (36
pairs: 16 and 20), write a shuffled sheet with no rank, similarity, verdict or
multiple to `outputs-local/comps_pilot_targets/golden_set/labels/golden_set_labels.csv`,
and, once Michael has scored it (2 direct, 1 adjacent, blank = 0 with one of five
reasons), check it and print precision@10, direct hits@10 and NDCG@10 per route.
The notebook never overwrites the sheet and waits for every pair to be reviewed.
No API calls; data version `company_list_v3`, candidates run `20261027T204930Z`.
Tested with throwaway labels in a scratch folder (not the real sheet). 105 tests
pass (6 new). Next: label the sheet, re-run from section 3, then compare the
LLM judge's verdicts with the hand scores. See
`conversations/2026-10-27-golden-set-notebook.md`._

_2026-10-27, updated baseline (proposed): `v0/notebooks/comps_and_valuation.ipynb`
is now the updated baseline model. It uses the business-structure pilot's ten
targets as the showcase set (with the reason each was picked) and the split
stratified on SIC2 instead of company size, which is left free so it can be
tested. The previous baseline is kept in
`v0/notebooks/history/comps_and_valuation_size_stratified.ipynb`; earlier notes
below that name `comps_and_valuation.ipynb` describe it. Judge and direct picks
were re-run on the new split (Haiku 5.5, prompt 2026-10-25a, 373/373) and the
notebook executed with no errors. Training-target median absolute % error: 31.9%
no matching, cosine 28.8-32.1%, LLM routes 30.5-30.6%, same SIC 35.1-36.7%, so
the routes are still bunched. New sections: 7 (per-facet separation and lift,
heatmaps; company size has AUC 0.49 and lift 0.01; a shared "none" inflates the products and services facets), 8 (size is not a useful comp
filter) and 9 (choosing the two golden-set targets; current pick PCTY and WEN).
Outputs are in `outputs-local/comps_pilot_targets/` (README there), not
`comps/`, because the judge and suggest scripts default to the latest candidates
run in `comps/`; `suggest_comps.py` now finds the split beside the candidates
run. `.gitignore` now shares every `outputs-local/comps*/` folder by default (logs, dry-run prompts, `*_history`, raw Codex output and a `history/` of reruns stay local); the rest of `outputs-local/` stays local because the repository is public. A facet that does not apply is embedded as "none" (exact 1.00 match): the stopgap and the source fix are written up at the end of the notebook, not applied.
99 tests pass. `company_list_v3` remains the source snapshot; `comps/` is
unchanged. Holdout untouched. Size is not balanced between training and holdout
under SIC2. Next: decide how to treat "not applicable" facets (notebook section 10), build the golden set for PCTY and WEN and decide with the team
whether this split replaces the previous baseline's. See
`conversations/2026-10-27-updated-baseline-sic2-split.md` and `v0/README.md`._

## Downstream LLM peer evaluation — 2026-10-27

- Integrated with updated main at `e2bf5a2e`: kept its SIC2 baseline and all
  existing notebook cells; appended the evaluator handoff as section 11.
  Evaluator split lookup follows the candidate stage's output root so a new
  handoff can use `comps_pilot_targets/`. Defaults and the completed 663-pair
  results still refer to the original size-stratified baseline, not SIC2.
  Peer-evaluation raw runs and local analysis remain ignored by Git.
- Notebook section 7 now analyzes a saved run without model calls: coverage
  and pass metrics, grade/outcome and fit-dimension charts, target coverage,
  illustrative pairs and evidence/validation issues. Default analysis input:
  completed local run `20261027T190213461887Z` (663 pairs, 615 numeric grades,
  139 score-3 peers, 44 insufficient-evidence answers, 4 invalid answers).
  Derived outputs go to `analysis/`, with replaced versions archived.
  Added matplotlib to judge requirements. New cells have not been executed;
  no tests or model calls were run for this change. Next: user runs section 7.
- New notebook: `v0/notebooks/peer_evaluation.ipynb`; logic in
  `v0/peer_evaluation.py`, CLI transport in `v0/cli_models.py`, setup in
  `v0/PEER_EVALUATION.md` and `v0/requirements-judge.txt`.
- It evaluates the final accepted outputs of cosine → LLM, using the user's
  selected 0–3 business-fit rubric, with null for insufficient evidence.
  It matches the current z cutoff, selection prompt version, completed
  upstream target decisions and training-only peer pool.
- The evaluator sees company names/websites and saved cleaned source passages,
  not upstream facets, reasons, scores, ranks, SIC or financials. Citation labels
  resolve to actual text/URLs/dates. This is an automated evaluation aid, not
  independent human labels or measured accuracy.
- Codex CLI is the default; Claude Code CLI is selected with `claude-cli`.
  Each pair has a separate structured call, raw logs and checked response.
  Matching successful calls resume; replaced files are archived.
  Notebook setup now exposes optional executable overrides and prints the
  resolved CLI before live preparation. Codex also detects the macOS desktop
  app's bundled executable when the VS Code kernel PATH lacks `codex`.
  Both providers retain direct subprocess calls and their normal CLI login.
- The matching notebook now ends with a frozen judgment snapshot and handoff
  export for the evaluator. Its existing cells, results and valuation logic
  are unchanged. Per the latest user request, the evaluator now uses all
  training targets, no pair sampling limit and `RUN_JUDGE=True`. `RUN_DIR=None`
  starts a new manual run; a prior output directory can be supplied to resume.
- Validation: Python modules and notebook code cells parsed successfully;
  `git diff --check` passed. No automated tests, model calls, embedding runs or
  embedding runs were performed. Subsequently installed the judge requirements
  in the project `.venv` through VS Code's terminal. Full preparation succeeded:
  373 targets, 663 accepted pairs across 277 targets, zero missing upstream
  verdicts. Despite stale VS Code UI observations, the terminal launch took
  effect and a partial live batch ran. On the user's clarification to update
  code only, its runner and inference subprocess were stopped and process
  exit verified. Partial outputs remain in
  `outputs-local/comps/peer_evaluation/training_20261027`; they are not a
  completed full-training evaluation. Citation parsing now accepts displayed
  bracketed labels while still resolving only exact supplied passage IDs.
- Source data remains `company_list_v3`; saved input captures were not changed.
  Next: the user will manually Run All in VS Code, then calibrate against
  independent human scores. Changes are local on main; no commit or push.
  Handoff: `conversations/2026-10-27-llm-peer-evaluation.md`.

_2026-10-27, business-structure pilot:
`v0/business_split.py` and executed
`v0/notebooks/business_structure_eval.ipynb` are the two analytical files.
The method keeps one company ID, separates broad current businesses using
company-source evidence, groups related products, and removes only documented
completed exits. A thin page cannot silently delete a business. It classified
all 40 development companies: 33 one-business, 7 multi-business; 8 carry
source-gap flags. Ten deliberately chosen source challenges matched their
expected direction, but they are not independent accuracy labels. The old F10
Sheet concerns older Haiku descriptions and is not split ground truth.
The downstream paired v0 test changed 10 of 142 peer decisions. Matched-peer
coverage fell from 7 to 4 of 10 targets; median absolute percentage error with
the existing no-matching fallback was 29.21% for the original judge and 32.10%
with full split context. The new scope is therefore an audit aid, not a
validated replacement for v0 peer selection. `company_list_v3` remains the
source snapshot; the v0 533-company inputs and notebook were not edited.
Next: independent split/peer labels and a held-out test before changing the
valuation rule. Details and saved-output paths:
`conversations/2026-10-27-business-structure-review.md`._

_2026-10-24: repo reorganized. The comps recipe (v0) is in v0/; earlier
work (matching, growth signals, the ten-company pilot, scraps) moved into
pre-v0/, see pre-v0/README.md and conversations/2026-10-24-pre-v0-reorg.md._

_2026-10-24, later: v0 steps 1-3 built (universe, EV/EBITDA 3-30, twelve
facets F1-F12 filled by the LLM from its own knowledge, one profile per
business); fill test 99.7-100%. AGENTS.md trimmed to working habits; the
method lives here and in v0/README.md. See
conversations/2026-10-24-v0-steps-1-3.md._

_2026-10-25: training/holdout split (373/160, stratified on company size
F9, seed 2026, ten showcase targets in training) and recipe step 4
(candidate comps by per-facet embedding similarity, top 10 or z ≥ 2,
training pool only) built in `v0/notebooks/comps_and_valuation.ipynb`.
Model decided: prompts plus weights fit on training pairs. Steps 5-7 open.
See conversations/2026-10-25-split-and-candidates.md._

_2026-10-27: recipe steps 5-6 and the facet add/drop review started on
branch `fiona/sector-submodels`: SIC → FF49 → sector groups
(`v0/sectors.py`), sector-specific facets from Barbara's framework plus a
sub-sector facet (`v0/sector_facets.py`, filled by
`v0/fill_sector_facets.py`), and `v0/facet_eval.py`, which scores facet
variants and sector sub-models against the golden set and the judge. Run
on the judge labels of both baselines (updated baseline: generic 0.899,
+SIC4 sub-sector 0.911, minus F3 0.911, minus F8 0.906, +FF49 0.895,
sector sub-model 0.78). Sector-specific facets are evidence-first (website
pages, cited) and not filled yet (no API key). See v0/README.md and
conversations/2026-10-27-sector-submodels.md._

_2026-10-25, merge with main: the teammates' work merged into main on
2026-10-19/20 (PRs #5-#7: the integrated company workflow in `pipeline/`,
`valuation/`, the team memo and growth-signal updates) moved into pre-v0/
with the rest, at Michael's request; its two sections from main follow,
with paths updated. See conversations/2026-10-25-split-and-candidates.md._

## Team research memo (2026-10-20)

PR #6's integrated workflow is on main. A four-page memo now consolidates the
team's evidence under research question, data/assumptions, approach/rationale,
results/interpretation and limitations/next test. Individual contributions and
implementation records are in a linked appendix. The same material opens
`pre-v0/notebooks/team_company_workflow.ipynb`; its technical workflow follows unchanged.

The memo distinguishes the original 535-company matching study from the
538-company integrated evidence universe and the ten development targets.
The default integrated estimate covers 2/10 targets; its 53.6% median APE is
compared only with baselines on those same two cases. No new private-company
accuracy, independent peer review or growth forecast is claimed.

Validation of this revision is editorial: all 17 code cells, saved outputs,
embedded inputs and eight figures match the previously executed notebook.
See `pre-v0/reports/team_company_workflow/VALIDATION.json` and
`conversations/2026-10-20-team-research-memo.md`.

## Integrated 19-company experiment (2026-10-19)

New entry point: `pre-v0/notebooks/integrated_company_analysis.ipynb`; summary and
review queues: `pre-v0/reports/integrated_company_analysis/`. It combines the two
ten-company lists (PCTY overlaps), current team matching families, earlier
representation/activity alternatives, financial reranking and growth extraction.
The original ten-company notebook remains unchanged.

Validation: 33 code cells, zero errors, five figures; 14 new regression tests,
96 main website/growth tests and 169 recall tests passed. Independent relevance
labels, dated valuation definitions and historical growth panels are still
missing; lower development error is not evidence of approved business matches.
See `conversations/2026-10-19-integrated-company-analysis.md` for exact scope,
data version and next steps. Baseline code is unchanged; recall is pinned
separately rather than merged.

_Last updated before that: 2026-10-19 (`michael/wip` merged with main: see
conversations/2026-10-19-merge-main.md. Matching: three methods and an
evaluation notebook; methodology in pre-v0/matching/README.md; history in
conversations/2026-10-19-method2-mutual-knn.md. Methodology rules updated
after Aziz's reply on 10-Ks and financial inputs; growth-signal recall: see
conversations/2026-10-19-growth-signals.md)_

## Data

- Required snapshot: `company_list_v3` (see data_manifest.json). 560 US
  public companies, used as stand-ins for private targets.
- v3 = raw list + SIC zero-padding fix + website fixes (IR hosts → main
  domain; Smith Douglas website supplied). Built by src/prepare_company_list.py.
  BrightView Holdings was SIC 700 → 0700, Agricultural Services (it had been
  grouped with hotels under SIC 70). Only row affected. See docs/data_issues.md.
- Snapshot CSVs are CRLF and stored byte-for-byte (.gitattributes `-text`),
  so the manifest checksums match on every OS. Before 2026-10-18 (commit
  3a50a32) git stored them as LF and non-Windows checkouts failed the
  checksum check; anyone who cloned earlier should pull, then run
  `git checkout -- data-local/snapshots`.
- Data maintainer distributes snapshots outside GitHub: _TBD (name)_.

## Agreed methodology

- Aziz's rule (updated 2026-10-19 after his reply to Haoyan): the **private
  target** side is name + website, plus three figures we may assume are
  known: LTM revenue, LTM EBITDA, and debt. The **public comp** side may use
  10-Ks and other public detail (business description, segments, detailed
  financials, founding year, operating locations, etc.) as similarity
  inputs. Aziz's priority: comps must be in the same business as the target
  (public vet hospitals for a private vet hospital, not human clinics);
  scale similarity is secondary. Investor pages and stock data are still
  not used for the target.
- All collection is programmatic; nothing written by hand.
- v0 facets (decided 2026-10-24): the LLM fills all twelve facets from what
  it knows about the company, given its name and website. Each facet records
  its source ("model knowledge", or "website" with quotes and page URLs);
  "unknown" is a last resort. This replaces the earlier "unknown, never
  guessed; every fact cites a URL" rule for facets. The saved website pages
  only fill gaps: every company is first filled from what the model knows
  (name and website only); a company left with an unknown facet then gets a
  second call with its saved pages, and only the unknown facets are taken
  from it, so page text never replaces what the model knew. A company with
  unrelated businesses gets one profile per business.
- Financial fields: the target's LTM revenue, LTM EBITDA and debt (and
  derived margin, debt/revenue) may be compared with the comps' figures to
  favor similar-scale comps. EV/EBITDA is the valuation output and is never a
  matching input. Financials still live in separate columns or tables keyed
  by IQ_COMPANY_ID, not mixed into text inputs.
- Non-financial information only: the scrape's filters remove financial and
  size figures, tickers and public-company language from the text, and log
  every removal with its reason.
- Raw scrapes, intermediate text, model prompts/responses, and processed
  tables are all kept.
- robots.txt: honored. One that answers 401/403 counts as no restrictions
  (RFC 9309), decided 2026-10-18.

## Matching methodology (working approach)

On branch `michael/wip`, not yet reviewed by the team. Full write-up:
pre-v0/matching/README.md, "Methodology".

- Every public company takes a turn as the private target: comps are found
  among the other 534 from website text only, the estimate is the comps'
  median EV/EBITDA, and the actual multiple is the answer key.
- Benchmark: no matching (the median of all other companies). Measures:
  median absolute % error and Spearman(estimate, actual); differences from
  method 1 by paired bootstrap; methods also compared at equal comp counts
  (3-10) and on ten chosen targets.
- Settings are fixed before scoring, on the shape of the comp sets, never
  tuned on valuation error. SIC codes are a check only.
- Stricter than the current rules: the methods were built under the
  original name + website rule, so they use website text only on both
  sides. Since 2026-10-19 the target's LTM revenue, LTM EBITDA and debt may
  be compared for scale, and comps' 10-K detail may be used. Neither is in
  the methods yet. EV/EBITDA is still only the answer key.

## Status

| part | status | where |
|---|---|---|
| Comps recipe (v0) | **Steps 1-3 built and run (533/533 at version k). Split and step 4 candidates built 2026-10-25** (`v0/split.py`, `v0/candidates.py`, `v0/notebooks/comps_and_valuation.ipynb`; 89 tests). Earlier notes on steps 1-3: Universe = the 560 list (all US, 43 SIC2 codes); 27 dropped outside EV/EBITDA 3-30, 533 left. Twelve facets F1-F12, filled by an LLM from model knowledge (name + website): Claude Haiku 5.5 through the Anthropic API from 2026-10-24 (`fill_facets.py --backend claude`, the default; Codex CLI still a backend), not run yet, needs an API key; one profile per business, prompt version 2026-10-24i (the model describes only companies it knows: `knows_company`, and a company it doesn't know is all unknown in the first pass and goes to the pages; checked with made-up companies, which came back invented from their names at version h and all unknown at i, while Paylocity is still filled; one-line JSON; details of about twenty words, lists of up to five; company size a category with no text: small, mid-sized, large, among the largest; no source asked without pages; page lines labeled and cited by label; page lines with figures left out and every prompt checked for figures: 0 of 533). Fill test at version i done 2026-10-24 (`fill_test/knowledge_only_i_haiku`, 31 companies, $0.041 for both passes): 29 known and filled in the first pass (AMETEK's primary services from the pages), Cardinal Infrastructure and Englewood Lab unknown to the model and filled from their pages (Englewood after a rescrape: its first scrape had saved the browser's certificate-error screen), so 100% of 456 facets; 5 companies split (Albemarle 3, St. Joe 3, AZZ, Con Ed, SBC Medical 2); on the any-of category facets Haiku lists fewer categories than Codex f but shares at least one for 95-100% of companies. API key in `.env`; API checks in `v0/check_claude_api.py`. Fill test: 31 companies picked + random, 21 done before the Codex usage limit (100% filled at version f; 99.7% on 30 at version e); the 12 hard picks also once with the saved pages (99.3%, version e). Category facets move between runs: versions e and f (same default model) agree on revenue model for 62% of companies, distribution channels 86%. Notebook `v0/notebooks/comp_universe_and_facets.ipynb`; fill runs (model, tokens, fill %) and the fill test in `v0/notebooks/facet_fill_runs.ipynb`. First Luna run (2026-10-24) hit the usage limit on its first calls; nothing filled. Two passes: model knowledge for every company, then saved pages only for facets left unknown (run again when a company's pages change); instructions and schema cached (about $0.001 per company). 58 tests. Details and decisions in v0/README.md. | v0/, outputs-local/comps/ |
| Website scrape | **Done for all 560** (3 pages per site, re-parsed 2026-10-18; Englewood Lab rescraped 2026-10-24): 533 ok, 14 thin, 4 investor_site, 4 robots_disallowed, 4 http_403, 1 blocked. The browser's certificate-error screen counts as a failed load (next address tried), and a homepage in another language switches to its /en/ copy. 33 tests. | website_scrape/, outputs-local/website_scrape/ |
| Growth signals | **On main: first collector + rule extractor** (2026-10-18), 5-company pilot, 70 tests. **Improved rules are on branch `growth-signals-recall`, not yet merged:** recall widening, sentence-boundary fix, one event per article, other-company actor check, five new event types; 211 tests; about 58-61% precision / 43% recall on unseen companies. See conversations/2026-10-19-growth-signals.md. | pre-v0/growth_signals/ |
| Matching method | **Three methods and an evaluation, on branch `michael/wip`.** `pre-v0/matching/matching_methods.ipynb`: website text → `all-mpnet-base-v2` embeddings (535 matchable, 25 excluded) → comps by method 1 (embedding similarity, cosine z ≥ 2 / 2.5), method 2 (mutual kNN, k = 10 / 20; then UMAP + HDBSCAN clusters), or method 3 (agglomerative tree, complete / ward linkage) → estimate = comps' median EV/EBITDA (financials read only there). Each method is shown on PCTY and then values every company from its own comps. `pre-v0/matching/matching_evaluation.ipynb` (runs the methods notebook first): every method at 3-10 comps, and ten targets (PCTY, BV, ROAD, FIX, BRO, ADUS, LOPE, ODFL, WING, DXPE). **Results:** median absolute error ≈ 35% for every method, the same as no matching (34.6%); method 1 ranks companies best (Spearman 0.31 vs 0.21-0.24 for the others and 0.22-0.24 for SIC peer groups); at equal comp counts no method beats method 1; targets with clear peers get them (ROAD, BRO, LOPE, ADUS), finer distinctions fail (truckload types, contractors vs HVAC makers, distributors), BV gets comps though it has no real peer, and right peers still miss by 29-43%. Latest runs `20261019T080322Z` (methods) and `20261019T080416Z` (evaluation). `umap-learn` and `hdbscan` 0.8.44 are installed in the kernel's Python 3.14. | pre-v0/matching/, outputs-local/matching/ |
| Results across targets, sanity check, definitions / limitations | **Started:** valuation error for all 535 matchable companies, every method at 3-10 comps, and ten targets (`pre-v0/matching/matching_evaluation.ipynb`). Human check of comps against source pages, and definitions / limitations, not started. | pre-v0/matching/ |
| Ten-company research pilot | **Frozen ten-company research comparison available.** Independent human review and financial alignment remain pending; not integrated into the main matching workflow. | pre-v0/reports/whole_company_pilot/, pre-v0/notebooks/whole_company_pilot.ipynb |
| Integrated team workflow | **On main 2026-10-19/20 (PRs #5-#7), moved to pre-v0/ 2026-10-25.** Staged company workflow, integrated 19-company experiment and four-page team memo; see the sections above. | pre-v0/pipeline/, pre-v0/valuation/, pre-v0/notebooks/team_company_workflow.ipynb, pre-v0/reports/team_company_workflow/ |
| Earlier attempts | Set aside 2026-10-18, kept runnable for reference: Codex profiles (219/560 done), first matching pass, first collection script. | pre-v0/scraps/, outputs-local/scraps/ |

## Ten-company pilot contribution (2026-10-19)

- Uses the approved `company_list_v3` snapshot and archived website text. All ten targets are development cases; comparisons use a fixed 183-company candidate pool, partly selected by constituent retrievers.
- Includes 31 ranking variants, 279 compatible peer-count/aggregation configurations, four direct valuation configurations, citations, company-level results and human-review forms. The notebook is the independent experiment entry point; source modules are exposed in `pre-v0/experiments/whole_company_pilot/`.
- Default replay recomputes analysis from saved model outputs; full inference is an explicit separate workflow. Publication wording is normalized; numerical results and model logic are unchanged.
- Michael's newer `michael/wip` matching notebook uses a different eligible universe and z-threshold selection. This pilot does not establish superiority over that version. Growth diagnostics cover pinned `41aa007`, not `growth-signals-recall` schema v2, and do not validate a growth forecast.
- Validation and next actions: [handoff](conversations/2026-10-19-whole-company-pilot.md). The report distinguishes financial-only controls from approved business peers and automated source-based review from independent human judgments.

## Open questions

- Websites needed for 4 companies whose main domain redirects to an
  investor-relations site (docs/data_issues.md #3): Avista, Black Hills,
  Simpson Manufacturing, IAC.
- Who is the data maintainer, and where are snapshots stored (university /
  sponsor storage)?
- Size as a matching feature: answered 2026-10-19 for revenue, EBITDA and
  debt (allowed, secondary to same-business match). Headcount is still
  filtered out of the website text; undecided.
- Date of the multiples in the company list (needed to judge how stale the
  website text is relative to them). The recipe asks for year-end-2025
  financials; v0 uses the list's multiples as given until this is answered.
- Who pays for the API calls, and on whose Anthropic Console account (about
  $0.30 for all 533 with Claude Haiku 5.5, a few dollars with retries and
  tests). Decided 2026-10-24 to use Haiku 5.5 because the Codex usage
  window allowed only ~200 calls; the notes below are the background.
- Codex quota: about 200 facet calls fit in one ChatGPT account's usage window
  on 2026-10-24, so the 533-company fill needs a cheaper model, shorter
  answers, batching, several accounts, or an API. Measured per call (version
  f, name + website): ~17-18k input tokens, of which ~15k is Codex's own
  scaffolding (cached when calls run back to back), ~900 output, ~70
  reasoning. Output is most of the cost, so lower effort or more workers
  barely help. Version g shortens the answer; GPT-6 Luna (`--model
  gpt-6-luna`) costs ~1/20 of GPT-6.1 Sol per token on OpenAI's Codex rate
  card. Whether Luna's facets are good enough is untested (see the handoff
  2026-10-24-short-answers.md).
- Whether financial columns may stay in files like Riya's
  `company_list_for_interns.csv`: decide when training the forecasting model.
  For now financials are kept, but always in separate columns or tables from
  matching inputs.

## Next steps

v0 (current):

1. Full run at version k (2026-10-25): one profile per company, no
   business splits (`facets.SPLIT_BUSINESSES = False`; decided 2026-10-25,
   splitting left for the group to pick up, see v0/README.md "One profile
   per company"). **Done 2026-10-25** in `facets/` (log
   `facets/logs/fill_20261025T045332Z.log`): 533 companies, 533 profiles,
   6,389 of 6,396 facets filled (7 unknown on 6 companies the model didn't
   know); 19 companies filled from their pages; 330 cited page lines, all
   found; 1 flag (website_without_quote); 13 divestiture flags. $0.552 for
   552 calls, median 8.8 s. Version j (with splits, 599 profiles) is in
   `profiles_history/`. Known limit: out-of-date facts (American
   Financial's annuities, AZZ's electrical products, Carlisle's brake
   components) are only caught where the pages mention the sale; RAG is a
   possible later step. Next: the manual review, then recipe step 4.
2. Split and step 4: **built 2026-10-25** (`comps_and_valuation.ipynb`,
   split run `split/20261025T061905Z`, candidates
   `candidates/20261025T061905Z`). 373 training / 160 holdout; size shares
   equal, numeric SMDs 0.00-0.13 (debt/revenue 0.126), but SIC divisions
   differ by up to 5.5 points (construction 5.1% vs 1.2%, manufacturing
   33% vs 39%), because only size is stratified. Candidates for the 373
   training targets from the training pool: median 14 per target at
   z ≥ 2 (none with fewer than 3), 47% of top-10 share the target's SIC2
   (7% at random). Open: (a) stratify on size × SIC division too? (b) the
   training-only pool takes real peers out of development (ADUS loses
   AVAH, CHE, NHC, BKD; DXPE loses MSM, DSGR; BRO loses AJG, RYAN; WEN
   loses TXRH); (c) D2, what the facet weights are fit to.
3. Notebook restructured 2026-10-25 (later): a target's **profile** is
   its collection of comps; facets are **business-model
   characteristics**. Recipe steps 5-6 are covered by step 4 (profile =
   candidates, score = cosine). Added step: an LLM hones each target's
   candidates (prompts and fitted weights developed on training; not
   built). Last step built for cosine comps and no matching, on the 373
   training targets (`valuation/20261025T065131Z`): no matching 32.7%
   median abs error; cosine rules 30.6-32.4%, Spearman 0.32-0.39, closer
   than no matching for 52-56%. The LLM step has to beat these. Fall-off
   plots per showcase target; embedding model now loads from the local
   cache (no HF Hub warning). 93 tests.
4. Step 6 built and run 2026-10-25 (`v0/judge_comps.py`, prompt
   2026-10-25a, Claude Haiku 5.5, ~$0.57): every z ≥ 2 candidate of the
   373 training targets marked good (1) or bad (0) with a reason; 663 of
   5,293 pairs good, 96 targets with none. Notebook section 3 removed
   (steps 5-6 text moved into section 2); section 3 is now the LLM step,
   section 4 the evaluation. On the 277 targets with a good comp: LLM
   31.1% median abs error, cosine z ≥ 2 31.1%, cosine z ≥ 2.5 30.2%, no
   matching 31.9%. The LLM's choice doesn't lower the error yet. 97 tests.
5. Comps without embeddings, tested 2026-10-25 (`v0/suggest_comps.py`,
   notebook section 4; evaluation is now section 5): the LLM picks up to
   ten comps from the whole training pool (cached ~99k-token list, ~$0.55
   for 373); median 3 per target, 32 with none; 89% of its picks are
   cosine z ≥ 2 candidates anyway. On the 277 targets both LLM rules
   cover: LLM direct 30.8%, LLM good comps 31.1%, cosine z ≥ 2.5 30.2%,
   no matching 31.9%, same-SIC peers 33.1-34.4%. All comp rules within
   ~30-33%, as in pre-v0. 99 tests.
6. Next (open): what to do for a target with no good comp (fall back to
   cosine, or report "no estimate"); weights fit on training pairs; then
   the evals notebook (manual review from `judgments.csv`, rubric).
7. Evals (separate notebook, later): manual review of 100-200 target-comp
   pairs with a rubric of at most 4 levels.

pre-v0 matching (reference):

1. Picking peers doesn't look like the bottleneck: no comp rule beats method 1,
   even at equal comp counts, and right peers still give large errors. Next:
   change the estimate (shrink the comps' median toward the all-company
   median; weight comps by similarity) and try a "no good match" rule from
   absolute similarity (BV). Judge with `versus()` (bootstrap vs method 1)
   and the ten targets, settings fixed before scoring.
2. Under the updated rules: use scale (target LTM revenue, EBITDA, debt
   against the comps') as a secondary filter or weight after the
   same-business match, and consider 10-K business descriptions on the
   comp side. Fix settings before scoring, as above.
3. Results obtained, and how they are checked (peer labels for more targets
   than PCTY, written before running them).
4. Human sanity check of the top comps against their source pages.
5. Definitions and limitations.
6. Supply websites for the 4 IR-only companies (or accept "unknown").


## Integrated company workflow — 19 October 2026

Entry point: [notebook](notebooks/team_company_workflow.ipynb),
[module guide](pipeline/TEAM_WORKFLOW.md), and
[results](reports/team_company_workflow/README.md).
The workflow integrates the existing website and matching work with
`growth-signals-recall` at `793cf63`; the source snapshot remains unchanged.
It adds interchangeable stages, mandatory business review, explicit private-target
financial inputs, progressive peer search, EBITDA measurement and evaluation.

The 538-company evidence bundle supports a ten-target development comparison:
672 configurations and 6,720 target/configuration rows. The default fixed-budget
route estimates only 2/10 targets. The separate progressive PCTY run reviews 50
of 537 ranked candidates and accepts three; 487 remain unreviewed. Independent
human labels, aligned financial periods and private-company validation remain
outstanding. Growth extraction is evaluated; a growth forecast is not validated.

Validation: 294 tests passed; standalone cached replay completed 17 code cells,
zero errors and eight figures, reproducing all reference configuration outputs.
See [handoff](conversations/2026-10-19-hosted-team-workflow.md) for scope and next work.

## v0 fourth baseline — 27 October 2026

Section 5 of `v0/notebooks/comps_and_valuation.ipynb` adds LLM then cosine:
the existing direct LLM selections are reranked and weighted by the saved
cosine scores. The original valuation remains Section 6 (recipe Step 7), with
unchanged evaluation measures. On the 373 development targets, this route
covers 341 and has 32.69% median absolute percentage error; on the common
277-target cohort it has 30.57%. The original 14 evaluation rows reproduce
exactly. Source snapshot: `company_list_v3`; saved source run:
`20261025T080854Z`. Holdout and human evaluation remain open. See
`conversations/2026-10-27-v0-fourth-baseline.md`.

## Reviewer labels and business grouping — 28 October 2026

The local [evaluation notebook](v0/notebooks/business_split_refinement_eval.ipynb)
compares the four saved v0 routes against Riya, Barbara, and Matthew's 36
PCTY/WEN labels separately. Only 11 pairs received the same score from all
three. The source-corrected grouping retains one company ID and assigns every
current activity once; 8 of 40 firms have multiple groups. The targeted
primary-source check scores 34/34 activity statuses and 9/9 exact partitions,
versus 27/34 and 7/9 in the saved decisions. Development median APE changes
from 19.26% to 39.41% with split context; fixed-holdout median APE changes
from 31.02% to 40.21%. The context prompt is not adopted as the v0 default.
Details and reproduction steps:
`conversations/2026-10-28-reviewer-and-split-refinement.md`.

## v1 teammate integration audit — 10 November 2026

The local `research/v1-integration` extension remains unpushed. The main
`v1/notebooks/comps_and_valuation.ipynb` preserves the team's first 65 cells
exactly. Its 41 added cells include 21 executed code cells, seven plots and 73
table outputs, with no execution errors. The matrix indexes 466 valuation and
related configurations plus 432 historical-label peer comparisons (898 rows);
the manifest hashes 2,746 exact input, code and output files.
`integration_validate.py` passes its coverage and run-integrity checks.

- Michael's v1 baseline and four peer-selection routes are retained. Eleven
  additional GPT facet conditions run all six saved valuation rows on the
  same 160 public-as-private targets, for 14 conditions and 84 route rows.
  The new conditions isolate FF49, SIC4, Fiona sub-sector and categories,
  Barbara SIC2 fields, their combined retrieval, five leave-one-out
  retrievals, and full versus general LLM context. Direct answers are reused
  only after exact model, prompt and schema fingerprint checks.
- Matthew and Richard's saved same-input Haiku/Sonnet selector comparison,
  Fiona's sector work and merged agent loop, Barbara's SIC2 dictionary and
  293 graded pairs, Yiming's dated exits and scope sensitivity, Yifan's
  Orbis-aligned fields and tier-R retrieval, Kethan's error diagnosis, and
  Riya's merged 0–2 rubric/agent results are displayed or evaluated in the
  main notebook. Barbara's 38,788-company catalog remains a retrieval-only
  extension; its full pool lacks aligned public multiples for valuation.
- Xiaozhe's three event extractors now produce 30 ten-company feature rows.
  The team's SEC collector supplies annual revenue for 515 of 560 snapshot
  firms. The dated outcome builder yields a 2022 cutoff label for 496, of
  which 472 are v1 eligible; 471/468/460 eligible firms have 1/2/3-year
  revenue outcomes. October 2026 event pages cannot predict fiscal
  2023–2025 outcomes without look-ahead, so no growth forecast is claimed.

On the fixed 160-target development cohort, the GPT general B3 route has
33.28% median absolute percentage error. Adding all specialized fields to
retrieval gives 35.74%; Fiona categories alone gives 33.17%. None of 120
paired route contrasts has a bootstrap 95% interval excluding zero. This
does not establish that any facet addition improves valuation. The 293
Barbara labels are one reviewer's development judgments, not consensus
gold; the 160 targets were used during development and are not an
independent final holdout. Actual private-company outcomes, a historical
event-feature panel aligned to revenue labels, and full valuation labels for
Barbara's expanded catalog are unavailable. The study indexes executed
combinations; it does not claim a full Cartesian product of all facets,
retrievers, selectors and financial factor sets. Unmerged `riya/wip` is
excluded as requested. Previous result versions are preserved under
`outputs-local/v1/integration/history/2026-11-10-before-facet-growth-extension/`.

The 10 November golden-set replay hash checks the v3 snapshot, fixed split,
three general-facet sources, and all 12 GPT facet-variant inputs before
scoring saved peer lists. It compares 72 source/method conditions separately
against the 32 majority pairs, 11 unanimous pairs, each reviewer's 36 pairs,
and Barbara's 293 single-reviewer pairs. On the 32 majority pairs, corrected
Sonnet B3 selects 10/11 labeled peers and 1/21 labeled non-peers; GPT general
B3 selects 9/11 and 1/21; GPT plus Fiona categories selects 9/11 and 0/21.
Only PCTY and WEN have majority labels. The old four-condition partial
factorial is archived under `history/aborted_factorial_2026-11-10/` and is
excluded from the notebook and conclusions. This replay is a peer-quality
evaluation of existing runs, not a new independent holdout or a complete
facet-by-retriever Cartesian product. Nothing in this correction was pushed.

## Three remaining integration checks — 10 November 2026

All 20 original retrieval methods are verified on each of three common-field
sources. The specialized Fiona and Barbara fields enter B3 through 12 GPT
facet conditions; the other 19 original implementations do not take these
fields without a changed representation. The eight financial factor sets,
three peer counts and six aggregators ran on each B3 condition (1,728 summary
rows); the Sonnet control exactly reproduces its saved 144 rows.

The four selection routes were compared on the 32 historical majority-labeled
pairs for PCTY and WEN, separately from the 160-target valuation study. GPT
general B3 selected 9/11 labeled good and 1/21 labeled bad peers. B3→LLM
selected 3/11 and zero bad; direct LLM and LLM→B3 each selected 5/11 and zero
bad. The two-target test cannot establish a preferred route.

A dated-scope audit compared 116 Yiming-edited fields in 42 firms with the
fresh GPT fields. A strict test flagged four explicit sold-business mentions.
Primary company releases show that the saved HLTC and ENSG blanket exclusions
are too broad; Timken's belts sale was complete, while Skillsoft kept access
to training through a partnership. The original team inputs are preserved.
An eight-field, source-cited exception alternative changes one of 160 B3 peer
lists in each affected source and leaves rounded median B3 error unchanged.
Its full GPT four-route sensitivity has 160 targets, zero answer issues, and
paired error intervals spanning zero versus the original GPT condition.

The existing notebook has 110 cells; the original first 65 are unchanged and
all 23 added code cells execute without errors. The matrix has 2,876 rows and
the local manifest hashes 2,931 exact files. Run-integrity validation passes,
but source exceptions have not been applied to the default inputs and there
is no independent private-company outcome or fresh final holdout. Nothing in
this extension was pushed or uploaded.

## Source-reviewed integration default — 10 November 2026

The integrated experiment now reads `source_reviewed_default/facets.csv` by
default. A source-backed review changes ten fields across HLTC, ENSG and SKIL;
TKR was already current in the dated Sonnet input. The changes retain NHP's
remaining outpatient facilities and Ensign's current senior living business,
remove Ensign's transferred home-health/hospice activity, and distinguish
Skillsoft's sold Global Knowledge operation from its continuing reseller
access. Source URLs and before/after values are recorded in `changes.csv`.
This is a targeted review, not a source audit of all 533 firms. The team's
saved inputs and historical comparison conditions remain intact.

The new input was used to rebuild all 20 common-field retrieval methods,
all 160 B3 holdout shortlists, the four GPT-6.1 Sol selection routes on those
targets, factor combinations, reviewer-label comparisons, error diagnosis,
and the company-report index. The new four-route run judged 1,075 B3 pairs,
accepted 227 and returned 293 direct peers with no answer issues. The default
B3 has 34.517% median absolute multiple error on 160 targets; B3→LLM has
33.784% on 105, direct LLM 30.596% on 119, and LLM→B3 31.339% on 119.
Different coverage prevents ranking those routes from their medians alone.
Against the dated Sonnet text under the *same B3 rule*, the corrected input
changes one of 160 selected peer lists and improves median error by 0.0015
percentage points, with a paired bootstrap interval spanning zero. This is
not evidence of a material valuation improvement.

The main notebook retains its original first 65 cells and executes all 23
integration code cells without error. Validation passes, the experiment
matrix has 3,167 rows, and the local manifest hashes 3,212 exact files. The
fresh default run is separate from the historical `control_sonnet` LLM route,
whose candidate pool was GPT-built and therefore cannot isolate scope effects.
The notebook extension continues the original section numbering from 13 to 23
without changing the first 65 cells or rerunning model inference. This result
is prepared for the existing v1 integration pull request as Update 2.
