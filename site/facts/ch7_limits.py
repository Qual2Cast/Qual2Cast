"""Facts for Limits and next steps (limits.qmd). Pattern: see ch2_data.py.

Every number the chapter prints comes from a pinned file (pins/ch7.toml) or is re-exported from an earlier chapter,
so each number has one source:

1. Reviewer agreement on rubric v3 (06_labels/rubric_v3/scores): Cohen's kappa between the two reviewers per question.
2. The two halves of the labelled targets (09_analysis/selector_overlap/coverage_summary.csv): how many targets each
   half holds, how many have a direct peer on their B3 list at all, and the coverage a direct-only tool can reach.
3. The improvement ledger (09_analysis/progress/ledger.csv, append-only): the checking-half rows on the round 4
   label set, for the pinned selector, the second-look prompt and the agent.
4. The final check (10_final_holdout/final_check/setups_20261202/results_*): Barbara's named direct-peer pairs
   (part 1) and the holdout targets' coverage and valuation against "no matching" (part 2).
"""

from __future__ import annotations

import pandas as pd

from facts.ch1_intro import n_reviewers  # noqa: F401  (re-exported)
from facts.ch2_data import n_holdout, n_training, n_universe  # noqa: F401  (re-exported)
from facts.ch5_judging import bm_kappa_peer  # noqa: F401  (re-exported: Barbara's old form vs Matthew's rubric v2)
from facts.ch6_results import trait_r1_findings, trait_r2_findings  # noqa: F401  (re-exported)
from facts.common import fact, pinned


def _n(x) -> str:
    return f"{int(x):,}"


def _pct(x: float, digits: int = 0) -> str:
    return f"{100 * x:.{digits}f}%"


def _k(x: float) -> str:
    return f"{x:.2f}"


def _signed(x: float, digits: int = 1) -> str:
    return f"{x:+.{digits}f}".replace("-", "−")


# ---------------------------------------------------------------- 1. reviewer agreement, rubric v3
_ag = pd.read_csv(pinned("lim_agreement"), encoding="utf-8-sig").set_index("item")
agree_pairs = fact("agree_pairs", int(_ag.loc["direct", "pairs"]), _n(_ag.loc["direct", "pairs"]), source="lim_agreement")
agree_direct_kappa = fact("agree_direct_kappa", float(_ag.loc["direct", "kappa"]), _k(_ag.loc["direct", "kappa"]), source="lim_agreement")
agree_overall_kappa = fact("agree_overall_kappa", float(_ag.loc["overall_call", "kappa"]), _k(_ag.loc["overall_call", "kappa"]), source="lim_agreement")
agree_product_kappa = fact("agree_product_kappa", float(_ag.loc["same_product", "kappa"]), _k(_ag.loc["same_product", "kappa"]), source="lim_agreement")
agree_customers_kappa = fact("agree_customers_kappa", float(_ag.loc["same_customers", "kappa"]), _k(_ag.loc["same_customers", "kappa"]), source="lim_agreement")
agree_revenue_kappa = fact("agree_revenue_kappa", float(_ag.loc["same_revenue_model", "kappa"]), _k(_ag.loc["same_revenue_model", "kappa"]), source="lim_agreement")

# ---------------------------------------------------------------- 2. the two halves and what can be covered
_cov = pd.read_csv(pinned("lim_coverage"), encoding="utf-8-sig")
_half = _cov.drop_duplicates("half").set_index("half")      # targets and targets_with_direct are the same for every setup
assert _cov.groupby("half")[["targets", "targets_with_direct"]].nunique().eq(1).all().all()
tuning_targets = fact("tuning_targets", int(_half.loc["tuning", "targets"]), _n(_half.loc["tuning", "targets"]), source="lim_coverage")
checking_targets = fact("checking_targets", int(_half.loc["checking", "targets"]), _n(_half.loc["checking", "targets"]), source="lim_coverage")
labelled_split_targets = fact("labelled_split_targets", int(_half["targets"].sum()), _n(_half["targets"].sum()), source="lim_coverage")
_no_direct = int((_half["targets"] - _half["targets_with_direct"]).sum())
no_direct_targets = fact("no_direct_targets", _no_direct, _n(_no_direct), source="lim_coverage")
checking_no_direct = fact("checking_no_direct", int(_half.loc["checking", "targets"] - _half.loc["checking", "targets_with_direct"]),
                          _n(_half.loc["checking", "targets"] - _half.loc["checking", "targets_with_direct"]), source="lim_coverage")
