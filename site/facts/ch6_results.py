"""Facts for Results (results.qmd). Pattern: see ch2_data.py.

1. Improvement ledger (v2/09_analysis/PROGRESS.md): latest.csv, one row per profile, label set and split. The facts
   read the rows for LEDGER_COHORT and LEDGER_SPLIT: change these two lines (and re-pin) when the rubric v3 consensus
   rows and the checking-half split are recorded. Precision and recall are target means (the ledger's headline).
2. Trait X-learner (v2/09_analysis/PREREG_TRAITS.md, PREREG_TRAITS_R2.md): the pinned runs in v2/current.toml
   [analysis.trait_uplift] (round 1) and [analysis.trait_uplift_r2] (round 2); lift on all pairs with its 95% refit-
   bootstrap interval; a "finding" passes Benjamini-Hochberg at q = 0.10 within its round.
3. Valuation, once, as context (v2/08_valuation/valuation.ipynb section 3.2): on the training targets where the
   selector kept a comp, median absolute % error of the median comp EV/EBITDA vs the actual multiple, with "no
   matching" (median of every other training firm) as the reference. Functions below are copied from
   v2/08_valuation/scripts/valuation.py (which imports the v2 path setup, so it is not imported here).
4. Coverage and precision (v2/09_analysis/selector_overlap.ipynb section 7c, coverage_split.csv): direct precision
   over every target with a keep and over the targets with a direct peer only, recall, coverage, and how many
   targets with no direct peer on their B3 list got a keep, per half, for the three setups of the final check.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from IPython.display import Image

from facts.common import fact, pinned


def _n(x) -> str:
    return f"{int(x):,}"


def _pct(x: float, digits: int = 0) -> str:
    return f"{100 * x:.{digits}f}%"


def _signed(x: float, digits: int = 1) -> str:
    return f"{x:+.{digits}f}".replace("-", "−")


# ---------------------------------------------------------------- 1. improvement ledger
LEDGER_COHORT = "matthew_v2_262"   # v2/current.toml [analysis.progress] cohort; switch to the rubric v3 consensus
LEDGER_SPLIT = "all"               # all labelled targets; switch to the checking half when it is recorded
LEDGER_PROFILES = {"b3_all": "B3 list, keep all", "b3_top7": "B3 top 7", "selector": "Selector keeps (04)",
                   "agent_ge1": "Agent grade >= 1 (05)", "agent_2": "Agent grade 2 (05)"}   # analysis.ipynb 3.3

_led_all = pd.read_csv(pinned("ledger_latest"), dtype={"split": str})
_led_all["split"] = _led_all["split"].fillna("all")
_led = _led_all[_led_all["cohort"].eq(LEDGER_COHORT) & _led_all["split"].eq(LEDGER_SPLIT)]
assert not _led["profile"].duplicated().any(), "latest.csv should hold one row per profile, label set and split"
_led = _led.set_index("profile")

ledger_cohort = fact("ledger_cohort", LEDGER_COHORT, LEDGER_COHORT, source="ledger_latest")
ledger_pairs = fact("ledger_pairs", int(_led["labelled_pairs"].iloc[0]), _n(_led["labelled_pairs"].iloc[0]),
                    source="ledger_latest")
ledger_targets = fact("ledger_targets", int(_led["targets"].iloc[0]), _n(_led["targets"].iloc[0]),
                      source="ledger_latest")

_LEDGER_FACTS = {}
for _profile, _short in [("b3_all", "b3"), ("selector", "selector"), ("agent_ge1", "agent_ge1"), ("agent_2", "agent_2")]:
    _row = _led.loc[_profile]
    for _outcome in ("peer", "direct"):
        for _metric in ("precision", "recall"):
            _name = f"ledger_{_short}_{_outcome}_{_metric}"
            _x = float(_row[f"{_outcome}_{_metric}_mean"])
            _LEDGER_FACTS[_name] = fact(_name, _x, _pct(_x), source="ledger_latest")
globals().update(_LEDGER_FACTS)


def tbl_ledger() -> pd.DataFrame:
    """The ledger table of v2/09_analysis/analysis.ipynb section 3.3, nearly verbatim, on latest.csv for the label
    set and split above."""
    led = _led.reset_index()

    def ci(m, lo, hi):
        return f"{m:.0%}" if pd.isna(lo) or lo == hi else f"{m:.0%}  [{lo:.0%}, {hi:.0%}]"

    show = pd.DataFrame({
        "date": led.entry_utc.str[:10], "version": led.profile.map(LEDGER_PROFILES).fillna(led.profile),
        "kept": led.kept,
        "any peer: precision": [ci(*r) for r in led[["peer_precision_mean", "peer_precision_mean_lo", "peer_precision_mean_hi"]].to_numpy()],
        "any peer: recall": [ci(*r) for r in led[["peer_recall_mean", "peer_recall_mean_lo", "peer_recall_mean_hi"]].to_numpy()],
        "direct: precision": [ci(*r) for r in led[["direct_precision_mean", "direct_precision_mean_lo", "direct_precision_mean_hi"]].to_numpy()],
        "direct: recall": [ci(*r) for r in led[["direct_recall_mean", "direct_recall_mean_lo", "direct_recall_mean_hi"]].to_numpy()],
    })
    return show


def img_progress() -> Image:
    """progress.png as exported by v2/09_analysis/scripts/progress.py show."""
    return Image(filename=str(pinned("ledger_png")))


# ---------------------------------------------------------------- 2. trait X-learner
_r1 = pd.read_csv(pinned("trait_r1_summary"))
_r2 = pd.read_csv(pinned("trait_r2_summary"))


def _cell(s: pd.DataFrame, trait: str, outcome: str) -> pd.Series:
    r = s[s["trait"].eq(trait) & s["outcome"].eq(outcome) & s["cell"].eq("all")]
    assert len(r) == 1
    return r.iloc[0]


_TRAIT_FACTS = {}
for _s, _trait, _src in [(_r1, "large_customers", "trait_r1_summary"), (_r2, "mission_critical", "trait_r2_summary")]:
    for _outcome in ("direct", "peer"):
        _r = _cell(_s, _trait, _outcome)
        _base = f"trait_{_trait}_{_outcome}"
        _TRAIT_FACTS[_base] = fact(_base, float(_r["lift"]), f"{_signed(100 * _r['lift'])} pp", source=_src)
        _TRAIT_FACTS[_base + "_ci"] = fact(
            _base + "_ci", (float(_r["ci_low"]), float(_r["ci_high"])),
            f"{_signed(100 * _r['ci_low'])} to {_signed(100 * _r['ci_high'])} pp", source=_src)
    _f = _s[_s["trait"].eq(_trait)]
    _TRAIT_FACTS[f"trait_{_trait}_findings"] = fact(f"trait_{_trait}_findings", int(_f["finding"].sum()),
                                                    f"{int(_f['finding'].sum())} of {len(_f)}", source=_src)
globals().update(_TRAIT_FACTS)

trait_r1_findings = fact("trait_r1_findings", int(_r1["finding"].sum()), f"{int(_r1['finding'].sum())} of {len(_r1)}",
                         source="trait_r1_summary")
trait_r2_findings = fact("trait_r2_findings", int(_r2["finding"].sum()), f"{int(_r2['finding'].sum())} of {len(_r2)}",
                         source="trait_r2_summary")
_unsup = sorted(_r2.loc[_r2["cell"].eq("all") & _r2["status"].ne("supported"), "trait"].unique())
trait_r2_unsupported = fact("trait_r2_unsupported", len(_unsup), str(len(_unsup)), source="trait_r2_summary")


# The pre-registered rerun on the rubric v3 labels (v3_final, 2026-11-28; amendment fixed the cohort before the run):
# same traits, same tests, same BH families.
_r1v3 = pd.read_csv(pinned("trait_v3_r1_summary"))
_r2v3 = pd.read_csv(pinned("trait_v3_r2_summary"))
trait_v3_r1_findings = fact("trait_v3_r1_findings", int(_r1v3["finding"].sum()),
                            f"{int(_r1v3['finding'].sum())} of {len(_r1v3)}", source="trait_v3_r1_summary")
trait_v3_r2_findings = fact("trait_v3_r2_findings", int(_r2v3["finding"].sum()),
                            f"{int(_r2v3['finding'].sum())} of {len(_r2v3)}", source="trait_v3_r2_summary")
_TRAIT_V3_FACTS = {}
for _s, _trait, _src in [(_r1v3, "large_customers", "trait_v3_r1_summary"), (_r1v3, "big_ticket", "trait_v3_r1_summary"),
                         (_r2v3, "mission_critical", "trait_v3_r2_summary")]:
    for _outcome in ("direct", "peer"):
        _r = _cell(_s, _trait, _outcome)
        _base = f"trait_v3_{_trait}_{_outcome}"
        _TRAIT_V3_FACTS[_base] = fact(_base, float(_r["lift"]), f"{_signed(100 * _r['lift'])} pp", source=_src)
        _TRAIT_V3_FACTS[_base + "_ci"] = fact(
            _base + "_ci", (float(_r["ci_low"]), float(_r["ci_high"])),
            f"{_signed(100 * _r['ci_low'])} to {_signed(100 * _r['ci_high'])} pp", source=_src)
globals().update(_TRAIT_V3_FACTS)


def img_trait_lift_r1() -> Image:
    """Round 1 lift with intervals, as exported by v2/09_analysis/analysis.ipynb section 3.1."""
    return Image(filename=str(pinned("trait_r1_png")))


def img_trait_lift_r2() -> Image:
    """Round 2 lift with intervals, as exported by v2/09_analysis/analysis.ipynb section 3.2."""
    return Image(filename=str(pinned("trait_r2_png")))


# ---------------------------------------------------------------- 3. valuation, once (training targets)
# --- copied from v2/08_valuation/scripts/valuation.py (estimate, no_matching, errors, bootstrap) ---
def _estimate(pairs: pd.DataFrame, multiples: pd.Series, how: str = "median") -> pd.DataFrame:
    d = pairs.assign(multiple=pairs["comp"].map(multiples)).dropna(subset=["multiple"])
    g = d.groupby("target")
    assert how == "median"
    return pd.DataFrame({"estimate": g["multiple"].median(), "comps": g.size()})


def _no_matching(targets, pool, multiples: pd.Series) -> pd.DataFrame:
    m = multiples.reindex(list(pool)).dropna()
    rows = {t: (m.drop(t, errors="ignore").median(), len(m.drop(t, errors="ignore"))) for t in targets}
    return pd.DataFrame.from_dict(rows, orient="index", columns=["estimate", "comps"])


def _errors(result: pd.DataFrame, actual: pd.Series) -> pd.DataFrame:
    out = result.join(actual.rename("actual"), how="left")
    out["error %"] = 100 * (out["estimate"] - out["actual"]) / out["actual"]
    return out


def _bootstrap(results: dict[str, pd.DataFrame], actual: pd.Series, baseline: str,
               n_boot: int = 2000, seed: int = 2026) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    base = _errors(results[baseline], actual)["error %"].abs()
    rows = []
    for name, result in results.items():
        ape = _errors(result, actual)["error %"].abs().dropna()
        pick = rng.integers(0, len(ape), (n_boot, len(ape)))
        lo, hi = np.percentile(np.median(ape.to_numpy()[pick], axis=1), [2.5, 97.5])
        row = {"comp rule": name, "targets": len(ape), "median abs % error": ape.median(),
               "error 2.5%": lo, "error 97.5%": hi, "gain on baseline": np.nan, "gain 2.5%": np.nan, "gain 97.5%": np.nan}
        both = ape.index.intersection(base.dropna().index)
        if name != baseline and len(both):
            a, b = ape[both].to_numpy(), base[both].to_numpy()
            pick = rng.integers(0, len(both), (n_boot, len(both)))
            gain = np.median(b[pick], axis=1) - np.median(a[pick], axis=1)
            row.update({"gain on baseline": np.median(b) - np.median(a),
                        "gain 2.5%": np.percentile(gain, 2.5), "gain 97.5%": np.percentile(gain, 97.5)})
        rows.append(row)
    return pd.DataFrame(rows).set_index("comp rule")
# --- end of copy ---


_fin = pd.read_csv(pinned("val_financials"), dtype={"IQ_COMPANY_ID": str})
_mult = _fin.set_index("IQ_COMPANY_ID")["target_ev_to_ebitda"].astype(float)
_split = pd.read_csv(pinned("val_split"), dtype={"IQ_COMPANY_ID": str})
_training = _split.loc[_split["sample"].eq("training"), "IQ_COMPANY_ID"].tolist()
_top = pd.read_csv(pinned("b3_candidates"), dtype={"target": str, "comp": str})
_b3 = _top[_top["selected"]]
_j = pd.read_csv(pinned("sel_judgments"), dtype={"target": str, "comp": str})
_kept = _b3.merge(_j.loc[_j["score"] == 1, ["target", "comp"]], on=["target", "comp"])
assert set(_b3["target"]) <= set(_training), "every valued target is a training target"

# valuation.ipynb section 3.2: same targets for every rule (the dict order fixes the bootstrap draws)
_common = sorted(_kept["target"].unique())
_same = {"no matching": _no_matching(_common, _training, _mult),
         "B3 (median)": _estimate(_b3[_b3.target.isin(_common)], _mult, how="median"),
         "selector kept (median)": _estimate(_kept, _mult, how="median")}
_val = _bootstrap(_same, _mult[_common], "no matching")
# valuation.ipynb section 3.1: no matching on all training targets (its first row; the bootstrap draws for it come
# first, so they do not depend on the other rules)
_all = _bootstrap({"no matching": _no_matching(_training, _training, _mult)}, _mult[_training], "no matching")

_vsrc = "val_financials+val_split+b3_candidates+sel_judgments"
val_targets = fact("val_targets", int(_val.loc["selector kept (median)", "targets"]),
                   _n(_val.loc["selector kept (median)", "targets"]), source=_vsrc)
val_err_no_matching = fact("val_err_no_matching", float(_val.loc["no matching", "median abs % error"]),
                           f"{_val.loc['no matching', 'median abs % error']:.1f}%", source=_vsrc)
val_err_b3 = fact("val_err_b3", float(_val.loc["B3 (median)", "median abs % error"]),
                  f"{_val.loc['B3 (median)', 'median abs % error']:.1f}%", source=_vsrc)
val_err_selector = fact("val_err_selector", float(_val.loc["selector kept (median)", "median abs % error"]),
                        f"{_val.loc['selector kept (median)', 'median abs % error']:.1f}%", source=_vsrc)
_g = _val.loc["selector kept (median)"]
val_gain_selector = fact("val_gain_selector", float(_g["gain on baseline"]), f"{_signed(_g['gain on baseline'])} pp",
                         source=_vsrc)
val_gain_selector_ci = fact("val_gain_selector_ci", (float(_g["gain 2.5%"]), float(_g["gain 97.5%"])),
                            f"{_signed(_g['gain 2.5%'])} to {_signed(_g['gain 97.5%'])} pp", source=_vsrc)
val_training_targets = fact("val_training_targets", len(_training), _n(len(_training)), source="val_split")
val_err_no_matching_all = fact("val_err_no_matching_all", float(_all.loc["no matching", "median abs % error"]),
                               f"{_all.loc['no matching', 'median abs % error']:.1f}%",
                               source="val_financials+val_split")


# ---------------------------------------------------------------- 4. coverage and precision (targets with no direct peer)
# v2/09_analysis/selector_overlap.ipynb section 7c (selector_overlap.py coverage -> coverage_split.csv), labels v3_r4,
# pairs on the B3 list. Direct precision is a mean over targets with at least one keep; recall a mean over targets
# with a direct peer. A keep on a target with no direct peer on its list scores that target's precision 0 and never
# touches recall. Each setup's numbers are run means (selectors: 3-5 runs; the agent: 1).
_cs = pd.read_csv(pinned("coverage_split"), encoding="utf-8-sig").set_index(["half", "setup"])
COV_HALVES = {"chk": "checking", "tun": "tuning"}
COV_SETUPS = {"agent": "Fiona's agent", "sel04a": "selector 2026-11-04a", "sel02c": "selector 2026-12-02c"}


def _count(x: float) -> str:
    """A run-mean count: 4.4, 5.3, 1 (one decimal, no trailing zero)."""
    return f"{x:.1f}".rstrip("0").rstrip(".")


_COV_FACTS = {}
for _h, _half in COV_HALVES.items():
    _hrow = _cs.loc[_half].iloc[0]
    for _key, _col in (("targets", "targets"), ("with_direct", "targets_with_direct"), ("no_direct", "no_direct_targets")):
        _COV_FACTS[f"cov_{_h}_{_key}"] = fact(f"cov_{_h}_{_key}", int(_hrow[_col]), _n(_hrow[_col]), source="coverage_split")
    for _s, _setup in COV_SETUPS.items():
        _r = _cs.loc[(_half, _setup)]
        _b = f"cov_{_h}_{_s}"
        _COV_FACTS[f"{_b}_runs"] = fact(f"{_b}_runs", int(_r["runs"]), str(int(_r["runs"])), source="coverage_split")
        for _key, _col in (("coverage", "coverage"), ("precision", "direct_precision"),
                           ("precision_with_direct", "direct_precision_targets_with_direct"), ("recall", "direct_recall")):
            _COV_FACTS[f"{_b}_{_key}"] = fact(f"{_b}_{_key}", float(_r[_col]), _pct(_r[_col]), source="coverage_split")
        for _key, _col in (("no_direct_kept", "no_direct_targets_with_a_keep"), ("missed", "empty_missed_direct")):
            _COV_FACTS[f"{_b}_{_key}"] = fact(f"{_b}_{_key}", float(_r[_col]), _count(_r[_col]), source="coverage_split")
globals().update(_COV_FACTS)


# ---------------------------------------------------------------- 5. the tables of selector_overlap.ipynb
# v2/09_analysis/selector_overlap.ipynb, rebuilt from the tables it saves (selector_overlap.py <cmd>, the ledger, the
# final check's results); each function mirrors one notebook cell. Shown with facts.common.md.
PINNED = "Fiona's agent (pinned)"
BASELINE = "selector 04a (baseline)"
_NAMES = [("Fiona's agent (overall call)", PINNED), ("selector 2026-11-04a", BASELINE), ("selector 04a (pinned)", BASELINE),
          ("selector 04a (unchanged)", BASELINE), ("04a unchanged", BASELINE), ("selector 2026-12-02", "selector 02")]


def label(name: str) -> str:
    """One name per setup across the tables: Fiona's agent is the pinned setup, selector 04a the baseline (Michael,
    2026-12-03); the other prompts by their short version (selector 02a, 02b, 02c)."""
    if not isinstance(name, str):
        return name
    for old, new in _NAMES:
        name = name.replace(old, new)
    if name.startswith("Fiona's agent") and PINNED not in name:
        name = PINNED + name[len("Fiona's agent"):]
    return name


def _f1(p: float, r: float) -> float:
    return 2 * p * r / (p + r) if p == p and r == r and p + r > 0 else float("nan")


def _checking_records() -> pd.DataFrame:
    """The ledger's checking-half rows on the round 4 list labels (notebook sections 0 and 7)."""
    led = pd.read_csv(pinned("so_ledger"), dtype=str, keep_default_na=False)
    rec = led[led["cohort"].eq("v3_r4_list") & led["split"].eq("checking_half.txt")].copy()
    for c in ("kept", "coverage", "direct_precision_mean", "direct_recall_mean", "peer_recall_mean"):
        rec[c] = pd.to_numeric(rec[c], errors="coerce")
    rec["f1"] = [_f1(p, r) for p, r in zip(rec["direct_precision_mean"], rec["direct_recall_mean"])]
    rec["setup"] = np.where(rec["profile"].eq("agent_overall"), "Fiona's agent (overall call)",
                            "selector " + rec["prompt_version"].astype(str))
    return rec


