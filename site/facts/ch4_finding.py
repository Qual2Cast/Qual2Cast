"""Facts for Finding comps (finding.qmd). Pattern: see ch2_data.py.

Three steps, each from its saved run (the runs v2/current.toml names):
  - B3 list (03_retrieval): every training target's comp list, "mutual top 10, topped up to 3".
  - Selector (04_selection): Sonnet keeps or drops each B3 comp, one call per target, all 373 training targets.
  - Agent grade (05_agent_grading): grades 0/1/2 per pair, on the 293 B3 pairs of the 45 reviewed targets only.
The agent did not run after the selector: both read the same B3 list. So "kept by the selector" and "graded >= 1
by the agent" are compared on the same 293 pairs (fig_filter_keeps), not chained as a funnel.

The "how we got here" box: v0's four comp-choosing routes on the 160 holdout targets (the v0 holdout, not the locked
final holdout), compared on the 107 targets every route covers, by median absolute % error of EV/EBITDA.
"""

from __future__ import annotations

import json

import matplotlib.pyplot as plt
import pandas as pd

from facts.common import fact, pinned


def _n(x) -> str:
    return f"{int(x):,}"


def _pct(x: float, digits: int = 1) -> str:
    return f"{100 * x:.{digits}f}%"


def _signed(x: float, digits: int = 1) -> str:
    return f"{x:+.{digits}f}".replace("-", "−")


# ---------------------------------------------------------------- B3 list (03_retrieval)
_cand = pd.read_csv(pinned("b3_candidates"), dtype={"target": str, "comp": str})
_b3 = _cand[_cand["selected"]]
_per_target_top = _cand.groupby("target").size()
_per_target = _b3.groupby("target").size()
assert _per_target_top.nunique() == 1, "every target's candidate list should have the same length (k)"

b3_targets = fact("b3_targets", _b3["target"].nunique(), _n(_b3["target"].nunique()), source="b3_candidates")
b3_pairs = fact("b3_pairs", len(_b3), _n(len(_b3)), source="b3_candidates")
b3_k = fact("b3_k", int(_per_target_top.iloc[0]), str(int(_per_target_top.iloc[0])), source="b3_candidates")
b3_min_comps = fact("b3_min_comps", int(_per_target.min()), str(int(_per_target.min())), source="b3_candidates")
b3_median_comps = fact("b3_median_comps", float(_per_target.median()), f"{_per_target.median():g}",
                       source="b3_candidates")
b3_pairs_topped_up = fact("b3_pairs_topped_up", int(_b3["topped_up"].sum()), _n(_b3["topped_up"].sum()),
                          source="b3_candidates")

# ---------------------------------------------------------------- why v0's similarity (B0) was replaced
# v1 similarity_methods.ipynb sections 2 and 9 (run 20261104T075557Z): B0 on the Haiku fills v0 used, over the facets
# of v0's similarity (company size was never in it: v0/candidates.py SIMILARITY_FACETS). "Top-10 pairs" are each
# training target's one-way top 10 under B0. Wendy's 20 comps are its reviewed comps (golden set round 1, pooled from
# v0's four routes), not its candidate list. On the current Sonnet fills (v2/03_retrieval/retrieval.ipynb 3.4) the
# shares differ and Wendy's primary services is no longer "none".
_WORDS = {10: "ten", 11: "eleven", 12: "twelve"}
_diag = pd.read_csv(pinned("b0_diagnostics")).set_index("facet")
_none_top10 = _diag["% B0 top-10 pairs both none"] / 100
_none_firms = _diag["% none"] / 100
_labels = _diag["top label"].dropna().str.extract(r"^(?P<label>.+) \((?P<share>\d+)%\)$").set_index("label")["share"]

b0_facets = fact("b0_facets", len(_diag), _WORDS[len(_diag)], source="b0_diagnostics")
b0_none_top10_f2 = fact("b0_none_top10_f2", float(_none_top10["F2 primary products"]),
                        _pct(_none_top10["F2 primary products"], 0), source="b0_diagnostics")
b0_none_top10_f3 = fact("b0_none_top10_f3", float(_none_top10["F3 primary services"]),
                        _pct(_none_top10["F3 primary services"], 0), source="b0_diagnostics")
b0_none_firms_f2 = fact("b0_none_firms_f2", float(_none_firms["F2 primary products"]),
                        _pct(_none_firms["F2 primary products"], 0), source="b0_diagnostics")
