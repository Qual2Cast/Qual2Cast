# Qual2Cast

*Columbia University IEOR Industry Capstone, in partnership with Rational AI (Fall 2026).*

Report: [qual2cast.github.io/Qual2Cast](https://qual2cast.github.io/Qual2Cast/)

The basic question we are trying to tackle in Qual2Cast is: "If we are given some target A, can we use qualitative
information to determine if company B is a good comp?" Comparables, or "comps," are companies that are similar to the
target and help us learn what the market knows about it. Finding comps for a private company is difficult because so
little information is available on it (no stock prices, quarterly filings, etc.).

Every model prompt and answer is committed to this repository, so you can rerun every notebook and rebuild the report
on your own machine without calling a model.

```mermaid
flowchart LR
  A["Company list<br/>560 public companies<br/><i>v2/01_universe</i>"]
  B["Website text<br/>finance words removed<br/><i>website_scrape/</i>"]
  C["Company profiles<br/>an LLM describes<br/>each business<br/><i>v2/02_profiles</i>"]
  D["Candidate comps<br/>the most similar<br/>profiles<br/><i>v2/03_retrieval</i>"]
  E["Kept comps<br/>an LLM keeps<br/>the true peers<br/><i>v2/04_selection,<br/>05_agent_grading</i>"]
  F["Scored<br/>against reviewer labels<br/><i>v2/06_labels, 07_judges,<br/>09_analysis</i>"]
  A --> B --> C --> D --> E --> F
```

Each box is one step, with the folder that holds its code. Two checks sit beside the flow: the valuation check
([`v2/08_valuation`](v2/08_valuation/)) compares the kept comps' EV/EBITDA with the real one, and the final holdout
check ([`v2/10_final_holdout`](v2/10_final_holdout/)) ran everything once on companies set aside at the start.

Our method is able to find comps for a target to a reasonable degree, but matched comps don't give a better estimate
of what the company is worth, and some targets have almost no true peers in our list
([Results](https://qual2cast.github.io/Qual2Cast/results.html)).

Built with Python and uv, Claude Sonnet 5.5 through Claude Code, GPT-5.6 Terra through the Codex CLI,
sentence-transformers for the similarity step, and Quarto for the report.

_Last updated 2026-12-05._

## Installation

You need [Git](https://git-scm.com/downloads) and [uv](https://docs.astral.sh/uv/getting-started/installation/),
which installs Python 3.12 and every package for you. To rebuild the report you also need
[Quarto](https://quarto.org/docs/get-started/) 1.9 or later. The commands below work in any terminal, on Windows or
Mac.

1. Clone the repository. It is large (about 670 MB and 100,000 files) because every model prompt and answer is in
   it.

   ```bash
   git clone https://github.com/Qual2Cast/Qual2Cast.git
   cd Qual2Cast
   ```

2. Install the environment. This makes a `.venv` folder with the exact package versions in `uv.lock`. The first time
   takes a few minutes, mostly to download PyTorch.

   ```bash
   uv sync
   ```

3. Check the install. The tests take a few minutes, and every one should pass.

   ```bash
   uv run pytest v2 -q
   ```

## Reproducing the results

### Rerun the notebooks

Each step folder in the diagram has one notebook. It reads the saved results, rebuilds the step's tables and figures,
and ends with checks against the saved numbers. No notebook calls a model. To run them all, in order:

```bash
uv run python v2/rerun_notebooks.py
```

It prints one line per notebook, like `01_universe/universe.ipynb  7/7 checks pass  (4 s)`, and takes a few
minutes. Every notebook should pass all its checks. The executed copies go to `rerun/`, so the committed notebooks
stay as they are. Some notebooks also save their figures in a new dated folder under `outputs-local/v2/` (nothing is
overwritten), and the script lists those folders at the end. To read one notebook at a time instead, choose `.venv`
as the kernel in VS Code or Jupyter and start with [`v2/00_overview.ipynb`](v2/00_overview.ipynb).

### Rebuild the report

The report is a Quarto book in [`site/`](site/). Every number in it is computed from a result file pinned by its
hash, so the check stops if a pinned file has changed.

```bash
uv run python site/scripts/check.py
uv run quarto render site
```

The report is then in `site/_site/index.html`. `uv run quarto preview site` serves it with live reload while you
edit.

### Rerun a model step

The notebooks and the report need no model; only new model answers do. The Claude steps (the company profiles, the
selector and the agent) run through [Claude Code](https://code.claude.com/docs/en/setup), and the tie-break judge
runs through the [Codex CLI](https://learn.chatgpt.com/docs/codex/cli). Install both and sign in. They run on your
subscription, so no API key is needed.

Every model script takes `--dry-run`, which writes the prompts without calling a model, so start there. For the
selector, for example:

```bash
uv run python v2/04_selection/scripts/cosine_then_llm.py --b3 --backend claude-cli --dry-run
```

Each step's README has its full commands. New runs go to `outputs-local/v2/` and never overwrite an earlier one.
[`v2/current.toml`](v2/current.toml) names the run behind each number, so a new run only counts once you change its
line there. If you're changing the code, read [`AGENTS.md`](AGENTS.md) first.

## Where everything is

The company list from Rational AI is in [`data-local/snapshots/`](data-local/snapshots/), and
[`data_manifest.json`](data_manifest.json) names the one in use. Each company's website text is in
[`outputs-local/website_scrape/page_text/`](outputs-local/website_scrape/page_text/). The company profiles the models
wrote are in [`facets.csv`](outputs-local/v1a/02_profiles/facets_sonnet/tables/facets.csv), with one JSON per company
in [`outputs-local/v1/facets_sonnet/profiles/`](outputs-local/v1/facets_sonnet/profiles/) and the traits in
[`outputs-local/v2/02_profiles/`](outputs-local/v2/02_profiles/). Each LLM prompt is written in its step's script
under a version name, and each run folder keeps the prompts as sent next to the answers. The general facet prompts,
which that run did not keep, were rebuilt into
[`facets_sonnet_prompts/`](outputs-local/v2/02_profiles/facets_sonnet_prompts/).

Each step's code is in the folder under its box in the diagram, every result is in `outputs-local/`, and the
report's source is in [`site/`](site/). [`PROJECT_STATE.md`](PROJECT_STATE.md) and [`conversations/`](conversations/)
record every decision, and [`v0/`](v0/README.md), [`v1/`](v1/README.md), [`v1a/`](v1a/README.md) and
[`pre-v0/`](pre-v0/README.md) are earlier rounds, kept as records.

## Where we left off

The method now: Our pinned agent checks each candidate comp against the same rubric our reviewers used, and a cheaper
selector, which reads a target's whole candidate list in one call, is the baseline. The report's
[Results](https://qual2cast.github.io/Qual2Cast/results.html) chapter has the numbers, and its
[Glossary](https://qual2cast.github.io/Qual2Cast/glossary.html) explains the terms.

Unfinished: [`v2/current.toml`](v2/current.toml) still names the baseline selector as current, so pinning the agent
there is still a team call. So are turning on the agent's fix for the Claude Code turn limit by default, and
re-scraping the 12 companies with no saved website text.

Next: cut the agent's cost, get a clean test on fresh labelled companies, and offer a second tier of comps where a
target has no direct peer ([Limits and next steps](https://qual2cast.github.io/Qual2Cast/limits.html#sec-next-steps)).

## Team and acknowledgements

Qual2Cast was built by nine of us in Columbia IEOR's industry capstone
([who did what](https://qual2cast.github.io/Qual2Cast/team.html)). Michael Chen was Qual2Cast's main project coordinator, and
Kethan Bethamcharla also acted as a stand-in project coordinator for the remainder of v2's development.

We thank our project mentor, Aziz Lookman, for bringing us this challenging and intriguing problem, and for guiding
us through every stage of the project! We also thank Professor Michael Robbins and our TA, Chanel Hu, for running the
course and making sure every team's project went smoothly.
