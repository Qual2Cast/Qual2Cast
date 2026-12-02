"""The rubric v3 agent (agent_loop.py --rubric v3): pairs to run, keeps for the ledger, and agreement
with the reviewers question by question. No model calls.

  pairs  the labelled v3_final pairs of the targets in --targets (e.g. a tuning or checking half), as a
         --pairs file for agent_loop.py (target, comp). Anchors are never in v3_final.
  score  one agent run (its verdicts.csv): writes, in <run>/eval_v3/,
           keeps_agent_2.csv     keep = derived score 2 (direct-peer filter)
           keeps_agent_ge1.csv   keep = derived score >= 1 (any-peer filter)
           keeps_agent_overall.csv keep = the agent's own overall call is yes (the rubric's first question;
                                 not part of the derived score). On 12 tuning targets it kept 31/34 direct peers
                                 (derived score 2: 25/34), because a strict question-1 answer drops the score
           (target_id, comp_id, keep: the format of progress.py --keeps; insufficient or invalid = not kept)
           agreement.csv         per question and the overall call: n, yes rate, raw agreement and Cohen's
                                 kappa of the agent with Matthew, Barbara, the LLM judge (terra) and, where the
                                 two reviewers agree, with their agreed answer
           grade_confusion.csv   agent's derived grade vs the v3_final grade
           summary.md            the two tables in words
         With --targets, only pairs of those targets are scored (keep the checking half closed while tuning).

Run:
  uv run python v2/05_agent_grading/scripts/agent_v3_eval.py pairs --targets tuning_half.txt --out tuning_pairs.csv
  uv run python v2/05_agent_grading/scripts/agent_loop.py --rubric v3 --pairs file --pair-file tuning_pairs.csv ...
  uv run python v2/05_agent_grading/scripts/agent_v3_eval.py score --run <agent run folder> --targets tuning_half.txt
  uv run python v2/09_analysis/scripts/progress.py score --keeps <run>/eval_v3/keeps_agent_2.csv --targets tuning_half.txt
"""

from __future__ import annotations

import sys as _sys
_sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "common"))
import paths as v2  # noqa: E402
v2.setup()

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score

import cohorts  # noqa: E402  (06_labels)

QUESTIONS = ["overall_call", "same_product", "same_customers", "same_revenue_model", "same_chain_step"]
KEY = ["target_id", "comp_id"]
HUMANS = ["matthew", "barbara"]


def read_targets(path: Path | None) -> set[str] | None:
    if path is None:
        return None
    return {x.strip() for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()}


def labelled_pairs(targets: set[str] | None = None) -> pd.DataFrame:
    lab = cohorts.load("v3_final")
    if targets is not None:
        lab = lab[lab["target_id"].isin(targets)]
    return lab.reset_index(drop=True)


def read_run(run: Path) -> pd.DataFrame:
    v = pd.read_csv(Path(run) / "verdicts.csv", dtype={"target": str, "comp": str})
    missing = {"overall_call", "same_product"} - set(v.columns)
    if missing:
        raise SystemExit(f"{run} is not a --rubric v3 run (no {sorted(missing)} columns)")
    return v.rename(columns={"target": "target_id", "comp": "comp_id"})


def keeps(v: pd.DataFrame) -> dict[str, pd.DataFrame]:
    g = pd.to_numeric(v["score"], errors="coerce").where(v["status"].eq("ok"))
    overall = v["overall_call"].astype(str).str.strip().str.lower().eq("yes") & v["status"].eq("ok")
    return {"agent_2": v[KEY].assign(keep=g.eq(2).astype(int)),
            "agent_ge1": v[KEY].assign(keep=g.ge(1).astype(int)),
            "agent_overall": v[KEY].assign(keep=overall.astype(int))}


def _yes(s: pd.Series) -> pd.Series:
    """yes/no/True/False -> 1.0/0.0, anything else NaN."""
    m = {"yes": 1.0, "true": 1.0, "1": 1.0, "1.0": 1.0, "no": 0.0, "false": 0.0, "0": 0.0, "0.0": 0.0}
    return s.map(lambda x: m.get(str(x).strip().casefold(), np.nan))