b0_none_firms_f3 = fact("b0_none_firms_f3", float(_none_firms["F3 primary services"]),
                        _pct(_none_firms["F3 primary services"], 0), source="b0_diagnostics")
_LABEL_FACTS = {}
for _label, _short in [("B2B", "b2b"), ("global", "global"), ("medium", "medium"), ("direct sales", "direct_sales")]:
    _LABEL_FACTS[f"b0_label_{_short}"] = fact(f"b0_label_{_short}", int(_labels[_label]) / 100,
                                              f"{int(_labels[_label])}%", source="b0_diagnostics")
globals().update(_LABEL_FACTS)

_wen = pd.read_csv(pinned("b0_wen_by_facet"))
_wen_none = _wen["F3 primary services"].sub(1).abs().lt(1e-6)          # cosine 1.00: both texts are "none"
b0_none_score = fact("b0_none_score", float(_wen.loc[_wen_none, "F3 primary services"].min()),
                     f"{_wen.loc[_wen_none, 'F3 primary services'].min():.2f}", source="b0_wen_by_facet")
wen_reviewed = fact("wen_reviewed", len(_wen), str(len(_wen)), source="b0_wen_by_facet")
wen_none_f3 = fact("wen_none_f3", int(_wen_none.sum()), str(int(_wen_none.sum())), source="b0_wen_by_facet")
wen_none_f3_not_peer = fact("wen_none_f3_not_peer", int((_wen_none & _wen["grade"].eq(0)).sum()),
                            str(int((_wen_none & _wen["grade"].eq(0)).sum())), source="b0_wen_by_facet")

# ---------------------------------------------------------------- experiment: FAME-inspired method 2 (v1)
# v1 similarity_methods.ipynb (same run): method 2 = facets as heads, a fixed-rule gate per target (information x
# sharpness), ";"-piece best-match scoring; nothing trained. Against method 1 = B3 on the same Haiku fills (v1's B3,
# not today's Sonnet + sub-sector list). Golden set: PCTY and WEN, reviewers' majority. Sol: GPT grades on the
# holdout targets, an alternative check the team did not use for decisions.
FAME_M1, FAME_M2, FAME_B0 = "B3: + TF-IDF blend = method 1", "M2: gate + pieces = method 2", "B0 one-way (v0)"
_rm = pd.read_csv(pinned("fame_reviewer_metrics")).groupby("method")[["good total", "good listed", "non-comps listed"]].sum()
_sol = pd.read_csv(pinned("fame_sol_metrics")).set_index("method")
assert _rm.loc[FAME_M1, "good total"] == _rm.loc[FAME_M2, "good total"]

fame_good_total = fact("fame_good_total", int(_rm.loc[FAME_M2, "good total"]), str(int(_rm.loc[FAME_M2, "good total"])),
                       source="fame_reviewer_metrics")
fame_good_m1 = fact("fame_good_m1", int(_rm.loc[FAME_M1, "good listed"]), str(int(_rm.loc[FAME_M1, "good listed"])),
                    source="fame_reviewer_metrics")
fame_good_m2 = fact("fame_good_m2", int(_rm.loc[FAME_M2, "good listed"]), str(int(_rm.loc[FAME_M2, "good listed"])),
                    source="fame_reviewer_metrics")
fame_noncomps_b0 = fact("fame_noncomps_b0", int(_rm.loc[FAME_B0, "non-comps listed"]),
                        str(int(_rm.loc[FAME_B0, "non-comps listed"])), source="fame_reviewer_metrics")
fame_noncomps_m1 = fact("fame_noncomps_m1", int(_rm.loc[FAME_M1, "non-comps listed"]),
                        str(int(_rm.loc[FAME_M1, "non-comps listed"])), source="fame_reviewer_metrics")
fame_noncomps_m2 = fact("fame_noncomps_m2", int(_rm.loc[FAME_M2, "non-comps listed"]),
                        str(int(_rm.loc[FAME_M2, "non-comps listed"])), source="fame_reviewer_metrics")
fame_sol_targets = fact("fame_sol_targets", int(_sol.loc[FAME_M1, "targets with a graded comp listed"]),
                        _n(_sol.loc[FAME_M1, "targets with a graded comp listed"]), source="fame_sol_metrics")
