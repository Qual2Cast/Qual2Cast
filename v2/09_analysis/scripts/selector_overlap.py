"""Selector overlap with the rubric v3 + round 4 labels: tuning-half levers, then one checking-half record.

Plan (Michael, 2026-12-02; PROJECT_STATE.md):
- Labels: cohort v3_r4 (06_labels/scripts/cohorts.py). A pair is positive when it is a direct peer (grade 2).
- Tuning number: direct F1 over the pairs on the selector's B3 list (cohort v3_r4_list), from the ledger's target-mean
  precision and recall (F1 = 2PR / (P + R)). Shown next to it: peer recall, and direct recall over every labelled pair
  (v3_r4, which adds round 4's tier-2 picks from B3 ranks 11-15 that the selector never sees).
- Keeps without a label are left out of precision and counted (`unlabelled_kept`).
- Tuning uses the tuning half only (09_analysis/progress/splits). A rule that needs no model calls counts only if it
  beats the plain selector on the tuning half for each unchanged run separately (noise check without new calls).
- The checking half is scored once, for the chosen variant and the unchanged runs, with progress.py record.

  uv run python v2/09_analysis/scripts/selector_overlap.py runs       # selector runs found (writes missing keeps.csv)
  uv run python v2/09_analysis/scripts/selector_overlap.py baseline   # every run, both halves, both scopes
  uv run python v2/09_analysis/scripts/selector_overlap.py rules      # B3 rank/similarity rules, tuning half
  uv run python v2/09_analysis/scripts/selector_overlap.py votes      # votes across runs, tuning half
  uv run python v2/09_analysis/scripts/selector_overlap.py errors     # tuning-half disagreements, for the review
  uv run python v2/09_analysis/scripts/selector_overlap.py agent      # Fiona's agent alone and as a re-check
  uv run python v2/09_analysis/scripts/selector_overlap.py variants   # prompt variants against the unchanged runs
  uv run python v2/09_analysis/scripts/selector_overlap.py cascade    # B: the agent on fewer pairs (cost vs F1)
  uv run python v2/09_analysis/scripts/selector_overlap.py fill       # C: a tier-2 comp for targets with none
  uv run python v2/09_analysis/scripts/selector_overlap.py coverage   # targets with a direct peer to find vs kept
  uv run python v2/09_analysis/scripts/selector_overlap.py both       # 04a, 02b, 02c on all 67 targets (notebook 7b)
  uv run python v2/09_analysis/scripts/selector_overlap.py labels     # the labels' tables (notebook section 1)

Tables go to outputs-local/v2/09_analysis/selector_overlap/ (a replaced table moves to history/<stamp>/).
"""

from __future__ import annotations

import sys as _sys
_sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "common"))
import paths as v2  # noqa: E402
v2.setup()

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import cohorts
import progress

KEY = ["target_id", "comp_id"]
OUT = v2.out("09_analysis") / "selector_overlap"
SPLITS = v2.out("09_analysis") / "progress" / "splits"
SEL = v2.out("04_selection")
RUN = "b3_selector_candidates_{}_claude-cli_claude-sonnet-5-5"
UNCHANGED = ["baseline", "repeat1", "repeat2", "repeat3", "repeat4"]
TRAITS = ["2026-11-28a", "2026-11-28b", "2026-11-28d", "2026-11-28e", "2026-11-28f", "2026-11-28g",
          "2026-11-28h", "2026-11-28i", "2026-11-28j", "2026-11-28k"]
VARIANTS = {"2026-12-02a": ["tuning_run1", "tuning_run2", "tuning_run3"],
            "2026-12-02b": ["tuning_run1", "tuning_run2", "tuning_run3"],
            "2026-12-02c": ["tuning_run1", "tuning_run2", "tuning_run3"]}   # prompt versions run on the tuning half
AGENT = v2.out("05_agent_grading")
AGENT_RUNS = ["v3_pilot6_2026-11-29b", "v3_batch2_2026-11-29b", "v3_checking_2026-11-29b", "v3_r4_more_2026-12-02"]


def stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(name: str, d: pd.DataFrame, out: Path = OUT) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    path = out / name
    if path.exists():
        hist = out / "history" / stamp() / name
        hist.parent.mkdir(parents=True, exist_ok=True)
        path.replace(hist)
    d.to_csv(path, index=False, encoding="utf-8-sig")
    return path


# ---------------------------------------------------------------- inputs

def halves() -> dict[str, list[str]]:
    return {h: progress.read_targets(SPLITS / f"{h}_half.txt") for h in ("tuning", "checking")}


def labels(scope: str = "list") -> pd.DataFrame:
    """target_id, comp_id, score (0/1/2), label_round, wording. scope: list (v3_r4_list) or all (v3_r4)."""
    d = cohorts.load("v3_r4_list" if scope == "list" else "v3_r4")
    d = d[d["grade"].notna()]
    cols = [c for c in ("label_round", "wording", "direct_source") if c in d.columns]
    return d[[*KEY, *cols]].assign(score=d["grade"].astype(int)).reset_index(drop=True)


