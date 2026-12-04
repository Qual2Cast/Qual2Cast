# Qual2Cast

*Columbia University IEOR Industry Capstone, in partnership with Rational AI (Fall 2026).*

**Report: [qual2cast.github.io/Qual2Cast](https://qual2cast.github.io/Qual2Cast/)**

The basic question we are trying to tackle in Qual2Cast is: "If we are given some target A, can we use qualitative
information to determine if company B is a good comp?" Comparables, or "comps," are companies that are similar to the
target and help us learn what the market knows about it. Finding comps for a private company is difficult because so
little information is available on it (no stock prices, quarterly filings, etc.).

This repository holds everything needed to pick the project up where we left off: the report and its source, the
company data, the company profiles the models wrote, every LLM prompt with the saved answers, the reviewer labels,
the result tables and the code. From v2 on, every output is committed (raw model answers, logs and caches
included), so no number has to be rerun to be checked.

_Last updated 2026-12-04._

---

## Where everything is

### Reports

| what | where |
|---|---|
| The project report (a Quarto book) | [qual2cast.github.io/Qual2Cast](https://qual2cast.github.io/Qual2Cast/); source in [`site/`](site/README.md). Every number in it is computed from a result file pinned by hash in [`site/pins/`](site/pins/). |
| How to reproduce the report's numbers | the report's [How to reproduce](https://qual2cast.github.io/Qual2Cast/reproduce.html) appendix |
| Our 10/28 note to Aziz (v0) | quoted word for word in the report's chapters (marked "v0: our 10/28 note"); its notebooks in [`v0/notebooks/`](v0/README.md) |
| Running log of what was done and decided, newest first | [`PROJECT_STATE.md`](PROJECT_STATE.md) |
| One handoff note per working session | [`conversations/`](conversations/); the latest is [`2026-12-02-selector-overlap.md`](conversations/2026-12-02-selector-overlap.md) |
| How the rubric, labels, facets and X-learner fit together | [`v2/EVAL_METHOD.md`](v2/EVAL_METHOD.md) |

### Data

| what | where |
|---|---|
| The company list from Rational AI (560 public companies, Capital IQ export), as received and as corrected | [`data-local/snapshots/`](data-local/snapshots/). [`data_manifest.json`](data_manifest.json) names the snapshot in use (`company_list_v3`), its hash and the script that made it ([`src/prepare_company_list.py`](src/prepare_company_list.py)). Snapshots are never edited by hand. |
| Column definitions and known data issues | [`docs/data_dictionary.md`](docs/data_dictionary.md), [`docs/data_issues.md`](docs/data_issues.md) |
| Each company's website text, with financial and stock-market language removed (one JSON per company) | [`outputs-local/website_scrape/page_text/`](outputs-local/website_scrape/page_text/) and `scrape_log.csv`; how it was collected: [`website_scrape/README.md`](website_scrape/README.md) |
| The universe (533 companies) and the training / holdout split (373 / 160) | [`outputs-local/v1a/01_universe/universe/universe.csv`](outputs-local/v1a/01_universe/universe/universe.csv), [`.../split/split.csv`](outputs-local/v1a/01_universe/split/split.csv) |
| EV/EBITDA and the other financial figures, kept apart (read only by valuation, never by comp finding) | [`outputs-local/v1a/08_valuation/financials.csv`](outputs-local/v1a/08_valuation/financials.csv) |

### Company profiles

What a language model wrote about each company, from its name and website only.

| what | where |
|---|---|
| General facets (what it sells, to whom, how it earns money, where, ...), one row per company | [`outputs-local/v1a/02_profiles/facets_sonnet/tables/facets.csv`](outputs-local/v1a/02_profiles/facets_sonnet/tables/facets.csv), with the website quotes behind them in `facet_quotes.csv` |
| The same facets, one JSON per company with the model's full answer | [`outputs-local/v1/facets_sonnet/profiles/`](outputs-local/v1/facets_sonnet/profiles/) |
| Sub-sector facets (Fiona's; used by B3 retrieval) | [`outputs-local/v1a/02_profiles/sector_facets_sonnet/tables/sector_facets.csv`](outputs-local/v1a/02_profiles/sector_facets_sonnet/tables/sector_facets.csv) |
| Industry facets (Barbara's; not used by B3) | [`outputs-local/v1a/02_profiles/industry_facets_sonnet/tables/industry_facets_long.csv`](outputs-local/v1a/02_profiles/industry_facets_sonnet/tables/industry_facets_long.csv) |
| Tags and economic traits (round 1: T1-T4, E1-E6; round 2: E7-E10) | [`outputs-local/v2/02_profiles/traits_new/tables/traits.csv`](outputs-local/v2/02_profiles/traits_new/tables/traits.csv), [`traits_r2/tables/traits.csv`](outputs-local/v2/02_profiles/traits_r2/tables/traits.csv) |
| Yiming's corrections for companies that sold or changed businesses (kept, not the default) | [`outputs-local/v1a/02_profiles/facets_sonnet_corrected.csv`](outputs-local/v1a/02_profiles/facets_sonnet_corrected.csv) |

### LLM prompts

Each prompt is written in code, under a version name; each run folder keeps the prompts as sent and the answers.
Every call went through the Claude Code or Codex command-line tool on a subscription; no API key is in the repository.

| step | model | prompt version | prompt written in | prompts as sent and answers |
|---|---|---|---|---|
| General facets | Claude Sonnet 5.5 | `2026-10-25k` | [`v2/02_profiles/scripts/facets.py`](v2/02_profiles/scripts/facets.py) (`instructions`, `build_prompt`) | answers in [`outputs-local/v1/facets_sonnet/profiles/`](outputs-local/v1/facets_sonnet/profiles/). The run's own prompt files were never committed, so the prompts were rebuilt without a model call and each one checked against the hash its profile kept (543 of 543 match): [`outputs-local/v2/02_profiles/facets_sonnet_prompts/`](outputs-local/v2/02_profiles/facets_sonnet_prompts/) ([`rebuild_facet_prompts.py`](v2/02_profiles/scripts/rebuild_facet_prompts.py)) |
| Sub-sector facets | Claude Sonnet 5.5 | `2026-10-27b` | [`v2/02_profiles/scripts/sector_facets.py`](v2/02_profiles/scripts/sector_facets.py) | [`outputs-local/v1/sector_facets_sonnet/runs/`](outputs-local/v1/sector_facets_sonnet/runs/) |
| Tags and traits | Claude Sonnet 5.5 | `2026-11-24a`, `2026-11-24b` | [`v2/02_profiles/scripts/traits.py`](v2/02_profiles/scripts/traits.py) | [`outputs-local/v2/02_profiles/traits_new/runs/`](outputs-local/v2/02_profiles/traits_new/runs/), `traits_r2/runs/` |
| Selector (one call per target, keeps comps from the B3 list) | Claude Sonnet 5.5 | `2026-11-04a` (baseline), `2026-12-02c` | [`v2/04_selection/scripts/cosine_then_llm.py`](v2/04_selection/scripts/cosine_then_llm.py); every version and what changed: [`PROMPT_VERSIONS.md`](v2/04_selection/PROMPT_VERSIONS.md) | `runs/<company>/<time>/prompt.txt`, `response.json` in each run folder, e.g. [`outputs-local/v1a/04_selection/b3_selector_candidates_2026-11-04a_claude-cli_claude-sonnet-5-5/`](outputs-local/v1a/04_selection/b3_selector_candidates_2026-11-04a_claude-cli_claude-sonnet-5-5/) and [`outputs-local/v2/04_selection/`](outputs-local/v2/04_selection/) |
| Fiona's agent (one conversation per pair; reads saved websites, searches the web, cites) | Claude Sonnet | `2026-11-29b` (`--rubric v3`) | [`v2/05_agent_grading/scripts/agent_loop.py`](v2/05_agent_grading/scripts/agent_loop.py); how it works: [`AGENT_LOOP.md`](v2/05_agent_grading/AGENT_LOOP.md) | `instructions.txt` and `pairs/<target>__<comp>/` in each run folder, e.g. [`outputs-local/v2/05_agent_grading/v3_checking_2026-11-29b/`](outputs-local/v2/05_agent_grading/v3_checking_2026-11-29b/) |
| Tie-break judge (answers the rubric sheet; evaluation only, never picks comps) | GPT-5.6 Terra | `2026-11-27a` | [`v2/06_labels/scripts/judge_v3_prompt.py`](v2/06_labels/scripts/judge_v3_prompt.py) | [`outputs-local/v2/06_labels/rubric_v3/judge/`](outputs-local/v2/06_labels/rubric_v3/judge/) |

The rubric v3 guide that the reviewers, the agent and the judge all read: [`v2/06_labels/RUBRIC_V3.md`](v2/06_labels/RUBRIC_V3.md).

### Comp lists, labels and results

| what | where |
|---|---|
| B3 candidate lists (the comps proposed for each target) | [`outputs-local/v1a/03_retrieval/selector_candidates/`](outputs-local/v1a/03_retrieval/selector_candidates/) |
| Selector keeps, baseline `04a` | [`.../b3_selector_candidates_2026-11-04a_claude-cli_claude-sonnet-5-5/tables/judgments.csv`](outputs-local/v1a/04_selection/b3_selector_candidates_2026-11-04a_claude-cli_claude-sonnet-5-5/tables/judgments.csv); the later prompt variants and repeat runs in [`outputs-local/v2/04_selection/`](outputs-local/v2/04_selection/) |
| Fiona's agent, rubric v3 answers with citations | [`outputs-local/v2/05_agent_grading/`](outputs-local/v2/05_agent_grading/) |
| Reviewer labels: the blind sheet, the filled sheets, round 4, and the final labels | [`outputs-local/v2/06_labels/rubric_v3/`](outputs-local/v2/06_labels/rubric_v3/); the final labels the report uses (rubric v3 plus round 4) are [`final/terra_r4_20261202T090359Z/final.csv`](outputs-local/v2/06_labels/rubric_v3/final/terra_r4_20261202T090359Z/final.csv) |
| Improvement ledger (one row per pipeline change) and the tuning / checking halves | [`outputs-local/v2/09_analysis/progress/`](outputs-local/v2/09_analysis/progress/) |
| Selector and agent compared against the labels | [`v2/09_analysis/selector_overlap.ipynb`](v2/09_analysis/selector_overlap.ipynb) |
| Final holdout check (run once, 2026-12-02 to 12-03; locked) | [`outputs-local/v2/10_final_holdout/final_check/setups_20261202/`](outputs-local/v2/10_final_holdout/final_check/setups_20261202/), tables in `results_20261203T051054Z/`; see [`v2/10_final_holdout/README.md`](v2/10_final_holdout/README.md) |

## Where we left off

- **Method.** Fiona's agent (rubric v3, prompt `2026-11-29b`) grading each pair on the B3 list is the method the
  report presents as pinned; selector `04a` (B3 plus one Sonnet call per target) is the baseline. Selector
  `2026-12-02c` passed a second look on the checking half. The report's [Results](https://qual2cast.github.io/Qual2Cast/results.html)
  chapter has the numbers.
- **Final holdout check:** done, once, on 2026-12-02 and 12-03. Its scripts refuse to run again without a flag.
- **Left open (team calls):** [`v2/current.toml`](v2/current.toml) still names selector `04a` and the earlier agent
  run, so pinning the agent (or `02c`) there is not done; whether to turn on the agent's
  `--first-answer-at-turn-cap` fix by default; re-scraping the 12 companies with no saved website lines.
- **Where to read first:** [`PROJECT_STATE.md`](PROJECT_STATE.md), then the latest handoff in
  [`conversations/`](conversations/), then [`v2/EVAL_METHOD.md`](v2/EVAL_METHOD.md) and
  [`v2/00_overview.ipynb`](v2/00_overview.ipynb).

## Set up and rerun

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) (Windows or Mac).
2. From the repository folder, run `uv sync` (the same Python 3.12 environment on every machine), then
   `uv run pytest v2 -q`.
3. Open [`v2/00_overview.ipynb`](v2/00_overview.ipynb), then the component notebooks in order (`v2/01_universe/` to
   `v2/10_final_holdout/`). Each notebook ends with a check against the saved numbers. A notebook that only reads
   results runs on any machine; one that calls a model needs the Claude Code or Codex command-line tool.
4. [`v2/current.toml`](v2/current.toml) names the run behind each number; scripts read it and hard-code none.
   [`v2/pipeline/`](v2/pipeline/README.md) is Kethan's end-to-end runner (preview unless `--execute`).
5. To rebuild the report: `cd site`, then `uv run quarto preview` (rules and checks in [`site/README.md`](site/README.md)).

Optional extras: `uv sync --extra scrape` (website scraper), `uv sync --extra pre-v0` (earlier matching work).

## Project rules

- **It must work for a private company.** For the target we use only its name and website. Public comps may use more.
- **The multiple is the answer, never an input.** EV/EBITDA is what we estimate, so it can't be used to pick comps.
- **Data is collected by code, never typed in.** Unknowns are marked unknown, and facts cite their source.
- **Nothing is overwritten.** Every step's data is kept, including AI prompts and answers; a replaced file moves to a
  `history/` folder.

Full working rules: [`AGENTS.md`](AGENTS.md).

## What's in this repository

| folder or file | what it is |
|---|---|
| [`v2/`](v2/README.md) | **The current method.** Ten components in pipeline order (universe, profiles, B3 retrieval, selector, agent grading, labels, tie-break judge, valuation, analysis, final holdout), each with a README, one notebook, `scripts/` and tests. |
| [`site/`](site/README.md) | The report: a Quarto book that CI builds and publishes on GitHub Pages. |
| `data-local/` | The input company list (snapshots, never edited by hand). |
| `outputs-local/` | Results of every step: tables, AI prompts and answers. New runs in `outputs-local/v2/`; v2 reads earlier runs in place from `outputs-local/v1a/` and `outputs-local/v1/`. |
| [`website_scrape/`](website_scrape/README.md) | Collects each company's website text and removes financial and stock-market language. |
| `src/`, [`docs/`](docs/data_dictionary.md) | Shared code for loading data; column definitions and known data issues. |
| [`v1a/`](v1a/README.md), [`v1/`](v1/README.md), [`v0/`](v0/README.md), [`pre-v0/`](pre-v0/README.md) | Earlier rounds, kept unchanged as records: v1 reorganized by component (2026-11-19), v1, the 10/28 deliverable, and the exploratory work from before the first method. |
| [`PROJECT_STATE.md`](PROJECT_STATE.md), `conversations/` | Running log of decisions and status; one handoff note per working session. |
| `AGENTS.md`, `CLAUDE.md` | Working rules for teammates and AI coding assistants. |

## Team contributions

Qual2Cast was built this fall by nine of us in Columbia IEOR's industry capstone, with Rational AI as our sponsor.
From v2 on, we split into three groups: one wrote the rubric and graded pairs, one worked on the selector and the
agent, and one put together the site and the slides. Here's who did what, in order of last name.

- **Barbara Bai:** Graded the first big batch of pairs by hand and wrote the scoring standard behind the agent's facet
  ratings (the C/S/E scores). Barbara also put together a set of named direct-peer pairs for an early version of the
  final check, and graded the rubric v3 sheet with Matthew.
- **Kethan Bethamcharla** (stand-in project coordinator): Kethan built the industry-code method, which widens a
  target's industry code to its industry group and builds same-code candidate pools, plus the end-to-end pipeline
  runner that our reorganized code is built around. Kethan and Riya filled round four of the labels, and Kethan is
  on the website and presentation group too.
- **Michael Chen** (project coordinator): Made the data snapshot, scraped every supplied company's website and built
  the first matching methods. Later on, Michael reorganized the code by pipeline component, wrote the v2 evaluation
  method and rubric v3, ran the reviewer rounds, tuned the selector against the labels and ran the final check. The
  scaffold, checks and look of the site came from Michael as well.
- **Richard (Yifan) Chen:** Richard did the team's first pass at website descriptions, which is where our rule came
  from that a company's page text has to read as if the company were private. The Data and Describing a company
  chapters started as Richard's drafts, with Fiona checking them.
- **Eric (Yikai) Li:** Ran the ten-company pilot and wrote the first human-review forms and rubric, which rubric v2
  and v3 grew out of. The facet add-and-drop study that settled B3's facet list was Eric's, and so was the top-k rule
  for the selector.
- **Riya Mhatre:** Riya wrote the scraper's leak filters and name masking, which keep financial and public-company
  text out of what the models read. On top of that came the first comps notebook, the first blind peer labels, round
  four of the labels with Kethan, and the first agent loop with Fiona.
- **Matthew Pisinski:** Matthew's rubric v2 was our first yes/no question sheet with a derived score, and Matthew
  answered it on the round-three pairs. Matthew then graded the rubric v3 sheet with Barbara, ran the model-selection
  test for the fills and the selector with Richard, made the class presentation slides, and wrote the first drafts of
  the team page, the glossary, the reproduction guide and Limits and next steps.
- **Fiona (Xiaozhe) Shao:** Early on, Fiona pulled growth signals from news and careers pages and built revenue labels
  from SEC filings. Fiona went on to build the sub-sector facet that B3 uses and the agent loop that grades pairs with
  citations, whose final model improvement is the method we ended up pinning.
- **Yiming Zhu:** Built the verification pass, which checks facet claims against dated website evidence, and ran the
  dated-scope audit of companies whose business changed. That audit is where our limits on point-in-time data came
  from.

## Next steps

From the report's [Limits and next steps](https://qual2cast.github.io/Qual2Cast/limits.html#sec-next-steps):

1. **Cut the agent's cost.** The agent runs one conversation per candidate pair, while the selector makes one call
   per target, so it's not the cheapest way to go about the project. Since the agent leans toward precision and 02c
   toward recall, pairing setups built to max out one or the other, or only running the agent on the selector's
   keeps, could hold on to most of its precision for far fewer calls.
2. **Get a clean test.** Seeing as how our model kept developing in parallel with the eval changes, we never got a
   truly untouched test. Once the setup is settled, we'd run the pinned agent one last time on fresh labelled targets
   that nobody has tuned on, with every pair answered under the final rubric wording, and leave it at that.
3. **Offer a second tier where there is no direct peer.** Right now the agent keeps nothing for targets with no
   direct peer on their list ([Coverage](https://qual2cast.github.io/Qual2Cast/results.html#sec-coverage)). Instead
   of handing back an empty comp set, it could return the pairs it judged adjacent as a clearly marked second tier,
   so the user still has something to work with. From there, pointing the selector at what facets the reviewers go
   on could help it rank those adjacent comps.

## Terms

From the report's [Glossary](https://qual2cast.github.io/Qual2Cast/glossary.html).

| term | meaning |
|---|---|
| **Adjacent peer** | A pair with score one under rubric v3. The comp shares the product or the customers of the target, but not all four answers are yes. |
| **Agent** | A language model that grades one target-comp pair at a time. Before it answers, it can read the saved website of either company or search the web, and it cites what it read. In v2 it answers the rubric v3 questions, and its keep decision is the overall call. |
| **Any peer** | A pair with score one or two: adjacent and direct peers together. |
| **B3** | The retrieval step that builds the candidate list of each target. It compares two companies facet by facet, half by embedding similarity and half by word overlap, and weights the facets by how much information each one carries. It keeps comps that rank each other in their mutual top ten, topped up to a minimum, and company size is left out. |
| **Candidate list** | The comps that B3 proposes for one target. The selector and the agent choose from this list and never add to it. |
| **Checking half, tuning half** | The labelled targets, split once into two halves. We tune prompts and rules on the tuning half, and we score a change on the checking half only after we choose it. The holdout is a separate and larger set. |
| **Comp** | A comparable company. A public company whose business is close enough to the target's that its valuation multiple says something about the target's. |
| **Comp profile** | The short list of comps that the pipeline keeps for one target. This list is basically what the whole site is evaluating. |
| **Coverage** | The share of targets for which a setup keeps at least one comp. Read it against the share of targets that have a direct peer to find. |
| **Direct peer** | A pair with score two under rubric v3. All four answers are yes. The two companies sell the same product to the same buyers, earn money the same way, and sit at the same step of the chain. The headline numbers in this book count direct peers. |
| **EV/EBITDA** | Enterprise value divided by earnings before interest, taxes, depreciation and amortization. It is the valuation multiple that a comp set estimates. We read it only after the comps are fixed. It is never an input to comp finding. |
| **Facet** | One business-model property of a company. A language model fills it from the company's name and website. Examples are what the company sells, to whom, how it earns money, and where. |
| **Holdout** | The companies that we set aside at the start. They never enter the comp pool, and we score them once, at the end, in the final check. |
| **Kappa** | An agreement score between two reviewers. It discounts the agreement that chance alone produces: chance scores zero and perfect agreement scores one. We report it per rubric question, before any tie-break. |
| **Label** | The answer of a reviewer on one pair. The agreed labels, with ties broken, are the truth that the pipeline is scored against. |
| **Ledger** | The improvement ledger. It has one row per pipeline change, with the label set, the targets, the precision and the recall. Rows are added and never changed. |
| **Lift** | The estimate from the X-learner of how much more often pairs that match on a trait are judged peers. It adjusts for what B3's similarities already say. Lift is an association, not a cause. |
| **No matching** | The baseline for valuation. It estimates every target with the median multiple of all other training companies. A comp rule must beat this baseline. |
| **Overall call** | The first question on the rubric v3 sheet: "Would you put this company in the target's comp set?" Reviewers answer it before the four questions. It is never part of the score; instead, it checks the score's formula. |
| **Pair** | One target and one candidate comp. Every label, grade and keep decision is about a pair. |
| **Precision, recall** | Precision is the share of kept pairs that reviewers call peers. Recall is the share of the reviewers' peers that the setup keeps. We compute both per target and then average, on labelled pairs only, for any peer and for direct peer. |
| **Reviewer** | A team member who graded pairs by hand on a blind sheet. The sheet shows no method, rank, similarity or multiple. |
| **Rubric v3** | The grading sheet. It has the overall call, then four yes/no questions: same product, same customers, same revenue model, same chain step. The score is a formula on the four answers. Nobody types a score. |
| **Selector** | A language model that reads the whole candidate list of a target in one call. It sees names, websites and facets, but no ranks, scores or multiples, and it keeps the good comps. |
| **Tag** | A yes/no property of a company that slices the analysis: sells products, sells services, sells to consumers, sells to organizations. We read it on the target only. |
| **Target** | The company being valued. In this book, every target is a public company that we treat as private. |
| **Tie-break judge** | A second language model, from a different model family than the one that fills facets. It answers the rubric sheet for every pair without seeing the reviewers' answers. Where the two reviewers reach the same outcome, that outcome stands, and where they split, the judge's outcome is the deciding vote. On the pairs that four reviewers answered, the majority decides, and the judge only breaks a two-two split. |
| **Trait** | A yes/no economic property of a company, for example recurring revenue or big-ticket purchases. A language model fills it. We test traits as explanations of peer judgments, and they are never part of the rubric. |
| **Training set** | The companies the method was built on. They are the comp pool for every target, and the targets we develop on. |
| **Universe** | The public companies that take part, as targets or as comps, after the filters of the recipe. |
| **X-learner** | A method that estimates the effect of a treatment on an outcome within subgroups, while adjusting for other covariates. Here the treatment is a trait match, and the outcome is the peer judgment of a reviewer. We use it as a diagnostic, never as the headline. |

## Acknowledgements

We thank our project mentor, Aziz Lookman, for bringing us this challenging and intriguing problem, and for guiding
us through every stage of the project! We also thank Professor Michael Robbins and our TA, Chanel Hu, for running the
course and making sure every team's project went smoothly.