_FAME_SOL = {}
for _m, _short in [(FAME_B0, "b0"), (FAME_M1, "m1"), (FAME_M2, "m2")]:
    _p = float(_sol.loc[_m, "precision@10"])
    _FAME_SOL[f"fame_sol_precision_{_short}"] = fact(f"fame_sol_precision_{_short}", _p, f"{_p:.2f}",
                                                     source="fame_sol_metrics")
    _d = float(_sol.loc[_m, "Sol-direct comps found"])
    _FAME_SOL[f"fame_sol_direct_found_{_short}"] = fact(f"fame_sol_direct_found_{_short}", _d, _pct(_d, 0),
                                                        source="fame_sol_metrics")
globals().update(_FAME_SOL)

# Method 2's gate per target and facet (gates.csv) against the information weight B3 also uses: each target's
# information on a facet as a share of its total over the facets it has (a "none" facet gets no gate, as in method 2).
_gates = pd.read_csv(pinned("fame_gates"), index_col=0)
_info = pd.read_csv(pinned("fame_information"), index_col=0).where(_gates.notna())
_sharp = pd.read_csv(pinned("fame_sharpness"), index_col=0).where(_gates.notna())
_info_share = _info.div(_info.sum(axis=1), axis=0)
_cells = _gates.notna()
_corr = float(pd.Series(_gates[_cells].stack().values).corr(pd.Series(_info_share[_cells].stack().values)))
_gap = float((_gates - _info_share).abs().stack().mean())
fame_gate_info_corr = fact("fame_gate_info_corr", _corr, f"{_corr:.2f}", source="fame_gates+fame_information")
fame_gate_info_gap = fact("fame_gate_info_gap", _gap, f"{100 * _gap:.1f} points",
                          source="fame_gates+fame_information")
fame_sharpness_range = fact("fame_sharpness_range", (float(_sharp.mean().min()), float(_sharp.mean().max())),
                            f"{_sharp.mean().min():.1f} to {_sharp.mean().max():.1f}", source="fame_sharpness")

FAME_NAMES = {FAME_B0: "v0: plain cosine, top 10", FAME_M1: "B3 (method 1)", FAME_M2: "FAME-style (method 2)"}


def tbl_fame_golden() -> pd.DataFrame:
    """The reviewed comps of PCTY and WEN (golden set round 1, reviewers' majority) on each method's list."""
    r = pd.read_csv(pinned("fame_reviewer_metrics"))
    r = r[r["method"].isin(FAME_NAMES)].copy()
    r["method"] = pd.Categorical(r["method"].map(FAME_NAMES), list(FAME_NAMES.values()), ordered=True)
    r = r.sort_values(["method", "target"])
    return pd.DataFrame({
        "method": r["method"].astype(str), "target": r["target"], "comps listed": r["listed"],
        "good comps listed": [f"{a} of {b}" for a, b in zip(r["good listed"], r["good total"])],
        "direct comps listed": [f"{a} of {b}" for a, b in zip(r["direct listed"], r["direct total"])],
        "non-comps listed": r["non-comps listed"], "precision@10": r["precision@10"], "NDCG@10": r["NDCG@10"]})


def tbl_fame_sol() -> pd.DataFrame:
    """Sol's grades on the holdout targets (a second check, not used for decisions)."""
    s = pd.read_csv(pinned("fame_sol_metrics")).set_index("method").loc[list(FAME_NAMES)]
    return pd.DataFrame({
        "method": [FAME_NAMES[m] for m in s.index], "targets": s["targets with a graded comp listed"].values,
        "precision@10": s["precision@10"].values,
        "Sol-direct comps listed": (100 * s["Sol-direct comps found"]).round(1).map("{:.1f}%".format).values,
        "Sol non-comps listed, per target": s["Sol non-comps listed (mean)"].values})


def tbl_fame_gates() -> pd.DataFrame:
    """Per facet, method 2's mean gate next to the facet's mean share of information, and its mean sharpness."""
    t = pd.DataFrame({"gate (method 2)": _gates.mean(), "information share": _info_share.mean(),
                      "sharpness (SD)": _sharp.mean()}).sort_values("gate (method 2)", ascending=False)
    t.index = [n.replace("_", " ") for n in t.index]
    for c in ("gate (method 2)", "information share"):
        t[c] = (100 * t[c]).round(1).map("{:.1f}%".format)
    return t.rename_axis("facet").reset_index()