GLANCE_ORDER = [PINNED, BASELINE, "selector 02a", "selector 02b", "selector 02c"]


def tbl_glance() -> pd.DataFrame:
    """Section 0: direct F1, tuning runs (variants.csv, agent.csv) next to the checking-half records (ledger)."""
    chk = _checking_records().groupby("setup", sort=False)["f1"].agg(["size", "mean", "min", "max"])
    chk.index = [label(i) for i in chk.index]
    var = pd.read_csv(pinned("so_variants"), dtype={"prompt_version": str}, encoding="utf-8-sig")
    ag = pd.read_csv(pinned("so_agent"), dtype={"prompt_version": str}, encoding="utf-8-sig")
    tun = {f"selector {v}": var.loc[var["prompt_version"].eq(v), "direct_f1"]
           for v in ("2026-11-04a", "2026-12-02a", "2026-12-02b", "2026-12-02c")}
    tun["Fiona's agent (overall call)"] = ag.loc[ag["variant"].eq("agent_overall"), "direct_f1"]
    tun = {label(k): v for k, v in tun.items()}
    g = pd.DataFrame({"tuning runs": {k: len(v) for k, v in tun.items()},
                      "tuning F1 (mean)": {k: v.mean() for k, v in tun.items()},
                      "checking runs": chk["size"], "checking F1 (mean)": chk["mean"],
                      "checking F1 (min)": chk["min"], "checking F1 (max)": chk["max"]}).reindex(GLANCE_ORDER)
    return g.rename_axis("setup").reset_index()