def reference_answers() -> pd.DataFrame:
    """Per labelled pair: each question's answer from Matthew, Barbara, the judge (terra) and the agreed answer
    (where Matthew and Barbara give the same), as 1/0/NaN."""
    cur = v2.current()["rubric_v3"]
    sc = pd.read_csv(v2.path(cur["scores"]) / "scores.csv", dtype={"target_id": str, "comp_id": str},
                     encoding="utf-8-sig")
    jd = pd.read_csv(v2.path(cur["judge"]) / "judge_answers.csv", dtype={"target_id": str, "comp_id": str},
                     encoding="utf-8-sig")
    ref = sc[KEY].copy()
    for q in QUESTIONS:
        for h in HUMANS:
            ref[f"{q}_{h}"] = _yes(sc[f"{q}_{h}"])
        a, b = ref[f"{q}_matthew"], ref[f"{q}_barbara"]
        ref[f"{q}_agreed"] = a.where(a.eq(b))
    jd = jd[KEY + [f"{q}_terra" for q in QUESTIONS]].copy()
    for q in QUESTIONS:
        jd[f"{q}_terra"] = _yes(jd[f"{q}_terra"])
    return ref.merge(jd, on=KEY, how="left")


def agreement(v: pd.DataFrame, ref: pd.DataFrame) -> pd.DataFrame:
    d = v[KEY + QUESTIONS].copy()
    for q in QUESTIONS:
        d[q] = _yes(d[q])
    d = d.merge(ref, on=KEY, how="inner")
    rows = []
    for q in QUESTIONS:
        for who in ["matthew", "barbara", "terra", "agreed"]:
            x, y = d[q], d[f"{q}_{who}"]
            ok = x.notna() & y.notna()
            n = int(ok.sum())
            kappa = (cohen_kappa_score(x[ok], y[ok]) if n and x[ok].nunique() + y[ok].nunique() > 2
                     else np.nan)
            rows.append({"question": q, "vs": who, "n": n,
                         "agent_yes_rate": round(float(x[ok].mean()), 3) if n else np.nan,
                         "ref_yes_rate": round(float(y[ok].mean()), 3) if n else np.nan,
                         "raw_agreement": round(float((x[ok] == y[ok]).mean()), 3) if n else np.nan,
                         "kappa": round(float(kappa), 3) if kappa == kappa else np.nan})
    return pd.DataFrame(rows)


def grade_confusion(v: pd.DataFrame, lab: pd.DataFrame) -> pd.DataFrame:
    d = v[KEY + ["status", "score"]].merge(lab[KEY + ["grade"]], on=KEY, how="inner")
    agent = pd.to_numeric(d["score"], errors="coerce").where(d["status"].eq("ok"))
    d["agent"] = agent.map(lambda g: "none" if g != g else str(int(g)))
    d["v3_final"] = d["grade"].map(lambda g: str(int(g)))
    return pd.crosstab(d["v3_final"], d["agent"]).reindex(index=["2", "1", "0"]).fillna(0).astype(int)


def summary(run: Path, v: pd.DataFrame, agr: pd.DataFrame, conf: pd.DataFrame, targets: Path | None) -> str:
    lines = [f"# Rubric v3 agent: {run.name}", "",
             f"Pairs scored: {len(v)} ({v['target_id'].nunique()} targets)"
             + (f", targets in {targets.name}" if targets else "") + ".",
             f"Status: {v['status'].value_counts().to_dict()}.", "",
             "## Derived grade vs v3_final (rows: v3_final, columns: agent)", "", conf.to_markdown(), "",
             "## Per-question agreement", "", agr.to_markdown(index=False), ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pairs")
    p.add_argument("--targets", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    s = sub.add_parser("score")
    s.add_argument("--run", type=Path, required=True)
    s.add_argument("--targets", type=Path)
    args = ap.parse_args(argv)

    if args.cmd == "pairs":
        lab = labelled_pairs(read_targets(args.targets))
        lab[KEY].rename(columns={"target_id": "target", "comp_id": "comp"}).to_csv(args.out, index=False)
        print(f"{len(lab)} pairs, {lab['target_id'].nunique()} targets -> {args.out}")
        return

    targets = read_targets(args.targets)
    v = read_run(args.run)
    lab = labelled_pairs(targets)
    v = v.merge(lab[KEY], on=KEY, how="inner")
    if v.empty:
        raise SystemExit("no labelled v3_final pairs in this run for these targets")
    out = Path(args.run) / "eval_v3"
    out.mkdir(exist_ok=True)
    for name, k in keeps(v).items():
        k.to_csv(out / f"keeps_{name}.csv", index=False)
    agr = agreement(v, reference_answers())
    agr.to_csv(out / "agreement.csv", index=False)
    conf = grade_confusion(v, lab)
    conf.to_csv(out / "grade_confusion.csv")
    text = summary(Path(args.run), v, agr, conf, args.targets)
    (out / "summary.md").write_text(text, encoding="utf-8")
    print(text)
    print(f"keeps and tables: {out}")


if __name__ == "__main__":
    main()