checking_reachable = fact("checking_reachable", float(_half.loc["checking", "achievable_coverage"]),
                          _pct(_half.loc["checking", "achievable_coverage"]), source="lim_coverage")

# ---------------------------------------------------------------- 3. the checking half, round 4 labels (ledger)
_led = pd.read_csv(pinned("lim_ledger"), dtype={"split": str})
_chk = _led[_led["cohort"].eq("v3_r4_list") & _led["split"].eq("checking_half.txt")]
_pinned = _chk[_chk["profile"].eq("selector") & _chk["prompt_version"].eq("2026-11-04a")]
_second = _chk[_chk["profile"].eq("selector") & _chk["prompt_version"].eq("2026-12-02c")]
_agent = _chk[_chk["profile"].eq("agent_overall")]
assert len(_pinned) == 5 and len(_second) == 3 and len(_agent) == 1, "ledger rows for the checking half changed"

pinned_runs = fact("pinned_runs", len(_pinned), str(len(_pinned)), source="lim_ledger")
second_runs = fact("second_runs", len(_second), str(len(_second)), source="lim_ledger")
pinned_recall_lo = fact("pinned_recall_lo", float(_pinned["direct_recall_mean"].min()), _pct(_pinned["direct_recall_mean"].min()), source="lim_ledger")
pinned_recall_hi = fact("pinned_recall_hi", float(_pinned["direct_recall_mean"].max()), _pct(_pinned["direct_recall_mean"].max()), source="lim_ledger")
pinned_precision_lo = fact("pinned_precision_lo", float(_pinned["direct_precision_mean"].min()), _pct(_pinned["direct_precision_mean"].min()), source="lim_ledger")
pinned_precision_hi = fact("pinned_precision_hi", float(_pinned["direct_precision_mean"].max()), _pct(_pinned["direct_precision_mean"].max()), source="lim_ledger")
second_precision = fact("second_precision", float(_second["direct_precision_mean"].mean()), _pct(_second["direct_precision_mean"].mean()), source="lim_ledger")
second_recall = fact("second_recall", float(_second["direct_recall_mean"].mean()), _pct(_second["direct_recall_mean"].mean()), source="lim_ledger")
agent_precision = fact("agent_precision", float(_agent["direct_precision_mean"].iloc[0]), _pct(_agent["direct_precision_mean"].iloc[0]), source="lim_ledger")
agent_recall = fact("agent_recall", float(_agent["direct_recall_mean"].iloc[0]), _pct(_agent["direct_recall_mean"].iloc[0]), source="lim_ledger")
agent_coverage = fact("agent_coverage", float(_agent["coverage"].iloc[0]), _pct(_agent["coverage"].iloc[0]), source="lim_ledger")

# ---------------------------------------------------------------- 4. the final check
_p1 = pd.read_csv(pinned("lim_holdout_part1"))
named_yes = fact("named_yes", int(_p1["yes_pairs"].iloc[0]), _n(_p1["yes_pairs"].iloc[0]), source="lim_holdout_part1")
named_no = fact("named_no", int(_p1["no_pairs"].iloc[0]), _n(_p1["no_pairs"].iloc[0]), source="lim_holdout_part1")
_sel1 = _p1[_p1["setup"].str.startswith("selector")]
assert (_sel1["yes_kept"] == _sel1["yes_pairs"]).all(), "a selector run missed a named direct peer; rewrite the sentence"
named_no_kept_lo = fact("named_no_kept_lo", int(_sel1["no_kept"].min()), _n(_sel1["no_kept"].min()), source="lim_holdout_part1")
named_no_kept_hi = fact("named_no_kept_hi", int(_sel1["no_kept"].max()), _n(_sel1["no_kept"].max()), source="lim_holdout_part1")
_ag1 = _p1[_p1["setup"].eq("Fiona's agent")].iloc[0]
agent_named_yes_kept = fact("agent_named_yes_kept", int(_ag1["yes_kept"]), _n(_ag1["yes_kept"]), source="lim_holdout_part1")
agent_named_no_kept = fact("agent_named_no_kept", int(_ag1["no_kept"]), _n(_ag1["no_kept"]), source="lim_holdout_part1")