def _csv(name: str, **kw) -> pd.DataFrame:
    return pd.read_csv(pinned(name), encoding="utf-8-sig", **kw)


def tbl_labels_by_round() -> pd.DataFrame:
    return _csv("so_labels_by_round")


def tbl_labels_sources() -> pd.DataFrame:
    return _csv("so_labels_sources")


def tbl_labels_on_list() -> pd.DataFrame:
    return _csv("so_labels_on_list")


def tbl_labels_agreement() -> pd.DataFrame:
    return _csv("so_labels_agreement_r4")


def tbl_judge_vs_agreed() -> pd.DataFrame:
    return _csv("so_judge_vs_agreed")


def tbl_labels_recheck() -> pd.DataFrame:
    return _csv("so_labels_recheck")


AGENT_SETUPS = {("selector", "2026-11-04a"): BASELINE, ("selector", "2026-12-02b"): "selector 02b",
                ("selector", "2026-12-02c"): "selector 02c", ("agent_overall", ""): PINNED,
                ("selector_or_agent", "2026-11-04a"): "04a, or agent yes",
                ("selector_or_agent", "2026-12-02b"): "02b, or agent yes",
                ("selector_or_agent", "2026-12-02c"): "02c, or agent yes",
                ("selector_and_agent", "2026-11-04a"): "04a, and agent yes",
                ("selector_and_agent", "2026-12-02b"): "02b, and agent yes",
                ("selector_and_agent", "2026-12-02c"): "02c, and agent yes"}


