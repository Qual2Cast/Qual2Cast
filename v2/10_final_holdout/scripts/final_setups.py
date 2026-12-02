"""The final check with three setups (Michael, 2026-12-02): the pinned selector (prompt 2026-11-04a), prompt
2026-12-02c (Fiona's agent rubric in one call per target) and Fiona's agent (rubric v3, prompt 2026-11-29b, the
overall call). Locked like final_check.py: nothing runs without --final-check. Run once.

Declared before any holdout run (PROJECT_STATE.md, 2026-12-02):
  part 1  Barbara's 24 named direct-peer pairs (20 holdout targets; 19 Yes, 5 No; No is not a 0). Holdout companies
          are never in the comp pool, so each named peer is added to its (training) target's B3 list as one more candidate
          (alphabetical order hides it). Reported per setup: Yes pairs kept (of 19), No pairs kept (of 5). The
          selectors run 3 times on these 20 lists; the agent grades the 24 pairs once.
  part 2  the 160 holdout targets' B3 lists (pool: the 373 training firms). One run per selector setup; the agent on
          every list pair. Valuation (08_valuation/valuation.py, against "no matching"): B3 median and B3
          similarity-weighted (as final_check.py holdout), and each setup's kept comps (median of their multiples),
          kept-only and with the B3 median for a target where nothing is kept. Plus coverage.

  uv run python v2/10_final_holdout/scripts/final_setups.py lists --final-check   # candidates folders, pair files
  (selector: 04_selection/scripts/cosine_then_llm.py --b3 --candidates <out>/candidates_holdout ...;
   agent: 05_agent_grading/scripts/agent_loop.py --pairs file --pair-file <out>/agent_pairs_holdout.csv ...)
  uv run python v2/10_final_holdout/scripts/final_setups.py score --final-check   # part 1 and part 2 tables
Outputs: outputs-local/v2/10_final_holdout/final_check/setups_20261202/.
"""
from __future__ import annotations

import sys as _sys  # v2: shared paths (common/paths.py) put every component's scripts on the path
_sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "common"))
import paths as v2  # noqa: E402
v2.setup()

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import final_check as fc  # noqa: E402

OUT = v2.out("10_final_holdout") / "final_check" / "setups_20261202"
SEL = "selector_{}_{}"                      # selector run folders inside OUT: selector_<prompt>_<list set>[_runN]
AGENT_HOLDOUT, AGENT_DIRECT = "agent_v3_holdout", "agent_v3_direct_peers"
PROMPTS = {"2026-11-04a": "selector 04a (pinned)", "2026-12-02c": "selector 02c"}
COLS = ["target", "target_ticker", "rank", "comp", "comp_ticker", "similarity", "z", "in_top_k", "mutual",
        "topped_up", "selected"]


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def split_ids() -> tuple[list[str], list[str]]:
    s = pd.read_csv(v2.path(v2.current()["universe"]["split"]), dtype=str)
    return (s.loc[s["sample"] == "holdout", "IQ_COMPANY_ID"].tolist(),
            s.loc[s["sample"] == "training", "IQ_COMPANY_ID"].tolist())


def manifest() -> pd.DataFrame:
    m = pd.read_csv(fc.DIRECT / "manifest.csv", dtype=str)
    return m.rename(columns={"target_id": "target", "comp_id": "comp"})


def run_json(n_targets: int, pairs: int, targets: str) -> dict:
    pinned = json.loads((v2.path(v2.current()["retrieval"]["candidates"]) / "run.json").read_text(encoding="utf-8"))
    return {"run": "final_check_setups_20261202", "method": pinned["method"], "universe_run": pinned["universe_run"],
            "split_run": pinned["split_run"], "facet_source": pinned["facet_source"], "targets": targets,
            "n_targets": n_targets, "selected_pairs": pairs, "pool": "training"}


# ---------------------------------------------------------------- lists

