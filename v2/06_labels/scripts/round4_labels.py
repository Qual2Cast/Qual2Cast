"""Round 4 of rubric v3 (the last reviewer round) into the headline labels.

Round 4 (round4_sheet.py: 118 blind pairs, 11-27 key wording) was filled by Kethan and Riya in the Google Sheet's
tabs `Kethan` and `riya` (last edit 2026-11-30; CSV exports received 2026-12-02). Their own names are kept: column
sets <question>_kethan and <question>_riya (Michael, 2026-12-02).

  uv run python v2/06_labels/scripts/round4_labels.py import <Kethan tab>.csv <riya tab>.csv
      filled/raw/<reviewer>.csv (byte-for-byte copies), filled/round4_filled.csv (the blank sheet's pairs and
      description columns + both reviewers' column sets), filled/manifest.json; prints rubric_v3 check
  uv run python v2/06_labels/scripts/round4_labels.py judge-pairs
      filled/judge_pairs_new.txt: the 88 pairs that are not in v3_final (parts a_*), for judge_v3.py run --pairs
  uv run python v2/06_labels/scripts/judge_v3.py run --backend codex --model gpt-5.6-terra --name terra
      --sheet outputs-local/v2/06_labels/rubric_v3/round4/round4_sheet.csv
      --pairs outputs-local/v2/06_labels/rubric_v3/round4/filled/judge_pairs_new.txt
      --out outputs-local/v2/06_labels/rubric_v3/judge/terra_round4_<UTC stamp>
  uv run python v2/06_labels/scripts/judge_v3.py collect <that run dir>
      --filled outputs-local/v2/06_labels/rubric_v3/round4/filled/round4_filled.csv
  uv run python v2/06_labels/scripts/round4_labels.py combine <that run dir>
      combined/filled_v3_r4.csv: the v3 sheet with GPT-Terra (current.toml [rubric_v3] judge, 323 pairs) plus
      Kethan's and Riya's answers on the 30 re-checked pairs, plus the 88 new pairs (pair id R4-<round 4 id>) with
      their answers and GPT-Terra's; label_round (v3 / r4_recheck / r4_new) and wording (pre_1127: Matthew and
      Barbara only; mixed: all four; 1127: Kethan and Riya only)
  uv run python v2/06_labels/scripts/rubric_v3.py final <combined csv> <out dir> --judge terra --majority
      the labels: on the 30 re-checks the majority of four humans, GPT-Terra's answer on file only on 2-2; on the
      88 new pairs Kethan and Riya where they agree, else GPT-Terra (2 of 3)
"""

from __future__ import annotations

import sys as _sys
_sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "common"))
import paths as v2  # noqa: E402
v2.setup()

import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

import rubric_v3 as r3