def b3_list() -> pd.DataFrame:
    """Every pair on the selector's B3 lists: target_id, comp_id, rank, similarity."""
    c = pd.read_csv(v2.path(v2.current()["retrieval"]["candidates"]) / "candidates.csv", dtype=str)
    c = c[c["selected"].str.casefold() == "true"].rename(columns={"target": "target_id", "comp": "comp_id"})
    return c[KEY].assign(rank=pd.to_numeric(c["rank"]), similarity=pd.to_numeric(c["similarity"]))


def keeps_from_judgments(run_dir: Path) -> Path:
    """tables/keeps.csv (target_id, comp_id, keep = score 1) from tables/judgments.csv, written once."""
    f = run_dir / "tables" / "keeps.csv"
    if not f.exists():
        j = pd.read_csv(run_dir / "tables" / "judgments.csv", dtype={"target": str, "comp": str})
        k = j.rename(columns={"target": "target_id", "comp": "comp_id"})[KEY].assign(
            keep=pd.to_numeric(j["score"]).eq(1).astype(int))
        k.to_csv(f, index=False)
    return f


def runs(complete_only: bool = True) -> dict[str, dict]:
    """name -> {keeps, file, kind, prompt_version, scope, pairs} for every selector run: the unchanged and trait
    runs on all 67 targets (scope "both"), and the prompt variants on the tuning half only (kind "variant", scope
    "tuning"; VARIANTS)."""
    b = progress.built_in("selector")
    out = {"baseline": {"keeps": b["keeps"], "file": Path(b["run_file"]), "kind": "unchanged",
                        "prompt_version": b["prompt_version"], "scope": "both"}}
    lst, hv = b3_list(), halves()
    n_pairs = {"both": int(lst["target_id"].isin(set(hv["tuning"]) | set(hv["checking"])).sum()),
               "tuning": int(lst["target_id"].isin(set(hv["tuning"])).sum())}
    for r in UNCHANGED[1:]:
        d = SEL / (RUN.format("2026-11-04a") + f"_{r}")
        if (d / "tables" / "judgments.csv").exists():
            out[r] = {"file": keeps_from_judgments(d), "kind": "unchanged", "prompt_version": "2026-11-04a",
                      "scope": "both"}
    for v in TRAITS:
        d = SEL / RUN.format(v)
        if (d / "tables" / "judgments.csv").exists():
            out[v] = {"file": keeps_from_judgments(d), "kind": "trait", "prompt_version": v, "scope": "both"}
    for v, suffixes in VARIANTS.items():
        for sfx in suffixes:
            d = SEL / (RUN.format(v) + f"_{sfx}")
            if (d / "tables" / "judgments.csv").exists():
                out[f"{v}_{sfx}"] = {"file": keeps_from_judgments(d), "kind": "variant", "prompt_version": v,
                                     "scope": "tuning"}
    for name, r in list(out.items()):
        if "keeps" not in r:
            r["keeps"] = progress.read_keeps(r["file"])
        scope_targets = set(hv["tuning"]) if r["scope"] == "tuning" else set(hv["tuning"]) | set(hv["checking"])
        k = r["keeps"][r["keeps"]["target_id"].isin(scope_targets)]
        r["pairs"] = len(k)
        if complete_only and len(k) < n_pairs[r["scope"]]:
            print(f"skipped {name}: {len(k)} of {n_pairs[r['scope']]} list pairs answered (still running?)")
            del out[name]
    return out


# ---------------------------------------------------------------- metrics

def f1(p: float, r: float) -> float:
    return 2 * p * r / (p + r) if p == p and r == r and p + r > 0 else float("nan")


def score(keeps: pd.DataFrame, lab: pd.DataFrame, targets: list[str]) -> dict:
    """Ledger-style metrics on the labelled pairs of these targets, plus F1 and the unlabelled keeps."""
    t = set(targets)
    d = lab[lab["target_id"].isin(t)].copy()
    k = keeps.drop_duplicates(KEY).set_index(KEY)["keep"].astype(bool)
    d["keep"] = k.reindex(pd.MultiIndex.from_frame(d[KEY]), fill_value=False).astype(bool).to_numpy()
    out = {"labelled_pairs": len(d), "kept_labelled": int(d["keep"].sum())}
    kk = keeps[keeps["target_id"].isin(t) & keeps["keep"].astype(bool)]
    labelled = pd.MultiIndex.from_frame(lab[KEY])
    out["kept"] = len(kk)
    out["unlabelled_kept"] = int((~pd.MultiIndex.from_frame(kk[KEY]).isin(labelled)).sum())
    out["coverage"] = float((d.groupby("target_id")["keep"].sum() > 0).mean())
    for name, m in (("direct", 2), ("peer", 1)):
        pt = progress.per_target(d, m)
        p, r = progress.target_means(pt)
        out |= {f"{name}_precision": p, f"{name}_recall": r, f"{name}_f1": f1(p, r),
                f"{name}_tp": int(pt["tp"].sum()), f"{name}_pos": int(pt["pos"].sum())}
    return out