# ---------------------------------------------------------------- experiment: Barbara's C/S/E ranking (v1, v1a)
# The agent (prompt 2026-11-05b, --facet-scores) scored 11 facets 0/25/50/75/100 in the same answer as its grade;
# agent_ranking.py turned them into coverage C, observed similarity S and evidence points E (Barbara's standard,
# policy v3.1, marked PROPOSED_NOT_APPLIED_TO_LEGACY_SCORES). Run ranking_45targets_sonnet/ranking/20261113T060740Z:
# 293 B3 pairs of the 45 reviewed targets, scored on Barbara's own labels (peer = label >= 1). Review:
# v1a/05_agent_grading/GRADING_REVIEW.md ("Barbara's ranking").
_cse_eval = json.loads(pinned("cse_eval").read_text(encoding="utf-8"))
_cse = pd.read_csv(pinned("cse_ranking"), dtype={"target": str, "comp": str})
_policy = json.loads(pinned("cse_policy").read_text(encoding="utf-8"))
_cse_threshold = float(_policy["coverage_threshold"]["overall"])
_cse_score = pd.to_numeric(_cse["score"], errors="coerce")
assert _cse_eval["eval"]["pairs"] == len(_cse)

cse_facets = fact("cse_facets", len(_cse_eval["weights_points"]), str(len(_cse_eval["weights_points"])),
                  source="cse_eval")
cse_pairs = fact("cse_pairs", len(_cse), _n(len(_cse)), source="cse_ranking")
cse_coverage_threshold = fact("cse_coverage_threshold", _cse_threshold, f"{_cse_threshold:g}%", source="cse_policy")
cse_mean_coverage = fact("cse_mean_coverage", float(_cse["coverage"].mean()), f"{_cse['coverage'].mean():.1f}%",
                         source="cse_ranking")
cse_pairs_covered = fact("cse_pairs_covered", int((_cse["coverage"] >= _cse_threshold).sum()),
                         _n((_cse["coverage"] >= _cse_threshold).sum()), source="cse_ranking+cse_policy")
# Spearman's rank correlation as Pearson on average ranks (the same number pandas' method="spearman" gives), so the
# site's light environment (uv sync --only-group site) needs no scipy.
_rho = float(_cse["observed_similarity"].rank().corr(_cse_score.rank()))
cse_s_grade_corr = fact("cse_s_grade_corr", _rho, f"{_rho:.2f}", source="cse_ranking")
_CSE_FACTS = {}
for _g in (0, 1, 2):
    _m = float(_cse.loc[_cse_score.eq(_g), "observed_similarity"].median())
    _CSE_FACTS[f"cse_s_median_grade{_g}"] = fact(f"cse_s_median_grade{_g}", _m, f"{_m:.0f}", source="cse_ranking")
CSE_ORDERS = {"final (agent, then S)": ("final", "agent grade, then S (Barbara's order)"),
              "agent_0_1_2": ("grade", "agent grade alone"), "S": ("s", "S alone"), "B3": ("b3", "B3 similarity"),
              "E": ("e", "E alone (her full score)")}
_cse_k3 = _cse_eval["eval"]["by_k"]["3"]
for _key, (_short, _) in CSE_ORDERS.items():
    _a = float(_cse_k3[_key]["pairwise_accuracy"])
    _CSE_FACTS[f"cse_acc_{_short}"] = fact(f"cse_acc_{_short}", _a, _pct(_a), source="cse_eval")
globals().update(_CSE_FACTS)


def tbl_cse_orders() -> pd.DataFrame:
    """How well each score orders Barbara's peers above her non-peers, and peers in each target's top 3."""
    rows = []
    for key, (_, name) in CSE_ORDERS.items():
        r = _cse_k3[key]
        rows.append({"order by": name, "pairwise accuracy": f"{100 * r['pairwise_accuracy']:.1f}%",
                     "peers in the top 3": f"{r['peers_in_top_k']} of {r['slots']}",
                     "precision@3": r["precision_at_k"]})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- selector (04_selection), all training targets
_judg = pd.read_csv(pinned("sel_judgments"), dtype={"target": str, "comp": str})
_judged = _b3.merge(_judg[["target", "comp", "score"]], on=["target", "comp"], how="left")
assert _judged["score"].notna().all(), "the selector judged every B3 pair"
_kept = _judged[_judged["score"] == 1]
_kept_per_target = _judged.groupby("target")["score"].sum()