def tbl_agent_combined() -> pd.DataFrame:
    """Section 5: the agent alone and combined with each selector prompt, tuning half (agent.csv), run means."""
    ag = _csv("so_agent", dtype={"prompt_version": str})
    ag["prompt_version"] = ag["prompt_version"].fillna("")
    s = ag.groupby(["variant", "prompt_version"], sort=False).agg(
        runs=("direct_f1", "size"), kept=("kept", "mean"), precision=("direct_precision", "mean"),
        recall=("direct_recall", "mean"), f1=("direct_f1", "mean"), f1_min=("direct_f1", "min"),
        f1_max=("direct_f1", "max"), peer_recall=("peer_recall", "mean"), coverage=("coverage", "mean"))
    s = s[[i in AGENT_SETUPS for i in s.index]]
    s.index = [AGENT_SETUPS[i] for i in s.index]
    return s.loc[[v for v in AGENT_SETUPS.values() if v in s.index]].rename_axis("setup").reset_index()


def _run_name(row) -> str:
    if row["profile"] == "agent_overall":
        return "run1"
    run = str(row["run"])
    if "v1a" in run:
        return "original"
    return next((t.replace("checking_", "") for t in ("repeat1", "repeat2", "repeat3", "repeat4", "checking_run1",
                                                      "checking_run2", "checking_run3") if t in run), run)


