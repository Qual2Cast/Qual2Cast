"""Selector error sheet for rubric-based error analysis (tuning half only).

Lists every labelled pair where the selector's keep disagrees with the direct-peer label in v3_final:
  missed  - reviewers call it a direct peer (score 2), the selector dropped it
  extra   - the selector kept it, reviewers do not call it a direct peer (adjacent or not a peer)

For each pair it shows the selector's own reason, the three votes (Matthew, Barbara, GPT-Terra) on each of the
four rubric questions, and which questions the majority answered "no". Blank columns are left for the reviewer of
the errors to fill: failed_question, error_category, fix_idea, notes.

Only run it on the tuning half. Reading checking-half pairs one by one defeats the split (PROGRESS.md).

  python v2/09_analysis/scripts/selector_errors.py --targets tuning_half.txt --out selector_errors_tuning.csv
  python v2/09_analysis/scripts/selector_errors.py --all --counts-only     # totals only, no pair list
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
FINAL = ROOT / "outputs-local/v2/06_labels/rubric_v3/final/terra_20261128T030942Z/final.csv"
VOTES = ROOT / "outputs-local/v2/06_labels/rubric_v3/judge/terra_20261128T030942Z/filled_with_terra.csv"
SELECTOR = ROOT / ("outputs-local/v1a/04_selection/b3_selector_candidates_2026-11-04a_claude-cli_claude-sonnet-5-5"
                   "/tables/judgments.csv")
QUESTIONS = ["same_product", "same_customers", "same_revenue_model", "same_chain_step"]
WHO = ["matthew", "barbara", "terra"]
KEY = ["target_id", "comp_id"]


def yes(s: pd.Series) -> pd.Series:
    v = s.astype(str).str.strip().str.casefold()
    return v.map(lambda x: True if x in ("yes", "y", "true", "1") else False if x in ("no", "n", "false", "0")
                 else pd.NA)


def read_targets(path: Path) -> set[str]:
    if path.suffix.lower() == ".csv":
        return set(pd.read_csv(path, dtype=str)["target_id"].str.strip())
    return {l.strip() for l in path.read_text(encoding="utf-8-sig").splitlines() if l.strip()}


def build() -> pd.DataFrame:
    final = pd.read_csv(FINAL, dtype={"target_id": str, "comp_id": str}, encoding="utf-8-sig")
    final = final[~final["is_anchor"].astype(str).str.casefold().eq("true")]
    votes = pd.read_csv(VOTES, dtype=str, encoding="utf-8-sig")
    sel = pd.read_csv(SELECTOR, dtype={"target": str, "comp": str}).rename(
        columns={"target": "target_id", "comp": "comp_id"})
    sel["kept"] = pd.to_numeric(sel["score"]).eq(1)

    d = final.merge(sel[KEY + ["kept", "reason", "rank", "target_ticker", "comp_ticker", "comp_company"]],
                    on=KEY, how="left")
    vcols = ["target_company"] + [f"{q}_{w}" for q in QUESTIONS + ["overall_call"] for w in WHO] + [
        "target_offering", "comp_offering", "target_customers", "comp_customers"]
    d = d.merge(votes[KEY + vcols], on=KEY, how="left")
    d["selector_judged"] = d["kept"].notna()
    d["kept"] = d["kept"].fillna(False).astype(bool)
    d["direct"] = d["direct"].astype(str).str.casefold().eq("true")
    d["peer"] = d["peer"].astype(str).str.casefold().eq("true")

    for q in QUESTIONS:
        v = pd.concat([yes(d[f"{q}_{w}"]) for w in WHO], axis=1)
        d[f"{q}_yes_votes"] = v.eq(True).sum(axis=1).astype(str) + "/" + v.notna().sum(axis=1).astype(str)
        d[f"{q}_majority_no"] = v.eq(False).sum(axis=1) >= 2
    d["majority_no_on"] = d.apply(
        lambda r: ", ".join(q.removeprefix("same_") for q in QUESTIONS if r[f"{q}_majority_no"]), axis=1)

    d["error"] = pd.NA
    d.loc[d["direct"] & ~d["kept"], "error"] = "missed"
    d.loc[~d["direct"] & d["kept"], "error"] = "extra"
    d["label"] = d["direct"].map({True: "direct"}).fillna(d["peer"].map({True: "adjacent", False: "not a peer"}))
    return d


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--targets", type=Path, help="tuning-half target ids (.txt one per line, or .csv with target_id)")
    g.add_argument("--all", action="store_true", help="all 67 targets (use with --counts-only)")
    p.add_argument("--counts-only", action="store_true", help="print totals only, no pair list")
    p.add_argument("--out", type=Path, default=Path("selector_errors_tuning.csv"))
    a = p.parse_args()

    d = build()
    if a.targets:
        keep = read_targets(a.targets)
        unknown = keep - set(d["target_id"])
        if unknown:
            print(f"warning: {len(unknown)} target ids not in v3_final: {sorted(unknown)[:5]}...")
        d = d[d["target_id"].isin(keep)]
    elif not a.counts_only:
        raise SystemExit("--all lists checking-half pairs too; add --counts-only, or pass --targets tuning_half.txt")

    e = d[d["error"].notna()]
    print(f"targets {d['target_id'].nunique()}, labelled pairs {len(d)}, direct peers {int(d['direct'].sum())}, "
          f"kept {int(d['kept'].sum())}, not judged by selector {int((~d['selector_judged']).sum())}")
    print(f"missed direct peers {int((e['error'] == 'missed').sum())}; extra keeps "
          f"{int((e['error'] == 'extra').sum())} ({(e[e['error'] == 'extra']['label'].value_counts().to_dict())})")
    if a.counts_only:
        return

    cols = ["error", "label", "target_ticker", "target_company", "comp_ticker", "comp_company", "rank", "reason",
            "majority_no_on"] + [f"{q}_yes_votes" for q in QUESTIONS] + [
            "direct_source", "peer_source", "target_offering", "comp_offering", "target_customers", "comp_customers",
            "target_id", "comp_id"]
    out = e[cols].assign(failed_question="", error_category="", fix_idea="", notes="")
    out = out.sort_values(["error", "target_ticker", "rank"])
    out.to_csv(a.out, index=False, encoding="utf-8-sig")
    print(f"wrote {len(out)} rows to {a.out}")


if __name__ == "__main__":
    main()