sel_kept_pairs = fact("sel_kept_pairs", len(_kept), _n(len(_kept)), source="b3_candidates+sel_judgments")
sel_keep_rate = fact("sel_keep_rate", len(_kept) / len(_judged), _pct(len(_kept) / len(_judged)),
                     source="b3_candidates+sel_judgments")
sel_targets_kept = fact("sel_targets_kept", int((_kept_per_target > 0).sum()), _n((_kept_per_target > 0).sum()),
                        source="b3_candidates+sel_judgments")
sel_targets_no_comp = fact("sel_targets_no_comp", int((_kept_per_target == 0).sum()),
                           _n((_kept_per_target == 0).sum()), source="b3_candidates+sel_judgments")

# ---------------------------------------------------------------- agent grade (05_agent_grading), 45 reviewed targets
_v = pd.read_csv(pinned("agent_verdicts"), dtype={"target": str, "comp": str})
_cfg = json.loads(pinned("agent_config").read_text(encoding="utf-8"))
assert _v["status"].eq("ok").all(), "every agent call finished"
_grade = pd.to_numeric(_v["score"], errors="coerce")

agent_targets = fact("agent_targets", _v["target"].nunique(), _n(_v["target"].nunique()), source="agent_verdicts")
agent_pairs = fact("agent_pairs", len(_v), _n(len(_v)), source="agent_verdicts")
agent_grade2 = fact("agent_grade2", int((_grade == 2).sum()), _n((_grade == 2).sum()), source="agent_verdicts")
agent_grade1 = fact("agent_grade1", int((_grade == 1).sum()), _n((_grade == 1).sum()), source="agent_verdicts")
agent_grade0 = fact("agent_grade0", int((_grade == 0).sum()), _n((_grade == 0).sum()), source="agent_verdicts")
agent_insufficient = fact("agent_insufficient", int(_grade.isna().sum()), _n(_grade.isna().sum()),
                          source="agent_verdicts")
agent_ge1 = fact("agent_ge1", int((_grade >= 1).sum()), _n((_grade >= 1).sum()), source="agent_verdicts")
agent_pairs_lookup = fact("agent_pairs_lookup", int((_v["lookups"] > 0).sum()), _n((_v["lookups"] > 0).sum()),
                          source="agent_verdicts")
agent_share_lookup = fact("agent_share_lookup", float((_v["lookups"] > 0).mean()), _pct((_v["lookups"] > 0).mean()),
                          source="agent_verdicts")
agent_max_steps = fact("agent_max_steps", int(_cfg["max_steps"]), str(int(_cfg["max_steps"])), source="agent_config")

# the selector on the same 293 pairs the agent graded (same B3 pairs: the full lists of the 45 reviewed targets)
_same = _v[["target", "comp"]].merge(_judged[["target", "comp", "score"]], on=["target", "comp"], how="left")
assert len(_same) == len(_v) and _same["score"].notna().all()
assert len(_b3[_b3["target"].isin(_v["target"])]) == len(_v), "the agent graded the full B3 lists of its targets"
sel_kept_on_agent_pairs = fact("sel_kept_on_agent_pairs", int((_same["score"] == 1).sum()),
                               _n((_same["score"] == 1).sum()), source="agent_verdicts+sel_judgments")


FIG_SIZE_42 = (6.5, 3.2)   # section 4.2's two charts, smaller than the notebook's 10 x 4 (Michael, 2026-12-04)


def fig_filter_keeps():
    """Pairs each filter keeps, on the same B3 pairs of the reviewed targets (bar style from
    v2/05_agent_grading/agent_grading.ipynb section 3.4, the outcomes chart)."""
    counts = pd.Series({"B3 list": agent_pairs.value, "Selector keeps": sel_kept_on_agent_pairs.value,
                        "Agent grade ≥ 1": agent_ge1.value, "Agent grade 2": agent_grade2.value}, name="pairs")
    fig, ax = plt.subplots(figsize=FIG_SIZE_42)
    bars = ax.bar(counts.index, counts.values, color="slategray")
    ax.bar_label(bars, padding=3)
    ax.set(ylabel="Number of pairs")
    ax.set_ylim(0, max(counts.max() * 1.15, 1))
    fig.text(0.01, 0.01, f"Source: B3 list, selector judgments and ranking_45targets_sonnet/verdicts.csv; "
                         f"the {agent_pairs.value} B3 pairs of the {agent_targets.value} reviewed targets", fontsize=7,
             wrap=True)
    fig.tight_layout(rect=(0, .1, 1, 1))
    return fig