def tbl_checking_records() -> pd.DataFrame:
    """Section 7: one row per checking-half ledger record (the 04a "original" run is the one pinned in 04_selection)."""
    r = _checking_records()
    out = pd.DataFrame({"setup": [label(x) for x in r["setup"]], "run": [_run_name(x) for _, x in r.iterrows()]})
    for c in ("kept", "coverage", "direct_precision_mean", "direct_recall_mean", "f1", "peer_recall_mean"):
        out[c] = r[c].to_numpy()
    return out


def tbl_both_halves() -> pd.DataFrame:
    """Section 7b: Fiona's agent, 04a's unchanged runs and the 02b/02c runs on all 67 targets (both_halves.csv)."""
    d = _csv("so_both_halves")[["prompt", "run", "kept", "unlabelled_kept", "coverage", "direct_precision",
                                "direct_recall", "direct_f1", "peer_recall"]]
    d["prompt"] = [label(x) if ("04a" in x or "agent" in x) else f"selector {x}" for x in d["prompt"]]
    return d.rename(columns={"prompt": "setup"})


def tbl_both_halves_means() -> pd.DataFrame:
    return (tbl_both_halves().groupby("setup", sort=False)[["direct_precision", "direct_recall", "direct_f1",
                                                              "peer_recall"]].mean().reset_index())