def score_both(keeps: pd.DataFrame, labs: dict[str, pd.DataFrame], targets: list[str]) -> dict:
    """Metrics on the list (tuning scope) plus direct recall over every labelled pair."""
    row = score(keeps, labs["list"], targets)
    a = score(keeps, labs["all"], targets)
    row |= {"direct_recall_all": a["direct_recall"], "direct_pos_all": a["direct_pos"]}
    return row


# ---------------------------------------------------------------- baseline

def baseline_table(rs: dict, labs: dict) -> pd.DataFrame:
    rows = []
    for half, targets in halves().items():
        for name, r in rs.items():
            if r["kind"] == "variant":         # tuning half only: see variants_table
                continue
            rows.append({"run": name, "kind": r["kind"], "half": half, **score_both(r["keeps"], labs, targets)})
    return pd.DataFrame(rows)


def variants_table(rs: dict, labs: dict) -> pd.DataFrame:
    """Each prompt variant's runs next to the unchanged runs, tuning half only. A variant counts as a gain when
    its mean direct F1 beats the unchanged runs' best (the rerun-noise band)."""
    tun = halves()["tuning"]
    rows = [{"prompt_version": r["prompt_version"], "run": n, "kind": r["kind"], **score_both(r["keeps"], labs, tun)}
            for n, r in rs.items() if r["kind"] in ("unchanged", "variant")]
    t = pd.DataFrame(rows)
    band = t.loc[t["kind"].eq("unchanged"), "direct_f1"]
    t["unchanged_f1_min"], t["unchanged_f1_max"] = band.min(), band.max()
    means = t.groupby("prompt_version")["direct_f1"].transform("mean")
    t["version_f1_mean"] = means
    t["beats_band"] = t["kind"].eq("variant") & means.gt(band.max())
    return t


# ---------------------------------------------------------------- post-hoc rules on B3 rank and similarity

def rule_grid(lst: pd.DataFrame) -> list[tuple[str, float]]:
    q = lst["similarity"].quantile([0.5, 0.6, 0.7, 0.8, 0.9]).round(4).tolist()
    return ([("add_rank_le", r) for r in (1, 2, 3)] + [("add_sim_ge", s) for s in q]
            + [("drop_rank_gt", r) for r in (3, 5, 7)] + [("drop_sim_lt", s) for s in q]
            + [("fill_empty_rank1", 1)])


def apply_rule(keeps: pd.DataFrame, lst: pd.DataFrame, rule: str, x: float) -> pd.DataFrame:
    """The run's keeps after a rule on the B3 list (rank and similarity are never shown to the selector)."""
    d = lst.merge(keeps[[*KEY, "keep"]], on=KEY, how="left")
    d["keep"] = d["keep"].eq(True)
    if rule == "add_rank_le":
        d["keep"] |= d["rank"].le(x)
    elif rule == "add_sim_ge":
        d["keep"] |= d["similarity"].ge(x)
    elif rule == "drop_rank_gt":
        d["keep"] &= d["rank"].le(x)
    elif rule == "drop_sim_lt":
        d["keep"] &= d["similarity"].ge(x)
    elif rule == "fill_empty_rank1":
        empty = d.groupby("target_id")["keep"].transform("sum").eq(0)
        d["keep"] |= empty & d["rank"].eq(d.groupby("target_id")["rank"].transform("min"))
    else:
        raise ValueError(rule)
    return d[[*KEY, "keep"]]


def rules_table(rs: dict, labs: dict) -> pd.DataFrame:
    """Each rule on the tuning half, applied to each unchanged run: the change in direct F1 against that run."""
    lst, tun = b3_list(), halves()["tuning"]
    rows = []
    unchanged = {n: r for n, r in rs.items() if r["kind"] == "unchanged"}
    for rule, x in rule_grid(lst[lst["target_id"].isin(tun)]):
        for name, r in unchanged.items():
            base = score_both(r["keeps"], labs, tun)
            new = score_both(apply_rule(r["keeps"], lst, rule, x), labs, tun)
            rows.append({"rule": rule, "x": x, "run": name, **{f"base_{k}": base[k] for k in
                         ("direct_f1", "direct_precision", "direct_recall")},
                         **new, "d_direct_f1": new["direct_f1"] - base["direct_f1"],
                         "d_direct_precision": new["direct_precision"] - base["direct_precision"],
                         "d_direct_recall": new["direct_recall"] - base["direct_recall"]})
    return pd.DataFrame(rows)


def rules_summary(t: pd.DataFrame) -> pd.DataFrame:
    g = t.groupby(["rule", "x"], sort=False)
    s = g.agg(runs=("run", "size"), d_f1_min=("d_direct_f1", "min"), d_f1_mean=("d_direct_f1", "mean"),
              d_f1_max=("d_direct_f1", "max"), d_precision_mean=("d_direct_precision", "mean"),
              d_recall_mean=("d_direct_recall", "mean"), unlabelled_kept_mean=("unlabelled_kept", "mean"))
    s["beats_every_run"] = g["d_direct_f1"].apply(lambda v: bool((v > 0).all()))
    return s.reset_index().sort_values("d_f1_mean", ascending=False)


