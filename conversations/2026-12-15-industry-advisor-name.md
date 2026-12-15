# 2026-12-15: the industry advisor is not named in the README or the site

Branch `michael/wip` (at 3441e13d0, PR #57 merged). Data: unchanged.

## Why

The industry advisor asked not to be named. Michael: in the README and the site, refer to him as "industry advisor".

## Changes

- Shown to readers: `README.md` and `site/acknowledgements.qmd` thank "our industry advisor"; `site/data.qmd` opens
  "Our industry advisor supplied us with a list..."; the five v0 era labels (Data, Describing, Finding, Judging,
  Limits) read "v0: our 10/28 note to the industry advisor, quoted as written".
- In page source: the HTML comments above the five excerpts and one in `finding.qmd` (re-wrapped at 120 columns).
- Site notes: `site/README.md`, `PRODUCT.md`, `DESIGN.md`, `.impeccable/surfaces/quarto-yml.md`, `_quarto.yml`
  ("thanks to the mentor" too), `release.toml`, `scripts/number_allowlist.txt`, `tests/test_check.py` (a prose-todo
  fixture), `facts/ch1_intro.py` (docstring).
- Rational AI, the sponsor, is still named (logo, Team page, palette notes); only his name was asked about.

## Tests

`uv run pytest site/tests -q`: 73 pass. `uv run python site/scripts/check.py`: OK (draft), 80 pins fine; the typed-
number warnings are in `results.qmd`, untouched. Not rendered: the changes are words inside existing spans and
comments.

## Open issues

- His first name is still in tracked files outside the README and site (PROJECT_STATE.md, older handoffs, code
  comments that name the input rule after him, v0-v2 notebooks, some committed outputs) and in git history. Whether to change
  those is Michael's call.

## Next step

Michael reviews and merges to `main`, which redeploys the site.