def tbl_coverage_summary() -> pd.DataFrame:
    """Section 7c: coverage against what can be covered (coverage_summary.csv)."""
    d = _csv("so_coverage_summary")
    d["setup"] = d["setup"].map(label)
    return d


def tbl_coverage_split() -> pd.DataFrame:
    """Section 7c: direct precision over every target with a keep vs over targets with a direct peer only."""
    return _csv("coverage_split")[["half", "setup", "runs", "targets", "no_direct_targets", "no_direct_targets_with_a_keep",
                                   "direct_precision", "direct_precision_targets_with_direct", "direct_recall",
                                   "coverage"]].rename(columns={
        "no_direct_targets": "no-direct targets", "no_direct_targets_with_a_keep": "no-direct targets with a keep",
        "direct_precision": "precision: all targets",
        "direct_precision_targets_with_direct": "precision: targets with a direct peer", "direct_recall": "recall"}).assign(
        setup=lambda d: d["setup"].map(label))


def _holdout(name: str, index: bool) -> pd.DataFrame:
    """A part 2 table of the final check, without the supplementary turn-cap rows, the pinned selector named the
    baseline."""
    d = _csv(name, index_col=0).rename_axis("comp rule").reset_index() if index else _csv(name)
    col = d.columns[0]
    d = d[~d[col].astype(str).str.contains("turn-cap fix")].copy()
    d[col] = d[col].map(label)
    # "baseline" in the result files means "no matching"; in this chapter the baseline is selector 04a
    d = d.rename(columns=lambda c: c.replace("gain on baseline", "gain on no matching"))
    return d.reset_index(drop=True)