R4 = v2.out("06_labels") / "rubric_v3" / "round4"
FILLED = R4 / "filled"
COMBINED = R4 / "combined"
REVIEWERS = ["kethan", "riya"]
NEW_PARTS = ("a_tier1_unlabelled", "a_tier2_unlabelled")
RECHECK = "c_tiebreak_check"
NEW_PREFIX = "R4-"
SOURCE_NOTE = ("Google Sheets CSV exports of round4_sheet.xlsx tabs `Kethan` and `riya` (last edit 2026-11-30), "
               "attached by Michael on 2026-12-02")


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def rel(path: Path) -> str:
    p = Path(path).resolve()
    try:
        return p.relative_to(v2.ROOT.resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def keep_old(path: Path) -> None:
    """Move a file that is about to be replaced to history/<stamp>/ next to it."""
    if path.exists():
        hist = path.parent / "history" / stamp() / path.name
        hist.parent.mkdir(parents=True, exist_ok=True)
        path.replace(hist)


def blank() -> pd.DataFrame:
    return r3._read(R4 / "round4_sheet.csv")


def key() -> pd.DataFrame:
    return pd.read_csv(R4 / "round4_key.csv", dtype=str)


# ---------------------------------------------------------------- import

def merge_tabs(sheet: pd.DataFrame, tabs: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """The blank sheet without its (empty) reviewer columns, plus each tab's own column set. A tab must hold the
    same pairs as the blank sheet with the same target and comp ids and description columns."""
    desc = [c for c in sheet.columns if c not in r3.reviewer_columns(sheet)]
    out = sheet[desc].copy()
    base = out.set_index("pair")
    for name, tab in tabs.items():
        if set(tab["pair"]) != set(out["pair"]):
            raise SystemExit(f"{name}: the tab's pairs differ from the blank sheet's")
        t = tab.set_index("pair")
        for c in desc:
            if c == "pair":
                continue
            if c not in t.columns:
                raise SystemExit(f"{name}: no column {c}")
            diff = [p for p in base.index if str(base.at[p, c]).strip() != str(t.at[p, c]).strip()]
            if diff:
                raise SystemExit(f"{name}: column {c} differs from the blank sheet on {diff[:5]}")
        cols = [c for c in r3.columns(name) if c in t.columns]
        if f"same_product_{name}" not in cols:
            raise SystemExit(f"{name}: no {name} column set")
        out = out.merge(t[cols].reset_index(), on="pair", how="left", sort=False)
    return out.fillna("")


def import_tabs(paths: list[Path], out: Path = FILLED) -> pd.DataFrame:
    tabs, raw = {}, {}
    for p in paths:
        tab = r3._read(p)
        names = [r for r in r3.reviewers_in(tab) if r in REVIEWERS]
        if len(names) != 1:
            raise SystemExit(f"{p}: expected one of {REVIEWERS}'s column sets, found {r3.reviewers_in(tab)}")
        tabs[names[0]], raw[names[0]] = tab, Path(p)
    if sorted(tabs) != sorted(REVIEWERS):
        raise SystemExit(f"need one tab per reviewer {REVIEWERS}; got {sorted(tabs)}")
    merged = merge_tabs(blank(), {r: tabs[r] for r in REVIEWERS})
    (out / "raw").mkdir(parents=True, exist_ok=True)
    for r, p in raw.items():
        dest = out / "raw" / f"{r}.csv"
        if dest.exists() and sha(dest) != sha(p):
            keep_old(dest)
        if not dest.exists():
            shutil.copyfile(p, dest)
    dest = out / "round4_filled.csv"
    keep_old(dest)
    merged.to_csv(dest, index=False, encoding="utf-8-sig")
    problems = r3.check_sheet(merged, REVIEWERS)
    problems.to_csv(out / "check.csv", index=False)
    info = {"created_at": stamp(), "source": SOURCE_NOTE, "reviewers": REVIEWERS,
            "names": "kept as the reviewers' own (Michael, 2026-12-02); the sheet was built for matthew and barbara",
            "pairs": len(merged), "problems": len(problems),
            "raw_sha256": {f"raw/{r}.csv": sha(out / "raw" / f"{r}.csv") for r in REVIEWERS},
            "blank_sheet": rel(R4 / "round4_sheet.csv"), "blank_sheet_sha256": sha(R4 / "round4_sheet.csv"),
            "round4_filled_sha256": sha(dest),
            "command": "uv run python v2/06_labels/scripts/round4_labels.py import <Kethan tab>.csv <riya tab>.csv"}
    (out / "manifest.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(f"wrote {rel(dest)}: {len(merged)} pairs; check: "
          + ("complete, no problems" if problems.empty else f"{len(problems)} problems (check.csv)"))
    if len(problems):
        print(problems.to_string(index=False))
    return merged


# ---------------------------------------------------------------- judge pairs

def judge_pairs(out: Path = FILLED) -> Path:
    k = key()
    ids = k.loc[k["part"].isin(NEW_PARTS), "pair"].tolist()
    dest = out / "judge_pairs_new.txt"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(ids) + "\n", encoding="utf-8")
    print(f"wrote {rel(dest)}: {len(ids)} pairs")
    return dest


# ---------------------------------------------------------------- combine

def combine(v3_filled: pd.DataFrame, r4_filled: pd.DataFrame, k: pd.DataFrame, judge: str = "terra") -> pd.DataFrame:
    """One filled sheet for rubric_v3.py final: every v3 pair (Matthew, Barbara, the judge), Kethan's and Riya's
    answers added on the re-checked pairs, and the new pairs appended with their own answers and the judge's."""
    r4cols = [c for r in REVIEWERS for c in r3.columns(r)]
    jcols = r3.columns(judge)
    parts = k.set_index("pair")["part"]
    r4 = r4_filled.copy()
    r4["part"] = r4["pair"].map(parts)
    if r4["part"].isna().any():
        raise SystemExit("round 4 pairs missing from round4_key.csv")
    v3 = v3_filled.copy()
    v3["label_round"], v3["wording"] = "v3", "pre_1127"
    for c in r4cols:
        v3[c] = ""
    at = {kk: i for i, kk in enumerate(zip(v3["target_id"], v3["comp_id"]))}
    rechecks = r4[r4["part"].eq(RECHECK)]
    for _, row in rechecks.iterrows():
        i = at.get((row["target_id"], row["comp_id"]))
        if i is None:
            raise SystemExit(f"re-check {row['pair']} is not in the v3 sheet")
        for c in r4cols:
            v3.iat[i, v3.columns.get_loc(c)] = row.get(c, "")
        v3.iat[i, v3.columns.get_loc("label_round")] = "r4_recheck"
        v3.iat[i, v3.columns.get_loc("wording")] = "mixed"
    new = r4[r4["part"].isin(NEW_PARTS)].copy()
    clash = [kk for kk in zip(new["target_id"], new["comp_id"]) if kk in at]
    if clash:
        raise SystemExit(f"new round 4 pairs already in the v3 sheet: {clash[:5]}")
    if new[jcols].eq("").all(axis=1).any():
        missing = new.loc[new[jcols].eq("").all(axis=1), "pair"].tolist()
        print(f"note: {len(missing)} new pairs have no {judge} answer yet: {missing[:10]}")
    new["pair"] = NEW_PREFIX + new["pair"]
    new["label_round"], new["wording"] = "r4_new", "1127"
    new = new.drop(columns=["part"])
    for c in v3.columns:
        if c not in new.columns:
            new[c] = ""
    return pd.concat([v3, new[v3.columns]], ignore_index=True).fillna("")


def combine_cmd(judge_run: Path, out: Path = COMBINED) -> Path:
    cur = v2.current()["rubric_v3"]
    v3_path = v2.path(cur["judge"]) / "filled_with_terra.csv"
    r4_path = Path(judge_run) / "filled_with_terra.csv"
    if not r4_path.exists():
        raise SystemExit(f"{r4_path} missing: run judge_v3.py collect {judge_run} --filled "
                         f"{rel(FILLED / 'round4_filled.csv')} first")
    combined = combine(r3._read(v3_path), r3._read(r4_path), key())
    problems = r3.check_sheet(combined)
    bad = problems[problems["problem"] != "not scored yet"]
    if len(bad):
        raise SystemExit("the combined sheet doesn't pass rubric_v3 check:\n" + bad.to_string(index=False))
    out.mkdir(parents=True, exist_ok=True)
    dest = out / "filled_v3_r4.csv"
    keep_old(dest)
    combined.to_csv(dest, index=False, encoding="utf-8-sig")
    counts = combined.groupby("label_round").size().to_dict()
    info = {"created_at": stamp(), "pairs": len(combined), "by_label_round": counts,
            "reviewers": r3.reviewers_in(combined),
            "inputs": {"v3_filled_with_terra": rel(v3_path), "round4_filled_with_terra": rel(r4_path),
                       "round4_key": rel(R4 / "round4_key.csv")},
            "inputs_sha256": {"v3_filled_with_terra": sha(v3_path), "round4_filled_with_terra": sha(r4_path),
                              "round4_key": sha(R4 / "round4_key.csv"), "round4_labels.py": sha(Path(__file__))},
            "output_sha256": sha(dest),
            "command": f"uv run python v2/06_labels/scripts/round4_labels.py combine {rel(judge_run)}"}
    (out / "manifest.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(f"wrote {rel(dest)}: {len(combined)} pairs {counts}")
    return dest


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("import", help="raw tab copies and round4_filled.csv")
    i.add_argument("tabs", nargs=2, type=Path)
    sub.add_parser("judge-pairs", help="the 88 new pairs' ids for judge_v3.py")
    c = sub.add_parser("combine", help="v3 + round 4 filled sheet for rubric_v3.py final")
    c.add_argument("judge_run", type=Path)
    args = ap.parse_args(argv)
    if hasattr(_sys.stdout, "reconfigure"):
        _sys.stdout.reconfigure(encoding="utf-8")
    if args.cmd == "import":
        import_tabs(args.tabs)
    elif args.cmd == "judge-pairs":
        judge_pairs()
    else:
        combine_cmd(args.judge_run)


if __name__ == "__main__":
    main()