def lists(final_check: bool = False, out: Path = OUT) -> Path:
    fc.require(final_check)
    import method1_candidates as m1
    hold, training = split_ids()
    _, top, run, S, ids = m1.build("all")
    # the builder must give the pinned training lists exactly (same variant), else stop
    pinned = pd.read_csv(v2.path(v2.current()["retrieval"]["candidates"]) / "candidates.csv", dtype=str)
    a = set(zip(*[pinned.loc[pinned["selected"].str.lower() == "true", c] for c in ("target", "comp")]))
    t = top[top["selected"] & top["target"].isin(training)]
    b = set(zip(t["target"], t["comp"]))
    if a != b:
        raise SystemExit(f"the rebuilt training lists differ from the pinned ones ({len(a ^ b)} pairs): stop")
    lst = top[top["selected"] & top["target"].isin(hold)].copy()
    if lst["comp"].isin(hold).any():
        raise SystemExit("a holdout company is in a comp list")
    out.mkdir(parents=True, exist_ok=True)
    c1 = out / "candidates_holdout"
    c1.mkdir(exist_ok=True)
    lst[[c for c in COLS if c in lst.columns]].to_csv(c1 / "candidates.csv", index=False)
    (c1 / "run.json").write_text(json.dumps(run_json(lst["target"].nunique(), len(lst), "holdout"), indent=1),
                                 encoding="utf-8")
    # part 1: each named peer added to its target's list as one more candidate
    m = manifest()
    pos = {c: i for i, c in enumerate(ids)}
    tick = pd.read_csv(v2.path(v2.current()["universe"]["universe"]), dtype=str).set_index("IQ_COMPANY_ID")["target_ciq_ticker"]
    extra = pd.DataFrame({"target": m["target"], "comp": m["comp"], "rank": np.nan,
                          "similarity": [float(S[pos[x], pos[y]]) for x, y in zip(m["target"], m["comp"])],
                          "z": np.nan, "in_top_k": False, "mutual": False, "topped_up": False, "selected": True})
    extra["target_ticker"], extra["comp_ticker"] = extra["target"].map(tick), extra["comp"].map(tick)
    # the 24 pairs' targets are training firms (their comps are holdout firms): their own B3 lists + the named peer
    own = top[top["selected"] & top["target"].isin(set(m["target"]))]
    dp = pd.concat([own[[c for c in COLS if c in own.columns]], extra[COLS]], ignore_index=True)
    c2 = out / "candidates_direct_peers"
    c2.mkdir(exist_ok=True)
    dp.to_csv(c2 / "candidates.csv", index=False)
    (c2 / "run.json").write_text(json.dumps(run_json(dp["target"].nunique(), len(dp), "direct_peers_20 (+ named peers)"),
                                            indent=1), encoding="utf-8")
    lst[["target", "comp"]].to_csv(out / "agent_pairs_holdout.csv", index=False)
    m[["target", "comp"]].to_csv(out / "agent_pairs_direct_peers.csv", index=False)
    info = {"created_at": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"), "holdout_targets": len(hold),
            "holdout_list_pairs": len(lst), "holdout_targets_with_list": int(lst["target"].nunique()),
            "direct_peer_targets": int(dp["target"].nunique()), "direct_peer_candidates": len(dp),
            "training_lists_match_pinned": True, "b3": {k: run[k] for k in ("variant", "split_run", "facets_version")},
            "declared": __doc__.split("Declared before any holdout run")[1].split("\n\n  uv run")[0].strip()}
    (out / "lists.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in info.items() if k != "declared"}, indent=1))
    return out


# ---------------------------------------------------------------- score

def selector_keeps(folder: Path) -> pd.DataFrame:
    j = pd.read_csv(folder / "tables" / "judgments.csv", dtype={"target": str, "comp": str})
    return j[["target", "comp"]].assign(keep=pd.to_numeric(j["score"]).eq(1))


def agent_keeps(folder: Path, fixed: Path | None = None) -> pd.DataFrame:
    """Keep = overall call yes on an ok pair. With `fixed` (supplementary, added 2026-12-02 after the declaration):
    the pairs re-run there with agent_loop.py --first-answer-at-turn-cap replace the same pairs of `folder`."""
    import agent_v3_eval as av
    v = av.read_run(folder)
    if fixed is not None:
        v = pd.concat([v, av.read_run(fixed)]).drop_duplicates(["target_id", "comp_id"], keep="last")
    k = av.keeps(v)["agent_overall"]
    return k.rename(columns={"target_id": "target", "comp_id": "comp"}).assign(keep=lambda x: x["keep"].astype(bool))


TURNCAP = "_turncap"            # supplementary: the official run's failed pairs re-run with the turn-cap fix
AGENT_FIXED = "Fiona's agent, failed pairs re-run with the turn-cap fix (supplementary)"


def part1(out: Path = OUT) -> pd.DataFrame:
    m = manifest()
    yes = m["Barbara - If Direct"].eq("Yes")
    rows = []
    setups = {PROMPTS[p]: [out / (SEL.format(p, "direct_peers") + f"_run{i}") for i in (1, 2, 3)] for p in PROMPTS}
    for name, folders in setups.items():
        for i, f in enumerate(folders, 1):
            if not (f / "tables" / "judgments.csv").exists():
                continue
            k = m.merge(selector_keeps(f), on=["target", "comp"], how="left")["keep"].eq(True)
            rows.append({"setup": name, "run": i, "yes_kept": int((k & yes).sum()), "yes_pairs": int(yes.sum()),
                         "no_kept": int((k & ~yes).sum()), "no_pairs": int((~yes).sum())})
    agent_runs = {"Fiona's agent": (out / AGENT_DIRECT, None)}
    if (out / (AGENT_DIRECT + TURNCAP) / "verdicts.csv").exists():
        agent_runs[AGENT_FIXED] = (out / AGENT_DIRECT, out / (AGENT_DIRECT + TURNCAP))
    for name, (folder, fixed) in agent_runs.items():
        if not (folder / "verdicts.csv").exists():
            continue
        k = m.merge(agent_keeps(folder, fixed), on=["target", "comp"], how="left")["keep"].eq(True)
        rows.append({"setup": name, "run": 1, "yes_kept": int((k & yes).sum()), "yes_pairs": int(yes.sum()),
                     "no_kept": int((k & ~yes).sum()), "no_pairs": int((~yes).sum())})
    t = pd.DataFrame(rows)
    if len(t):
        t["recall_yes"] = t["yes_kept"] / t["yes_pairs"]
    return t


def part2(out: Path = OUT) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    import agent_valuation as av
    import valuation as vl
    hold, training = split_ids()
    lst = pd.read_csv(out / "candidates_holdout" / "candidates.csv", dtype={"target": str, "comp": str})
    lst["similarity"] = pd.to_numeric(lst["similarity"])
    m = av.multiples()
    b3_median = vl.estimate(lst, m, how="median")
    results = {"no matching": vl.no_matching(hold, training, m), "B3 (median)": b3_median,
               "B3 (similarity-weighted mean)": vl.estimate(lst, m, weight="similarity")}
    kept_sets = {PROMPTS[p]: selector_keeps(out / SEL.format(p, "holdout")) for p in PROMPTS
                 if (out / SEL.format(p, "holdout") / "tables" / "judgments.csv").exists()}
    if (out / AGENT_HOLDOUT / "verdicts.csv").exists():
        kept_sets["Fiona's agent"] = agent_keeps(out / AGENT_HOLDOUT)
        if (out / (AGENT_HOLDOUT + TURNCAP) / "verdicts.csv").exists():
            kept_sets[AGENT_FIXED] = agent_keeps(out / AGENT_HOLDOUT, out / (AGENT_HOLDOUT + TURNCAP))
    cov = []
    for name, k in kept_sets.items():
        kept = lst.merge(k[k["keep"]][["target", "comp"]], on=["target", "comp"])
        est = vl.estimate(kept, m, how="median")
        results[f"{name}: kept comps"] = est
        fill = pd.concat([est, b3_median.loc[b3_median.index.difference(est.index)]])
        results[f"{name}: kept, else B3 median"] = fill
        graded = k.merge(lst[["target", "comp"]], on=["target", "comp"])
        cov.append({"setup": name, "list_pairs": len(lst), "graded_pairs": len(graded), "kept_pairs": len(kept),
                    "targets_with_list": lst["target"].nunique(), "targets_with_kept": kept["target"].nunique(),
                    "targets_with_estimate": len(est), "kept_per_target_median": kept.groupby("target").size().median()})
    actual = m.reindex(hold)
    return (vl.summary(results, actual, "no matching"), vl.bootstrap(results, actual, "no matching"),
            pd.DataFrame(cov))


def score(final_check: bool = False, out: Path = OUT) -> Path:
    fc.require(final_check)
    p1 = part1(out)
    summ, boot, cov = part2(out)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    res = out / f"results_{stamp}"
    res.mkdir(parents=True, exist_ok=False)
    p1.to_csv(res / "part1_direct_peers.csv", index=False)
    summ.to_csv(res / "part2_valuation_summary.csv")
    boot.to_csv(res / "part2_valuation_bootstrap.csv")
    cov.to_csv(res / "part2_coverage.csv", index=False)
    (res / "run.json").write_text(json.dumps({"created": stamp, "script_sha256": sha(Path(__file__))}, indent=1),
                                  encoding="utf-8")
    pd.set_option("display.width", 250)
    print("PART 1\n", p1.round(3).to_string(index=False))
    print("\nPART 2 coverage\n", cov.round(2).to_string(index=False))
    print("\nPART 2 valuation\n", summ.round(2).to_string())
    print("\n", boot.round(2).to_string())
    return res


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("part", choices=["lists", "score"])
    ap.add_argument("--final-check", action="store_true", help="required: this is the locked final check")
    args = ap.parse_args(argv)
    if hasattr(_sys.stdout, "reconfigure"):
        _sys.stdout.reconfigure(encoding="utf-8")
    try:
        out = {"lists": lists, "score": score}[args.part](args.final_check)
    except fc.Locked as e:
        ap.error(str(e))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