def tbl_holdout_coverage() -> pd.DataFrame:
    return _holdout("hold_coverage", index=False)


def tbl_holdout_valuation() -> pd.DataFrame:
    return _holdout("hold_valuation_summary", index=True)


def tbl_holdout_gain() -> pd.DataFrame:
    return _holdout("hold_valuation_bootstrap", index=True)


# ---------------------------------------------------------------- 6. what the setups are scored on (counts for the text)
# The labelled set (v3_r4: rubric v3 labels plus round 4) is the tuning and checking halves together; the final check
# ran once on every holdout target's B3 list.
_lab_total = _csv("so_labels_by_round").set_index("labels").loc["total"]
labels_pairs = fact("labels_pairs", int(_lab_total["pairs"]), _n(_lab_total["pairs"]), source="so_labels_by_round")
_lab_targets = _COV_FACTS["cov_tun_targets"].value + _COV_FACTS["cov_chk_targets"].value
labels_targets = fact("labels_targets", int(_lab_targets), _n(_lab_targets), source="coverage_split")
_hc = _csv("hold_coverage")
assert _hc["targets_with_list"].nunique() == 1, "every setup ran on the same holdout targets"
hold_targets = fact("hold_targets", int(_hc["targets_with_list"].iloc[0]), _n(_hc["targets_with_list"].iloc[0]),
                    source="hold_coverage")

