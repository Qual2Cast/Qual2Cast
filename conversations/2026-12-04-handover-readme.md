# 2026-12-04: handover README for Aziz

Branch `michael/wip` (fast-forwarded to `origin/main` at 84405b4c0 first). Data: snapshot `company_list_v3`.

## Why

Aziz (Michael's chat, 2026-12-04): put everything on the repo (reports, data, the company profiles, the LLM
prompts), "everything needed for someone to come in and re-start where you all left off". Michael: the report is
the site (all its chapters); the 10/28 note's remnants are on the site, so nothing more for it.

## Changes

- `README.md` rewritten: report link; "Where everything is" in five tables (reports, data, company profiles, LLM
  prompts, comp lists / labels / results), every link checked against `git ls-files`; "Where we left off" (the agent
  presented as pinned, `04a` baseline, `02c` second look passed, final holdout done once, team calls still open); set
  up and rerun; project rules; repository map. Team contributions, next steps, terms and acknowledgements are the
  site's text (team page, Limits, Glossary, Acknowledgements), with "this site" / "this page" made to read in a
  README and the `@sec` cross-references dropped. Michael is marked project coordinator and Kethan stand-in
  coordinator on their entries (Michael removed the extra intro sentence himself).
- `v2/02_profiles/scripts/rebuild_facet_prompts.py` (new): the general facet fill (Sonnet, `2026-10-25k`) saved its
  answers and each prompt's sha256 but not the prompt text. The script rebuilds every prompt with
  `facets.build_prompt` from the profile's name and website (and, for the second pass, the saved page text), checks
  it against the saved hash, and writes `outputs-local/v2/02_profiles/facets_sonnet_prompts/`: `system_<hash>.txt`
  (instructions without and with pages), `runs/<IQ_ID>/pass1|pass2_gap_fill/prompt_user.txt`, `manifest.csv`,
  `run.json`. Result: 543 calls (533 first pass, 10 gap fill), 543 hash matches; no profile had the split check.
  No model call.
- `v2/02_profiles/tests/test_rebuild_facet_prompts.py` (new, 3 tests); `v2/02_profiles/README.md` outputs and
  changelog.
- `site/glossary.qmd` and the README's Terms: "Tie-break judge" now gives the 11-27 rule (`RUBRIC_V3.md`): the judge
  answers every pair blind; the reviewers' shared outcome stands; a split takes the judge's outcome; on the round 4
  re-checks the majority of four decides and the judge only breaks a two-two split.
- `v2/EVAL_METHOD.md` (follow-up, same day): the diagram, section 3 "Reviewers and ties", steps 4-5 of the course of
  action and a "Decided later" list now give the 11-27 rule and round 4's majority rule; the "who is the third
  reviewer" open question is closed. `v2/README.md` 07 row updated to match.

## Tests

`uv run pytest v2/02_profiles/tests -q`: 44 pass. `site/scripts/check.py`: OK (draft), 0 failures; its typed-number
warnings are the existing ones in `results.qmd`.

## Open issues

- Team calls from 12-02 are unchanged: what to pin in `v2/current.toml` (the agent, `02c` or keep `04a`), the
  agent's `--first-answer-at-turn-cap` default, re-scraping the 12 companies with no saved website lines.

## Next step

Michael reviews the PR from `michael/wip`; then share the repo link with Aziz again.
