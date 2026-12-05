# 2026-12-05: README for reproducing on a fresh clone

Branch `michael/wip` (at `origin/main` 3f3a2f17f, PR #55). Data: snapshot `company_list_v3`.

## Why

Michael, after PR #55: the "where everything is" tables were too long; the README should make it easy for someone to
clone the repo and reproduce everything on their own machine, and read well for Aziz, engineers and recruiters. The
structure was settled in a grill (rounds of numbered questions), summarized below.

## Decisions (grill)

- Reader: Aziz, or anyone new who wants to run the project and carry it on; also engineers and recruiters reading
  the top. Teammates have AGENTS.md, PROJECT_STATE.md and v2/README.md.
- The README is "run it and find it"; the site is "understand it". Site content becomes a link, except the
  acknowledgements; team credit is only the coordinators (Michael, Kethan stand-in), with a link to the Team page.
- Order and names: opening (question paragraph, a six-step Mermaid flow with each step's folder, a two-sentence
  caption, one findings sentence in words with no numbers, a "Built with" line), Installation, Reproducing the
  results, Where everything is, Where we left off, Team and acknowledgements. "We", plain, no bold.
- Cut: Terms (one Glossary link), Project rules (an AGENTS.md pointer in the model-rerun step), the repository map
  table, the full team list, Next steps as its own section (one line plus a link), the pipeline-runner and
  final-check lines.
- Rerunning the notebooks is one command, `uv run python v2/rerun_notebooks.py`, which lists the dated figure folders
  a rerun adds; the README says so.
- Team page: coordinator labels on the two entries (not an intro sentence). How to reproduce: matched to the README
  once the README was final.
- The three notebooks that failed on a fresh clone: fix them in this PR (option a), not document them.

## Changes

- `README.md` rewritten as above; Michael edited the coordinator sentence.
- `v2/rerun_notebooks.py` (new); `rerun/` in `.gitignore`.
- `v2/common/nbtools.py`: `matches(path, recorded)`, line endings aside; `MIXED_LINE_ENDINGS` pins the one plan file
  with mixed endings (`PREREG_TRAITS.md`, recorded `ee3cf1b5...`, LF form `2da76fe9...` = the committed blob; the
  working copy's raw bytes equal the recorded hash). `inputs()` uses it for its status column. Tests:
  `v2/common/tests/test_nbtools.py` (4).
- `v2/06_labels/labels.ipynb`: `same()` compares line breaks inside text fields as LF; cohort sizes check includes
  round 4's 399 and 370. `v2/09_analysis/analysis.ipynb`: the "inputs unchanged" checks (cells 21, 41, 103, 142), the
  plan check (103) and the round 4 input check (115) use `nb.matches`. `v2/10_final_holdout/final_holdout.ipynb`:
  `extend_label_book.py` (a guard) and `build_selector_overlap_nb.py` (a text line) added to the allow-list. All three
  re-executed in place: 13/13, 83/83, 19/19; 3 dated figure folders under `outputs-local/v2/09_analysis/`.
- Site: `team.qmd` labels; `reproduce.qmd` matches the README; `data.qmd` Michael's own edit (how Aziz's list and
  recipe are introduced; the above/below split of the dropped companies taken out).

## Tests

Fresh clone of 3f3a2f17f in a scratch folder (Windows, no model calls), before the fix: `uv sync` fine, 389 tests
pass, 10 of 13 notebooks pass, site check and render fine. The diagnosis of the 3 (a helper agent, read-only): two
stale checks fail in the working copy too; the rest only on a clone, from line endings. After the fix, the same clone
with the changed files: 393 tests pass, `rerun_notebooks.py` 13 of 13 with every check passing (about 3 minutes),
`site/scripts/check.py` OK. Working copy: the three notebooks pass; `site/tests` 73 pass; `quarto render site` fine.
Not tested: a Mac clone (the hash checks accept either line ending, so it should pass) and a machine without uv's
package cache (download time).

## Open issues

- Team calls from 12-02 unchanged: what to pin in `v2/current.toml`, the agent's turn-cap fix default, re-scraping the
  12 companies with no saved website text.

## Next step

Michael reviews the PR; then share the repo link with Aziz again.