# ---------------------------------------------------------------- votes across runs

def vote(rs: dict, names: list[str], m: int) -> pd.DataFrame:
    lst = b3_list()[KEY]
    n = pd.Series(0, index=pd.MultiIndex.from_frame(lst))
    for name in names:
        k = rs[name]["keeps"].drop_duplicates(KEY).set_index(KEY)["keep"].astype(bool)
        n += k.reindex(n.index, fill_value=False).astype(int)
    return lst.assign(keep=(n >= m).to_numpy(), votes=n.to_numpy())


def votes_table(rs: dict, labs: dict) -> pd.DataFrame:
    tun = halves()["tuning"]
    singles = {n: score_both(r["keeps"], labs, tun)["direct_f1"] for n, r in rs.items() if r["kind"] == "unchanged"}
    sets = {"unchanged": [n for n in rs if rs[n]["kind"] == "unchanged"],
            "all_runs": [n for n in rs if rs[n]["kind"] in ("unchanged", "trait")]}
    rows = []
    for set_name, names in sets.items():
        for m in range(1, len(names) + 1):
            row = score_both(vote(rs, names, m), labs, tun)
            rows.append({"set": set_name, "runs": len(names), "min_votes": m, **row,
                         "single_f1_mean": float(np.mean(list(singles.values()))),
                         "single_f1_max": max(singles.values()),
                         "beats_every_single": row["direct_f1"] > max(singles.values())})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- tuning-half disagreements

