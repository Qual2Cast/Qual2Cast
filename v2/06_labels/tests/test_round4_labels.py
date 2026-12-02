"""round4_labels.py: merging the reviewers' tabs and combining round 4 with the v3 sheet, on made-up tables."""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import round4_labels as r4l  # noqa: E402
import rubric_v3 as r3  # noqa: E402

DESC = ["target_offering", "comp_offering"]


def _blank(pairs):
    rows = []
    for p, t, c in pairs:
        row = {"pair": p, "is_anchor": "0", "target_id": t, "comp_id": c, "target_offering": f"o{t}",
               "comp_offering": f"o{c}"}
        for r in ("matthew", "barbara"):
            row |= {col: "" for col in r3.columns(r)}
        rows.append(row)
    return pd.DataFrame(rows)


def _tab(blank, reviewer, answers):
    t = blank[["pair", "is_anchor", "target_id", "comp_id", *DESC]].copy()
    for col in r3.columns(reviewer):
        t[col] = ""
    for i, a in enumerate(answers):
        for q, v in zip([r3.OVERALL, *r3.QUESTIONS], a):
            t.at[i, f"{q}_{reviewer}"] = v
    return t


def test_merge_tabs_keeps_names_and_checks_descriptions():
    b = _blank([("P001", "T1", "C1"), ("P002", "T1", "C2")])
    k = _tab(b, "kethan", [("yes",) * 5, ("no",) * 5])
    r = _tab(b, "riya", [("yes",) * 5, ("no",) * 5])
    m = r4l.merge_tabs(b, {"kethan": k, "riya": r})
    assert r3.reviewers_in(m) == ["kethan", "riya"]
    assert "same_product_matthew" not in m.columns and m["same_product_kethan"].tolist() == ["yes", "no"]
    r.loc[1, "comp_offering"] = "changed"
    with pytest.raises(SystemExit):
        r4l.merge_tabs(b, {"kethan": k, "riya": r})


def test_combine_rechecks_and_new_pairs():
    v3 = _blank([("P001", "T1", "C1"), ("P002", "T1", "C2")]).drop(columns=r3.columns("barbara"))
    for r in ("barbara", "terra"):
        for col in r3.columns(r):
            v3[col] = ""
    b4 = _blank([("P001", "T1", "C2"), ("P002", "T2", "C9")])      # round 4 ids: a re-check and a new pair
    r4 = r4l.merge_tabs(b4, {"kethan": _tab(b4, "kethan", [("yes",) * 5, ("no",) * 5]),
                             "riya": _tab(b4, "riya", [("yes",) * 5, ("yes",) * 5])})
    for col in r3.columns("terra"):
        r4[col] = ""
    r4.loc[1, [f"{q}_terra" for q in [r3.OVERALL, *r3.QUESTIONS]]] = "no"
    key = pd.DataFrame({"pair": ["P001", "P002"], "target_id": ["T1", "T2"], "comp_id": ["C2", "C9"],
                        "part": [r4l.RECHECK, "a_tier2_unlabelled"]})
    c = r4l.combine(v3, r4, key).set_index("pair")
    assert list(c.index) == ["P001", "P002", "R4-P002"]
    assert c.loc["P002", "label_round"] == "r4_recheck" and c.loc["P002", "wording"] == "mixed"
    assert c.loc["P002", "same_product_kethan"] == "yes"
    assert c.loc["P001", "label_round"] == "v3" and c.loc["P001", "same_product_kethan"] == ""
    assert c.loc["R4-P002", "label_round"] == "r4_new" and c.loc["R4-P002", "wording"] == "1127"
    assert c.loc["R4-P002", "same_product_terra"] == "no" and c.loc["R4-P002", "same_product_matthew"] == ""
    # a new pair that is already in the v3 sheet is refused
    key.loc[1, ["target_id", "comp_id"]] = ["T1", "C1"]
    r4.loc[1, ["target_id", "comp_id"]] = ["T1", "C1"]
    with pytest.raises(SystemExit):
        r4l.combine(v3, r4, key)