def fig_agent_outcomes():
    """Agent grade counts. Code from v2/05_agent_grading/agent_grading.ipynb section 3.4 (cell "v1
    peer_evaluation.ipynb section 7.2"), nearly verbatim: the title (it typed the pair count) is left to the caption
    and nothing is saved to disk."""
    pair_results = pd.read_csv(pinned("agent_verdicts"), dtype={"target": str, "comp": str})
    pair_results["judge_score"] = pd.to_numeric(pair_results["score"], errors="coerce")
    ok = pair_results["status"].eq("ok")
    graded_results = pair_results.loc[ok & pair_results.judge_score.notna()].copy()
    total = len(pair_results)
    score_counts = graded_results.judge_score.value_counts().reindex([0, 1, 2], fill_value=0)
    insufficient = int((ok & pair_results.judge_score.isna()).sum())
    failed = int((~ok).sum())

    outcome_counts = pd.Series([*score_counts.tolist(), insufficient, failed],
                               index=["0: Not peer", "1: Adjacent", "2: Direct", "Insufficient\nevidence",
                                      "Failed /\ninvalid"],
                               name="pairs")
    fig, ax = plt.subplots(figsize=FIG_SIZE_42)
    bars = ax.bar(outcome_counts.index, outcome_counts.values, color="slategray")
    ax.bar_label(bars, padding=3)
    ax.set(xlabel="Outcome", ylabel="Number of pairs")
    ax.set_ylim(0, max(outcome_counts.max() * 1.15, 1))
    fig.text(0.01, 0.01, f"Source: ranking_45targets_sonnet/verdicts.csv; all {total} pairs", fontsize=7)
    fig.tight_layout(rect=(0, .05, 1, 1))
    return fig


# ---------------------------------------------------------------- "how we got here": v0's four routes
# The four routes as named in v0/holdout_evaluation.py (route_common_support.csv). Paired change there = a route's
# absolute % error minus cosine's, per common target (positive = worse than cosine); its 95% interval is a bootstrap
# of the median. v0_paired_change_range is the union of the three other routes' intervals; v0_routes_differing counts
# the routes whose interval excludes 0 (in either direction).
V0_ROUTES = ["cosine z >= 2, weighted mean", "cosine then LLM, weighted mean", "LLM direct, mean",
             "LLM then cosine, weighted mean"]
V0_REFERENCE = "cosine z >= 2, weighted mean"
V0_NO_MATCHING = "no matching, training-pool median"

_te = pd.read_csv(pinned("v0_target_errors"), dtype={"target": str})
_te = _te.dropna(subset=["estimate"])
_common = set.intersection(*(set(_te.loc[_te["method"] == r, "target"]) for r in V0_ROUTES))
_ape = _te[_te["target"].isin(_common)].assign(ape=lambda d: d["error %"].abs()).groupby("method")["ape"].median()
_routes_ape = _ape[V0_ROUTES]
_support = pd.read_csv(pinned("v0_route_support")).set_index("method")
_others = _support.drop(index=V0_REFERENCE)
_excl0 = ((_others["paired change 95% low"] > 0) | (_others["paired change 95% high"] < 0)).sum()

v0_routes = fact("v0_routes", len(V0_ROUTES), str(len(V0_ROUTES)), source="v0_target_errors")
v0_holdout_targets = fact("v0_holdout_targets", _te["target"].nunique(), _n(_te["target"].nunique()),
                          source="v0_target_errors")
v0_common_targets = fact("v0_common_targets", len(_common), _n(len(_common)), source="v0_target_errors")
v0_err_no_matching = fact("v0_err_no_matching", float(_ape[V0_NO_MATCHING]), f"{_ape[V0_NO_MATCHING]:.1f}%",
                          source="v0_target_errors")
v0_err_routes_range = fact("v0_err_routes_range", (float(_routes_ape.min()), float(_routes_ape.max())),
                           f"{_routes_ape.min():.1f}% to {_routes_ape.max():.1f}%", source="v0_target_errors")
v0_paired_change_range = fact(
    "v0_paired_change_range",
    (float(_others["paired change 95% low"].min()), float(_others["paired change 95% high"].max())),
    f"{_signed(_others['paired change 95% low'].min())} to {_signed(_others['paired change 95% high'].max())} pp",
    source="v0_route_support")