# ---------------------------------------------------------------- 7. how the labels were decided (Judging comps, The labels)
# From the selector overlap notebook's label tables: outcomes per source (agreed, majority of four, GPT-Terra), round 4
# reviewer agreement, the re-checks against their earlier label, GPT-Terra against the agreed human labels.
labels_direct = fact("labels_direct", int(_lab_total["direct"]), _n(_lab_total["direct"]), source="so_labels_by_round")
_src = _csv("so_labels_sources")
_LABEL_SRC_FACTS = {}
for _out in ("direct", "peer"):
    for _how, _col in (("tiebreak", "tiebreak:terra"), ("majority", "majority")):
        _x = int(_src[f"{_out}: {_col}"].sum())
        _LABEL_SRC_FACTS[f"labels_{_how}_{_out}"] = fact(f"labels_{_how}_{_out}", _x, _n(_x), source="so_labels_sources")
globals().update(_LABEL_SRC_FACTS)

_agr = _csv("so_labels_agreement_r4").set_index("item")
_jva = _csv("so_judge_vs_agreed").set_index("outcome")
_AGREE_FACTS = {}
for _item, _short in (("direct", "direct"), ("peer", "peer"), ("overall_call", "call")):
    _a, _k_ = float(_agr.loc[_item, "agreement"]), float(_agr.loc[_item, "kappa"])
    _AGREE_FACTS[f"r4_agree_{_short}"] = fact(f"r4_agree_{_short}", _a, _pct(_a), source="so_labels_agreement_r4")
    _AGREE_FACTS[f"r4_kappa_{_short}"] = fact(f"r4_kappa_{_short}", _k_, f"{_k_:.2f}", source="so_labels_agreement_r4")
    _a, _k_ = float(_jva.loc[_item, "agreement"]), float(_jva.loc[_item, "kappa"])
    _AGREE_FACTS[f"judge_agree_{_short}"] = fact(f"judge_agree_{_short}", _a, _pct(_a), source="so_judge_vs_agreed")
    _AGREE_FACTS[f"judge_kappa_{_short}"] = fact(f"judge_kappa_{_short}", _k_, f"{_k_:.2f}", source="so_judge_vs_agreed")
    _x = int(_jva.loc[_item, "agreed_pairs"])
    _AGREE_FACTS[f"judge_agreed_pairs_{_short}"] = fact(f"judge_agreed_pairs_{_short}", _x, _n(_x),
                                                         source="so_judge_vs_agreed")
globals().update(_AGREE_FACTS)

_rc = _csv("so_labels_recheck").set_index("v3_final score")
recheck_same = fact("recheck_same", int(sum(_rc.loc[c, c] for c in _rc.columns)),
                    _n(sum(_rc.loc[c, c] for c in _rc.columns)), source="so_labels_recheck")
recheck_changed = fact("recheck_changed", int(_rc.to_numpy().sum()) - recheck_same.value,
                       _n(int(_rc.to_numpy().sum()) - recheck_same.value), source="so_labels_recheck")
recheck_not_to_adjacent = fact("recheck_not_to_adjacent", int(_rc.loc["not a peer", "adjacent"]),
                               _n(_rc.loc["not a peer", "adjacent"]), source="so_labels_recheck")

_onl = _csv("so_labels_on_list").set_index("round 4 new pairs")
_off = "B3 ranks 11-15 (off list)"
r4_on_list = fact("r4_on_list", int(_onl.drop(index=_off).to_numpy().sum()), _n(_onl.drop(index=_off).to_numpy().sum()),
                  source="so_labels_on_list")
r4_off_list = fact("r4_off_list", int(_onl.loc[_off].sum()), _n(_onl.loc[_off].sum()), source="so_labels_on_list")
r4_off_list_direct = fact("r4_off_list_direct", int(_onl.loc[_off, "direct"]), _n(_onl.loc[_off, "direct"]),
                          source="so_labels_on_list")