def errors_table(rs: dict, labs: dict) -> pd.DataFrame:
    """Tuning-half pairs where the unchanged runs' majority disagrees with the direct label (never the checking
    half). With the baseline's reason, B3 rank, and how many unchanged runs keep it."""
    tun = set(halves()["tuning"])
    names = [n for n in rs if rs[n]["kind"] == "unchanged"]
    v = vote(rs, names, (len(names) + 1) // 2)
    lab = labs["list"][labs["list"]["target_id"].isin(tun)]
    d = lab.merge(v, on=KEY, how="left").merge(b3_list(), on=KEY, how="left")
    d["direct"] = d["score"].eq(2)
    d = d[d["keep"].astype(bool) != d["direct"]].copy()
    d["error"] = np.where(d["direct"], "missed direct", "kept, not direct")
    j = pd.read_csv(v2.path(v2.current()["selection"]["judgments"]), dtype={"target": str, "comp": str})
    j = j.rename(columns={"target": "target_id", "comp": "comp_id"})[[*KEY, "target_ticker", "comp_ticker",
                                                                     "comp_company", "reason"]]
    d = d.merge(j, on=KEY, how="left")
    cols = ["error", "target_ticker", "comp_ticker", "comp_company", "score", "votes", "rank", "similarity",
            "label_round", "wording", "direct_source", "reason", *KEY]
    return d[[c for c in cols if c in d.columns]].sort_values(["error", "target_ticker", "rank"]).reset_index(drop=True)


# ---------------------------------------------------------------- Fiona's agent

def agent_verdicts() -> pd.DataFrame:
    import agent_v3_eval as av
    frames = [av.read_run(AGENT / r) for r in AGENT_RUNS if (AGENT / r / "verdicts.csv").exists()]
    v = pd.concat(frames, ignore_index=True).drop_duplicates(KEY, keep="last")
    return v


def agent_table(rs: dict, labs: dict, which: tuple[str, ...] = ("tuning",)) -> pd.DataFrame:
    """The agent alone (overall call yes, Fiona's rule) and the selector with the agent re-checking the pairs it
    dropped, per unchanged run, tuning half only (the checking half is scored once, with progress.py record).
    Only pairs the agent graded count for the agent."""
    import agent_v3_eval as av
    v = agent_verdicts()
    ak = av.keeps(v)["agent_overall"].assign(keep=lambda x: x["keep"].astype(bool))
    graded = pd.MultiIndex.from_frame(v[KEY])
    rows = []
    for half, targets in ((h, t) for h, t in halves().items() if h in which):
        rows.append({"variant": "agent_overall", "prompt_version": "", "run": "", "half": half,
                     **score_both(ak, labs, targets)})
        for name, r in rs.items():
            if r["kind"] not in ("unchanged", "variant") or (r["scope"] == "tuning" and half != "tuning"):
                continue
            s = r["keeps"].drop_duplicates(KEY).assign(keep=lambda x: x["keep"].astype(bool))
            m = s.merge(ak.rename(columns={"keep": "agent"}), on=KEY, how="left")
            m["agent"] = m["agent"].eq(True)
            recheck = m.assign(keep=m["keep"] | m["agent"])[[*KEY, "keep"]]
            both = m.assign(keep=m["keep"] & m["agent"])[[*KEY, "keep"]]
            rows.append({"variant": "selector", "prompt_version": r["prompt_version"], "run": name, "half": half, **score_both(s, labs, targets)})
            rows.append({"variant": "selector_or_agent", "prompt_version": r["prompt_version"], "run": name, "half": half,
                         **score_both(recheck, labs, targets)})
            rows.append({"variant": "selector_and_agent", "prompt_version": r["prompt_version"], "run": name, "half": half,
                         **score_both(both, labs, targets)})
    t = pd.DataFrame(rows)
    t["agent_graded_pairs"] = len(graded)
    return t


# ---------------------------------------------------------------- B: cascades (agent cost), C: fill tier (coverage)

def _agent_keeps() -> tuple[pd.DataFrame, pd.DataFrame]:
    """(overall-call keeps, verdicts) of Fiona's agent on every pair it graded."""
    import agent_v3_eval as av
    v = agent_verdicts()
    return av.keeps(v)["agent_overall"].assign(keep=lambda x: x["keep"].astype(bool)), v


def cascade_table(rs: dict, labs: dict) -> pd.DataFrame:
    """B (tuning half, no new calls): the agent graded on fewer pairs. Each setup's cost is model calls per target
    on the whole B3 list (the selector: 1; the agent: one per pair it grades). Agent answers exist for labelled
    pairs only, so the scores use labelled pairs, as everywhere here."""
    tun = halves()["tuning"]
    lst = b3_list()
    lst = lst[lst["target_id"].isin(set(tun))]
    n_t = lst["target_id"].nunique()
    ak, _ = _agent_keeps()
    agent = lst[KEY + ["rank"]].merge(ak, on=KEY, how="left")
    agent["keep"] = agent["keep"].eq(True)
    rows = []

    def add(setup, prompt, run, keeps, selector_calls, agent_pairs):
        rows.append({"setup": setup, "prompt_version": prompt, "run": run, "selector_calls_per_target": selector_calls,
                     "agent_calls_per_target": agent_pairs / n_t, **score_both(keeps, labs, tun)})

    add("agent alone, every list pair", "", "", agent[KEY + ["keep"]], 0, len(lst))
    for k in (3, 5, 7):
        top = agent.assign(keep=agent["keep"] & agent["rank"].le(k))
        add(f"agent alone, B3 rank <= {k} only", "", "", top[KEY + ["keep"]], 0, int(lst["rank"].le(k).sum()))
    for name, r in rs.items():
        if r["kind"] not in ("unchanged", "variant") or r["prompt_version"] == "2026-12-02a":
            continue
        sel = lst[KEY].merge(r["keeps"].drop_duplicates(KEY), on=KEY, how="left")
        sel["keep"] = sel["keep"].eq(True)
        m = sel.merge(agent[KEY + ["keep", "rank"]].rename(columns={"keep": "agent"}), on=KEY)
        drops, keeps_n = int((~m["keep"]).sum()), int(m["keep"].sum())
        add("selector alone", r["prompt_version"], name, sel, 1, 0)
        add("selector, then the agent on its drops (keep if either)", r["prompt_version"], name,
            m.assign(keep=m["keep"] | m["agent"])[KEY + ["keep"]], 1, drops)
        add("selector, then the agent on its keeps (keep if both)", r["prompt_version"], name,
            m.assign(keep=m["keep"] & m["agent"])[KEY + ["keep"]], 1, keeps_n)
        d5 = m["keep"] | (m["agent"] & m["rank"].le(5))
        add("selector, then the agent on its drops at B3 rank <= 5", r["prompt_version"], name,
            m.assign(keep=d5)[KEY + ["keep"]], 1, int(((~m["keep"]) & m["rank"].le(5)).sum()))
    return pd.DataFrame(rows)


def cascade_summary(t: pd.DataFrame) -> pd.DataFrame:
    g = t.groupby(["setup", "prompt_version"], sort=False)
    out = g.agg(runs=("direct_f1", "size"), selector_calls=("selector_calls_per_target", "mean"),
                agent_calls=("agent_calls_per_target", "mean"), kept=("kept", "mean"),
                precision=("direct_precision", "mean"), recall=("direct_recall", "mean"), f1=("direct_f1", "mean"),
                f1_min=("direct_f1", "min"), f1_max=("direct_f1", "max"), coverage=("coverage", "mean"))
    out["calls_per_target"] = out["selector_calls"] + out["agent_calls"]
    return out.reset_index()


def fill_table(rs: dict, labs: dict) -> pd.DataFrame:
    """C (tuning half, no new calls): for a target where tier 1 keeps nothing, one tier-2 comp, marked apart from
    tier 1 (direct precision of tier 1 is untouched). Fill rules, in order of preference: the agent's own peer
    answer (its score >= 1, best B3 rank first), else the unchanged selector's keep (best rank), else B3 rank 1.
    Reports how many targets get a comp and what the fill picks are by label (direct / adjacent / not / no label)."""
    tun = halves()["tuning"]
    lst = b3_list()
    lst = lst[lst["target_id"].isin(set(tun))]
    ak, v = _agent_keeps()
    score = v.set_index(KEY)["score"]
    lab = labs["all"].set_index(KEY)["score"]
    sel = rs["baseline"]["keeps"].drop_duplicates(KEY).set_index(KEY)["keep"].astype(bool)
    tiers = {"agent alone": ak.set_index(KEY)["keep"]}
    for name, r in rs.items():
        if r["kind"] == "unchanged" or r["prompt_version"] in ("2026-12-02b", "2026-12-02c"):
            tiers[f"selector {r['prompt_version']} {name}"] = r["keeps"].drop_duplicates(KEY).set_index(KEY)["keep"]
    rows = []
    for tier_name, t1 in tiers.items():
        d = lst.copy()
        idx = pd.MultiIndex.from_frame(d[KEY])
        d["t1"] = t1.reindex(idx, fill_value=False).astype(bool).to_numpy()
        d["agent_peer"] = pd.to_numeric(score.reindex(idx), errors="coerce").ge(1).to_numpy()
        d["sel"] = sel.reindex(idx, fill_value=False).to_numpy()
        d["grade"] = lab.reindex(idx).to_numpy()
        empty = d.groupby("target_id")["t1"].transform("sum").eq(0)
        for rule in ("agent peer", "agent peer, then selector", "agent peer, then selector, then B3 rank 1"):
            picks = []
            for t, g in d[empty].groupby("target_id"):
                g = g.sort_values("rank")
                cand = g[g["agent_peer"]]
                if cand.empty and "selector" in rule:
                    cand = g[g["sel"]]
                if cand.empty and "rank 1" in rule:
                    cand = g.head(1)
                if not cand.empty:
                    picks.append(cand.iloc[0])
            pk = pd.DataFrame(picks)
            n_empty = int(d.loc[empty, "target_id"].nunique())
            gr = pk["grade"] if len(pk) else pd.Series(dtype=float)
            rows.append({"tier1": tier_name, "fill_rule": rule, "targets": d["target_id"].nunique(),
                         "tier1_coverage": 1 - n_empty / d["target_id"].nunique(), "empty_targets": n_empty,
                         "filled": len(pk), "coverage_with_fill": (d["target_id"].nunique() - n_empty + len(pk))
                         / d["target_id"].nunique(),
                         "fill_direct": int(gr.eq(2).sum()), "fill_adjacent": int(gr.eq(1).sum()),
                         "fill_not": int(gr.eq(0).sum()), "fill_unlabelled": int(gr.isna().sum())})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- coverage: targets with a direct peer to find

def coverage_table(rs: dict, labs: dict) -> pd.DataFrame:
    """Per half and setup (counts only, after the checking records): how many targets have a direct peer among
    their labelled list pairs (the most a direct-only selector can honestly cover), how many each setup leaves
    empty, how many of those empty targets had a direct peer to find (missed), and what it keeps on targets with
    no direct peer (by label). Variant runs: tuning_run1-3 on the tuning half, checking_run1-3 on the checking half."""
    lab = labs["list"]
    ak, _ = _agent_keeps()
    setups: dict[str, list[pd.DataFrame]] = {"Fiona's agent": [ak]}
    setups["selector 2026-11-04a"] = [r["keeps"] for r in rs.values() if r["kind"] == "unchanged"]
    rows = []
    for half, targets in halves().items():
        sets = dict(setups)
        for v in ("2026-12-02b", "2026-12-02c"):
            files = [SEL / (RUN.format(v) + f"_{half}_run{i}") for i in (1, 2, 3)]
            if all((f / "tables" / "judgments.csv").exists() for f in files):
                sets[f"selector {v}"] = [progress.read_keeps(keeps_from_judgments(f)) for f in files]
        t = set(targets)
        L = lab[lab["target_id"].isin(t)]
        has_direct = L.groupby("target_id")["score"].apply(lambda x: bool((x == 2).any()))
        nd = set(has_direct.index[~has_direct])
        for name, ks in sets.items():
            for i, k in enumerate(ks):
                d = L.merge(k.drop_duplicates(KEY)[[*KEY, "keep"]], on=KEY, how="left")
                d["keep"] = d["keep"].eq(True)
                kept_t = set(d.loc[d["keep"], "target_id"])
                empty = set(has_direct.index) - kept_t
                on_nd = d[d["keep"] & d["target_id"].isin(nd)]
                # direct precision (target means) over every target with a keep, and over the targets with a direct
                # peer only: a keep on a no-direct target scores precision 0 and never touches recall
                pt = progress.per_target(d, 2)
                p_all, r_all = progress.target_means(pt)
                p_wd, _ = progress.target_means(pt[~pt.index.isin(nd)])
                rows.append({"half": half, "setup": name, "run": i + 1, "targets": len(has_direct),
                             "targets_with_direct": len(has_direct) - len(nd),
                             "achievable_coverage": (len(has_direct) - len(nd)) / len(has_direct),
                             "coverage": len(kept_t) / len(has_direct), "empty": len(empty),
                             "empty_no_direct_to_find": len(empty & nd), "empty_missed_direct": len(empty - nd),
                             "keeps_on_no_direct_targets": len(on_nd),
                             "of_which_adjacent": int(on_nd["score"].eq(1).sum()),
                             "of_which_not_a_peer": int(on_nd["score"].eq(0).sum()),
                             "no_direct_targets": len(nd), "no_direct_targets_with_a_keep": len(kept_t & nd),
                             "direct_precision": p_all, "direct_precision_targets_with_direct": p_wd,
                             "direct_recall": r_all})
    return pd.DataFrame(rows)


def coverage_summary(t: pd.DataFrame) -> pd.DataFrame:
    g = t.groupby(["half", "setup"], sort=False)
    return g.agg(runs=("run", "size"), targets=("targets", "first"), targets_with_direct=("targets_with_direct", "first"),
                 achievable_coverage=("achievable_coverage", "first"), coverage=("coverage", "mean"),
                 empty=("empty", "mean"), empty_no_direct_to_find=("empty_no_direct_to_find", "mean"),
                 empty_missed_direct=("empty_missed_direct", "mean"),
                 keeps_on_no_direct_targets=("keeps_on_no_direct_targets", "mean"),
                 of_which_adjacent=("of_which_adjacent", "mean"),
                 of_which_not_a_peer=("of_which_not_a_peer", "mean")).reset_index()


def both_halves_table(rs: dict, labs: dict) -> pd.DataFrame:
    """Notebook section 7b: every unchanged run, each 02b/02c run (its tuning and checking runs together) and Fiona's
    agent (its one tuning and one checking run together) scored on all 67 targets."""
    hv = halves()
    allt = hv["tuning"] + hv["checking"]
    ak, _ = _agent_keeps()
    rows = [{"prompt": "Fiona's agent", "run": "run1", **score_both(ak, labs, allt)}]
    rows += [{"prompt": "04a unchanged", "run": n, **score_both(r["keeps"], labs, allt)}
             for n, r in rs.items() if r["kind"] == "unchanged"]
    for v in ("2026-12-02b", "2026-12-02c"):
        for i in (1, 2, 3):
            dirs = [SEL / (RUN.format(v) + f"_{h}_run{i}") for h in ("tuning", "checking")]
            if not all((d / "tables" / "judgments.csv").exists() for d in dirs):
                continue
            k = pd.concat([progress.read_keeps(keeps_from_judgments(d)) for d in dirs])
            rows.append({"prompt": v[-3:], "run": f"run{i}", **score_both(k, labs, allt)})
    return pd.DataFrame(rows)


LABEL_ROUNDS = {"v3": "v3_final pairs", "r4_recheck": "round 4 re-checks", "r4_new": "round 4 new pairs"}
GRADES = {2.0: "direct", 1.0: "adjacent", 0.0: "not a peer"}


def label_tables() -> dict[str, pd.DataFrame]:
    """Notebook section 1: labels by round, how each outcome was decided, round 4's picks on and off the selector's
    list, reviewer agreement in round 4 (Kethan vs Riya), and the re-checked pairs' old vs new score."""
    import rubric_v3 as r3                     # 06_labels
    cur = v2.current()["rubric_v3"]
    fin = pd.read_csv(v2.path(cur["final_r4"]) / "final.csv", dtype={"target_id": str, "comp_id": str},
                      encoding="utf-8-sig")
    fin = fin[~fin["is_anchor"].astype(bool)].copy()
    fin["grade"] = fin["score"].map(GRADES)
    lst = b3_list()
    fin["on_list"] = pd.MultiIndex.from_frame(fin[KEY]).isin(pd.MultiIndex.from_frame(lst[KEY]))
    out = {}
    t = pd.crosstab(fin["label_round"], fin["grade"]).reindex(list(LABEL_ROUNDS))[list(GRADES.values())]
    t.index = [LABEL_ROUNDS[i] for i in t.index]
    t["pairs"] = t.sum(axis=1)
    t.loc["total"] = t.sum()
    out["labels_by_round.csv"] = t.rename_axis("labels").reset_index()
    src = pd.concat({o: pd.crosstab(fin["label_round"], fin[f"{o}_source"]).reindex(list(LABEL_ROUNDS))
                     for o in ("direct", "peer", "overall_call")}, axis=1).fillna(0).astype(int)
    src.index = [LABEL_ROUNDS[i] for i in src.index]
    src.columns = [f"{o}: {s}" for o, s in src.columns]
    out["labels_sources.csv"] = src.rename_axis("labels").reset_index()
    new = fin[fin["label_round"].eq("r4_new")]
    on = pd.crosstab(new["on_list"].map({True: "on the selector's list", False: "B3 ranks 11-15 (off list)"}),
                     new["grade"])[[g for g in GRADES.values() if g in set(new["grade"])]]
    out["labels_on_list.csv"] = on.rename_axis("round 4 new pairs").reset_index()
    r4 = r3._read(v2.out("06_labels") / "rubric_v3" / "round4" / "filled" / "round4_filled.csv")
    agr = r3.agreement(r3.scores(r4))
    out["labels_agreement_r4.csv"] = agr[agr["item"].isin(["direct", "peer", "overall_call"])][
        ["reviewers", "item", "pairs", "agreement", "kappa"]].reset_index(drop=True)
    old = pd.read_csv(v2.path(cur["final"]) / "final.csv", dtype={"target_id": str, "comp_id": str}, encoding="utf-8-sig")
    rc = fin[fin["label_round"].eq("r4_recheck")].merge(old, on=KEY, suffixes=("", "_old"))
    x = pd.crosstab(rc["score_old"].map(GRADES).rename("v3_final"), rc["score"].map(GRADES).rename("re-check"))
    order = [g for g in GRADES.values()][::-1]
    x = x.reindex(index=[g for g in order if g in x.index], columns=[g for g in order if g in x.columns]).fillna(0).astype(int)
    out["labels_recheck.csv"] = x.rename_axis("v3_final score").reset_index()
    return out


def coverage_split_summary(t: pd.DataFrame) -> pd.DataFrame:
    """Per half and setup (run means): direct precision over every target with a keep and over the targets with a
    direct peer only, recall, coverage, and how many no-direct targets got a keep. Its own table, so
    coverage_summary.csv (pinned by the site's ch7) keeps its columns."""
    g = t.groupby(["half", "setup"], sort=False)
    return g.agg(runs=("run", "size"), targets=("targets", "first"), targets_with_direct=("targets_with_direct", "first"),
                 no_direct_targets=("no_direct_targets", "first"),
                 no_direct_targets_with_a_keep=("no_direct_targets_with_a_keep", "mean"),
                 empty_missed_direct=("empty_missed_direct", "mean"), coverage=("coverage", "mean"),
                 direct_precision=("direct_precision", "mean"),
                 direct_precision_targets_with_direct=("direct_precision_targets_with_direct", "mean"),
                 direct_recall=("direct_recall", "mean")).reset_index()


# ---------------------------------------------------------------- CLI

def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["runs", "baseline", "rules", "votes", "errors", "agent", "variants", "cascade",
                                    "fill", "coverage", "both", "labels", "all"])
    args = ap.parse_args(argv)
    if hasattr(_sys.stdout, "reconfigure"):
        _sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    rs = runs()
    labs = {"list": labels("list"), "all": labels("all")}
    todo = (["runs", "baseline", "rules", "votes", "errors", "agent", "variants", "cascade", "fill", "coverage",
             "both", "labels"]
            if args.cmd == "all" else [args.cmd])
    written = {}
    for cmd in todo:
        if cmd == "runs":
            t = pd.DataFrame([{"run": n, "kind": r["kind"], "prompt_version": r["prompt_version"],
                               "pairs": r["pairs"], "file": Path(r["file"]).resolve().relative_to(
                                   v2.ROOT.resolve()).as_posix(), "sha256": sha(r["file"])} for n, r in rs.items()])
            written["runs.csv"] = save("runs.csv", t)
        elif cmd == "baseline":
            t = baseline_table(rs, labs)
            written["baseline.csv"] = save("baseline.csv", t)
        elif cmd == "rules":
            t = rules_table(rs, labs)
            written["rules.csv"] = save("rules.csv", t)
            t = rules_summary(t)
            written["rules_summary.csv"] = save("rules_summary.csv", t)
        elif cmd == "votes":
            t = votes_table(rs, labs)
            written["votes.csv"] = save("votes.csv", t)
        elif cmd == "errors":
            t = errors_table(rs, labs)
            written["errors_tuning.csv"] = save("errors_tuning.csv", t)
        elif cmd == "agent":
            t = agent_table(rs, labs)
            written["agent.csv"] = save("agent.csv", t)
        elif cmd == "variants":
            t = variants_table(rs, labs)
            written["variants.csv"] = save("variants.csv", t)
        elif cmd == "cascade":
            t = cascade_table(rs, labs)
            written["cascade.csv"] = save("cascade.csv", t)
            t = cascade_summary(t)
            written["cascade_summary.csv"] = save("cascade_summary.csv", t)
        elif cmd == "fill":
            t = fill_table(rs, labs)
            written["fill.csv"] = save("fill.csv", t)
        elif cmd == "coverage":
            full = coverage_table(rs, labs)
            written["coverage.csv"] = save("coverage.csv", full)
            written["coverage_split.csv"] = save("coverage_split.csv", coverage_split_summary(full))
            t = coverage_summary(full)
            written["coverage_summary.csv"] = save("coverage_summary.csv", t)
        elif cmd == "both":
            t = both_halves_table(rs, labs)
            written["both_halves.csv"] = save("both_halves.csv", t)
        elif cmd == "labels":
            for name, t in label_tables().items():
                written[name] = save(name, t)
        print(f"== {cmd}")
        print(t.round(3).to_string(index=False, max_rows=60))
    man_path = OUT / "manifest.json"
    man = json.loads(man_path.read_text(encoding="utf-8")) if man_path.exists() else {"tables": {}}
    for name, p in written.items():
        man["tables"][name] = {"written_at": stamp(), "sha256": sha(p),
                               "command": f"uv run python v2/09_analysis/scripts/selector_overlap.py {args.cmd}"}
    man["labels_final_r4"] = v2.current()["rubric_v3"].get("final_r4", "")
    man["script_sha256"] = sha(Path(__file__))
    man_path.write_text(json.dumps(man, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