v0_routes_differing = fact("v0_routes_differing", int(_excl0), f"{int(_excl0)} of {len(_others)}",
                          source="v0_route_support")


# ---------------------------------------------------------------- the selector's noise band, rules and votes
# v2/09_analysis/selector_overlap.ipynb sections 2-4, from the tables it saves (selector_overlap.py baseline, rules,
# votes). Tuning half unless a column says checking. Shown with facts.common.md.
_unchanged_runs = pd.read_csv(pinned("so_baseline"), encoding="utf-8-sig").query("kind == 'unchanged'")["run"].nunique()
noise_runs = fact("noise_runs", int(_unchanged_runs), str(int(_unchanged_runs)), source="so_baseline")

# The band itself: direct F1 of the unchanged runs, per half; the rules and votes against it (tuning half).
_band = pd.read_csv(pinned("so_baseline"), encoding="utf-8-sig").query("kind == 'unchanged'")
_BAND = {}
for _h, _half in (("tun", "tuning"), ("chk", "checking")):
    _f1 = _band.loc[_band["half"].eq(_half), "direct_f1"]
    _BAND[f"noise_f1_{_h}_range"] = fact(f"noise_f1_{_h}_range", (float(_f1.min()), float(_f1.max())),
                                         f"{_f1.min():.3f} to {_f1.max():.3f}", source="so_baseline")
    _BAND[f"noise_f1_{_h}_best"] = fact(f"noise_f1_{_h}_best", float(_f1.max()), f"{_f1.max():.3f}", source="so_baseline")
globals().update(_BAND)

_rs = pd.read_csv(pinned("so_rules_summary"), encoding="utf-8-sig")
_best_rule = _rs.loc[_rs["d_f1_mean"].idxmax()]
rules_tested = fact("rules_tested", len(_rs), str(len(_rs)), source="so_rules_summary")
rules_beat_all = fact("rules_beat_all", int(_rs["beats_every_run"].sum()), str(int(_rs["beats_every_run"].sum())),
                      source="so_rules_summary")
rules_best_gain = fact("rules_best_gain", float(_best_rule["d_f1_mean"]), f"{_best_rule['d_f1_mean']:+.3f}",
                       source="so_rules_summary")

_vs = pd.read_csv(pinned("so_votes"), encoding="utf-8-sig").query("set == 'unchanged'")
_best_vote = _vs.loc[_vs["direct_f1"].idxmax()]
votes_best_min = fact("votes_best_min", int(_best_vote["min_votes"]), str(int(_best_vote["min_votes"])), source="so_votes")
votes_best_f1 = fact("votes_best_f1", float(_best_vote["direct_f1"]), f"{_best_vote['direct_f1']:.3f}", source="so_votes")


def tbl_noise_band() -> pd.DataFrame:
    """Section 2: the five unchanged runs of prompt 2026-11-04a, per half."""
    b = pd.read_csv(pinned("so_baseline"), encoding="utf-8-sig")
    u = b[b["kind"].eq("unchanged")]
    t = u.pivot_table(index="run", columns="half", values=["direct_precision", "direct_recall", "direct_f1", "peer_recall"])
    t.columns = [f"{m}: {h}" for m, h in t.columns]
    return t.reset_index()


RULE_NAMES = {"add_rank_le": "also keep B3 rank <= {:g}", "add_sim_ge": "also keep similarity >= {:.3f}",
              "drop_rank_gt": "drop B3 rank > {:g}", "drop_sim_lt": "drop similarity < {:.3f}",
              "fill_empty_rank1": "no keeps: keep B3 rank 1"}


def tbl_rules() -> pd.DataFrame:
    """Section 3: each rule's change in direct F1 against the same run without it (rules_summary.csv)."""
    r = pd.read_csv(pinned("so_rules_summary"), encoding="utf-8-sig")
    r.insert(0, "rule ", [RULE_NAMES[a].format(x) for a, x in zip(r["rule"], r["x"])])
    return r.drop(columns=["rule", "x"]).rename(columns={"rule ": "rule"})


def tbl_votes() -> pd.DataFrame:
    """Section 4: keep a pair when at least min_votes runs keep it (votes.csv)."""
    v = pd.read_csv(pinned("so_votes"), encoding="utf-8-sig")
    return v[["set", "runs", "min_votes", "kept", "direct_precision", "direct_recall", "direct_f1", "beats_every_single"]]