_hc = pd.read_csv(pinned("lim_holdout_coverage")).set_index("setup")
holdout_targets = fact("holdout_targets", int(_hc["targets_with_list"].iloc[0]), _n(_hc["targets_with_list"].iloc[0]), source="lim_holdout_coverage")
holdout_pairs = fact("holdout_pairs", int(_hc["list_pairs"].iloc[0]), _n(_hc["list_pairs"].iloc[0]), source="lim_holdout_coverage")
holdout_cov_pinned = fact("holdout_cov_pinned", int(_hc.loc["selector 04a (pinned)", "targets_with_kept"]), _n(_hc.loc["selector 04a (pinned)", "targets_with_kept"]), source="lim_holdout_coverage")
holdout_cov_second = fact("holdout_cov_second", int(_hc.loc["selector 02c", "targets_with_kept"]), _n(_hc.loc["selector 02c", "targets_with_kept"]), source="lim_holdout_coverage")
holdout_cov_agent = fact("holdout_cov_agent", int(_hc.loc["Fiona's agent", "targets_with_kept"]), _n(_hc.loc["Fiona's agent", "targets_with_kept"]), source="lim_holdout_coverage")

_hv = pd.read_csv(pinned("lim_holdout_valuation")).set_index("comp rule")


def _err(rule: str) -> str:
    return f"{_hv.loc[rule, 'median abs % error']:.1f}%"


def _gain(rule: str) -> str:
    return f"{_signed(_hv.loc[rule, 'gain on baseline'])} pp"


def _gain_ci(rule: str) -> str:
    return f"{_signed(_hv.loc[rule, 'gain 2.5%'])} to {_signed(_hv.loc[rule, 'gain 97.5%'])} pp"


_src = "lim_holdout_valuation"
holdout_err_no_matching = fact("holdout_err_no_matching", float(_hv.loc["no matching", "median abs % error"]), _err("no matching"), source=_src)
holdout_err_b3 = fact("holdout_err_b3", float(_hv.loc["B3 (median)", "median abs % error"]), _err("B3 (median)"), source=_src)
holdout_gain_b3 = fact("holdout_gain_b3", float(_hv.loc["B3 (median)", "gain on baseline"]), _gain("B3 (median)"), source=_src)
holdout_gain_b3_ci = fact("holdout_gain_b3_ci", (float(_hv.loc["B3 (median)", "gain 2.5%"]), float(_hv.loc["B3 (median)", "gain 97.5%"])), _gain_ci("B3 (median)"), source=_src)
_r2 = "selector 02c: kept, else B3 median"
holdout_err_second = fact("holdout_err_second", float(_hv.loc[_r2, "median abs % error"]), _err(_r2), source=_src)
holdout_gain_second_ci = fact("holdout_gain_second_ci", (float(_hv.loc[_r2, "gain 2.5%"]), float(_hv.loc[_r2, "gain 97.5%"])), _gain_ci(_r2), source=_src)
_ra = "Fiona's agent: kept, else B3 median"
holdout_err_agent = fact("holdout_err_agent", float(_hv.loc[_ra, "median abs % error"]), _err(_ra), source=_src)
holdout_gain_agent_ci = fact("holdout_gain_agent_ci", (float(_hv.loc[_ra, "gain 2.5%"]), float(_hv.loc[_ra, "gain 97.5%"])), _gain_ci(_ra), source=_src)
# every rule's interval on the gain includes zero: the sentence that says so is guarded here
_gains = _hv.dropna(subset=["gain 2.5%"])
assert ((_gains["gain 2.5%"] <= 0) & (_gains["gain 97.5%"] >= 0)).all(), "a rule's gain interval clears zero; rewrite the sentence"
