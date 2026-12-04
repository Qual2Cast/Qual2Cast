"""Facts for Judging comps (judging.qmd). Pattern: see ch2_data.py.

Rubric v3 structure comes from the blind sheet as written (outputs-local/v2/06_labels/rubric_v3/rubric_v3_sheet.csv).
Rubric v3 agreement (v3_* facts) comes from Matthew's and Barbara's filled sheet, scored by
v2/06_labels/scripts/rubric_v3.py (scores/20261128T001954Z, pinned in v2/current.toml [rubric_v3]).
The "before" comparison (bm_* facts) is on the labels from before rubric v3:
  - Barbara: dev_293, her old 0/1/2 form (v1a/06_labels cohorts.py: barbara_293/review/pairs.csv, score_barbara);
  - Matthew: matthew_v2_262, rubric v2 four yes/no questions with the score derived (round3/round3_scores_v2.csv).
They used different rubrics, so their kappa mixes person and rubric (GRADING_REVIEW.md).

Cohen's kappa here is unweighted: (observed agreement - chance agreement) / (1 - chance agreement), with chance from
each rater's own marginals. Peer = grade 1 or 2. The same numbers come out of sklearn's cohen_kappa_score, which
v2/05_agent_grading/scripts/filter_comparison.py used for agreement.csv and filters.csv (the tests check this).
"""

from __future__ import annotations

import csv

import numpy as np
import pandas as pd

from facts.common import fact, pinned


def _n(x) -> str:
    return f"{int(x):,}"


def _pct(x: float, digits: int = 1) -> str:
    return f"{100 * x:.{digits}f}%"


def _k(x: float) -> str:
    return f"{x:.2f}".replace("-", "−")


def cohen_kappa(a, b) -> float:
    """Unweighted Cohen's kappa of two equal-length label sequences."""
    a, b = np.asarray(a), np.asarray(b)
    cats = np.union1d(a, b)
    po = float((a == b).mean())
    pe = float(sum((a == c).mean() * (b == c).mean() for c in cats))
    return (po - pe) / (1 - pe)


# ---------------------------------------------------------------- rubric v3 sheet (structure only; not yet filled)
_sheet_path = pinned("rubric_v3_sheet")
with open(_sheet_path, encoding="utf-8-sig", newline="") as fh:
    _header_row = next(i for i, row in enumerate(csv.reader(fh)) if row and row[0] == "pair")   # key rows sit above
_sheet = pd.read_csv(_sheet_path, skiprows=_header_row, dtype=str, encoding="utf-8-sig")
_reviewers = [c.removeprefix("overall_call_") for c in _sheet.columns if c.startswith("overall_call_")]
_questions = [c for c in _sheet.columns if c.endswith(f"_{_reviewers[0]}") and c.startswith(("overall_call_", "same_"))]
_score_questions = [c for c in _questions if c.startswith("same_")]
_anchor = _sheet["is_anchor"].astype(int) == 1

rubric_questions = fact("rubric_questions", len(_questions), str(len(_questions)), source="rubric_v3_sheet")
rubric_score_questions = fact("rubric_score_questions", len(_score_questions), str(len(_score_questions)),
                              source="rubric_v3_sheet")
rubric_pairs = fact("rubric_pairs", len(_sheet), _n(len(_sheet)), source="rubric_v3_sheet")
rubric_targets = fact("rubric_targets", _sheet["target_id"].nunique(), _n(_sheet["target_id"].nunique()),
                      source="rubric_v3_sheet")
rubric_anchors = fact("rubric_anchors", int(_anchor.sum()), _n(_anchor.sum()), source="rubric_v3_sheet")
rubric_scored_pairs = fact("rubric_scored_pairs", int((~_anchor).sum()), _n((~_anchor).sum()), source="rubric_v3_sheet")
rubric_reviewer_sets = fact("rubric_reviewer_sets", len(_reviewers), str(len(_reviewers)), source="rubric_v3_sheet")

# ---------------------------------------------------------------- Barbara (old form) vs Matthew (rubric v2)
_barb = pd.read_csv(pinned("labels_barbara_dev293"), dtype={"target_id": str, "comp_id": str})
_matt = pd.read_csv(pinned("labels_matthew_v2"), dtype={"target_id": str, "comp_id": str}, encoding="utf-8-sig")
_bm = _matt.merge(_barb[["target_id", "comp_id", "score_barbara"]].rename(columns={"score_barbara": "barbara"}),
                  on=["target_id", "comp_id"], how="inner")
_bm = _bm[_bm["barbara"].notna() & _bm["score_matthew"].notna()]
_b, _m = _bm["barbara"].astype(float), _bm["score_matthew"].astype(float)


def _yes(col: pd.Series) -> pd.Series:
    return col.astype(str).str.strip().str.lower().isin(["true", "yes", "1", "1.0"])


bm_pairs = fact("bm_pairs", len(_bm), _n(len(_bm)), source="labels_barbara_dev293+labels_matthew_v2")
bm_peer_agreement = fact("bm_peer_agreement", float(((_b >= 1) == (_m >= 1)).mean()),
                         _pct(((_b >= 1) == (_m >= 1)).mean()), source="labels_barbara_dev293+labels_matthew_v2")
bm_kappa_peer = fact("bm_kappa_peer", cohen_kappa(_b >= 1, _m >= 1), _k(cohen_kappa(_b >= 1, _m >= 1)),
                     source="labels_barbara_dev293+labels_matthew_v2")
bm_kappa_grade = fact("bm_kappa_grade", cohen_kappa(_b, _m), _k(cohen_kappa(_b, _m)),
                      source="labels_barbara_dev293+labels_matthew_v2")

# Matthew's answers on his 262 pairs: yes rates, and the "product no, customers yes" pairs behind most of the gap
_mp, _mc = _yes(_matt["same_product_matthew"]), _yes(_matt["same_customers_matthew"])
matthew_yes_product = fact("matthew_yes_product", float(_mp.mean()), _pct(_mp.mean(), 0), source="labels_matthew_v2")
matthew_yes_customers = fact("matthew_yes_customers", float(_mc.mean()), _pct(_mc.mean(), 0), source="labels_matthew_v2")
_pncy = _bm[~_yes(_bm["same_product_matthew"]) & _yes(_bm["same_customers_matthew"])]
matthew_prodno_custyes = fact("matthew_prodno_custyes", len(_pncy), _n(len(_pncy)), source="labels_matthew_v2")
bm_prodno_custyes_barbara1 = fact("bm_prodno_custyes_barbara1", int((_pncy["barbara"] == 1).sum()),
                                  _n((_pncy["barbara"] == 1).sum()), source="labels_barbara_dev293+labels_matthew_v2")
bm_prodno_custyes_barbara0 = fact("bm_prodno_custyes_barbara0", int((_pncy["barbara"] == 0).sum()),
                                  _n((_pncy["barbara"] == 0).sum()), source="labels_barbara_dev293+labels_matthew_v2")


def tbl_bm_crosstab() -> pd.DataFrame:
    """Matthew's answers (rubric v2) against Barbara's 0/1/2 grades: the table in
    v2/05_agent_grading/GRADING_REVIEW.md ("How much the reviewers agree"), rebuilt from the label files."""
    product, customers = _yes(_bm["same_product_matthew"]), _yes(_bm["same_customers_matthew"])
    rows = np.where(product, "same product: yes",
                    np.where(customers, "product no, customers yes", "product no, customers no"))
    t = pd.crosstab(pd.Series(rows, name="Matthew's answers"), _bm["barbara"].astype(int).to_numpy())
    t = t.reindex(["same product: yes", "product no, customers yes", "product no, customers no"])
    t = t.reindex(columns=[0, 1, 2], fill_value=0)
    t.columns = [f"Barbara {c}" for c in t.columns]
    return t.reset_index()


# ---------------------------------------------------------------- agent grade >= 1 as a peer filter vs each reviewer
# As in filter_comparison.py's filters.csv: every pair counts; "insufficient evidence" counts as not kept.
_v = pd.read_csv(pinned("agent_verdicts"), dtype={"target": str, "comp": str})
_v = _v.rename(columns={"target": "target_id", "comp": "comp_id"})[["target_id", "comp_id", "score"]]


def _filter_scores(labels: pd.DataFrame, grade_col: str) -> dict:
    d = labels.merge(_v, on=["target_id", "comp_id"], how="inner")
    d = d[d[grade_col].notna()]
    kept = pd.to_numeric(d["score"], errors="coerce").fillna(-1) >= 1
    truth = d[grade_col].astype(float) >= 1
    tp = int((kept & truth).sum())
    return {"pairs": len(d), "precision": tp / kept.sum(), "recall": tp / truth.sum(), "kappa": cohen_kappa(truth, kept)}


_ab = _filter_scores(_barb, "score_barbara")
_am = _filter_scores(_matt, "score_matthew")
_src_b = "agent_verdicts+labels_barbara_dev293"
_src_m = "agent_verdicts+labels_matthew_v2"
agent_vs_barbara_precision = fact("agent_vs_barbara_precision", _ab["precision"], _pct(_ab["precision"]), source=_src_b)
agent_vs_barbara_recall = fact("agent_vs_barbara_recall", _ab["recall"], _pct(_ab["recall"]), source=_src_b)
agent_vs_barbara_kappa = fact("agent_vs_barbara_kappa", _ab["kappa"], _k(_ab["kappa"]), source=_src_b)
agent_vs_matthew_precision = fact("agent_vs_matthew_precision", _am["precision"], _pct(_am["precision"]), source=_src_m)
agent_vs_matthew_recall = fact("agent_vs_matthew_recall", _am["recall"], _pct(_am["recall"]), source=_src_m)
agent_vs_matthew_kappa = fact("agent_vs_matthew_kappa", _am["kappa"], _k(_am["kappa"]), source=_src_m)


# ---------------------------------------------------------------- rubric v3: Matthew vs Barbara (filled 2026-11-27)
# As in rubric_v3.py agreement() / overall_vs_derived(): anchors left out; peer = derived score >= 1, direct = 2;
# the score row uses linear weights. The tests check every number against agreement.csv and overall_vs_derived.csv.
V3_REVIEWERS = ("matthew", "barbara")
V3_QUESTIONS = ("same_product", "same_customers", "same_revenue_model", "same_chain_step")
V3_ITEMS = {"overall_call": "overall call", "same_product": "same product", "same_customers": "same customers",
            "same_revenue_model": "same revenue model", "same_chain_step": "same chain step",
            "peer": "peer (score ≥ 1)", "direct": "direct (score 2)", "score": "score 0/1/2 (linear weights)"}
_V3 = "rubric_v3_scores"


def weighted_kappa(a, b) -> float:
    """Cohen's kappa with linear weights on ordered numeric labels (sklearn's cohen_kappa_score(weights='linear'))."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    cats = np.union1d(a, b)
    idx = {c: i for i, c in enumerate(cats)}
    obs = np.zeros((len(cats), len(cats)))
    for x, y in zip(a, b):
        obs[idx[x], idx[y]] += 1
    obs /= obs.sum()
    exp = np.outer(obs.sum(axis=1), obs.sum(axis=0))
    w = np.abs(np.subtract.outer(np.arange(len(cats)), np.arange(len(cats)))) / (len(cats) - 1)
    return float(1 - (w * obs).sum() / (w * exp).sum())


_s3 = pd.read_csv(pinned(_V3), dtype={"target_id": str, "comp_id": str}, encoding="utf-8-sig")
_s3 = _s3[~_s3["is_anchor"].astype(str).str.lower().eq("true")].reset_index(drop=True)
_ma, _ba = V3_REVIEWERS


def _v3_item(item: str) -> tuple[pd.Series, pd.Series]:
    if item == "peer":
        return _s3[f"score_{_ma}"] >= 1, _s3[f"score_{_ba}"] >= 1
    if item == "direct":
        return _s3[f"score_{_ma}"] == 2, _s3[f"score_{_ba}"] == 2
    if item == "score":
        return _s3[f"score_{_ma}"], _s3[f"score_{_ba}"]
    return _yes(_s3[f"{item}_{_ma}"]), _yes(_s3[f"{item}_{_ba}"])


def _v3_unsure(item: str) -> int:
    def ticked(r):
        return _s3[f"unsure_{r}"].fillna("").astype(str).str.split(";").map(lambda v: item in v)
    return int((ticked(_ma) | ticked(_ba)).sum())


_v3 = {}
for _item in V3_ITEMS:
    _x, _y = _v3_item(_item)
    _both = _x.notna() & _y.notna()
    _x, _y = _x[_both], _y[_both]
    _v3[_item] = {"pairs": int(_both.sum()),
                  "agreement": float((_x.astype(float).to_numpy() == _y.astype(float).to_numpy()).mean()),
                  "kappa": weighted_kappa(_x, _y) if _item == "score" else cohen_kappa(_x, _y),
                  "yes_a": None if _item == "score" else float(_x.astype(float).mean()),
                  "yes_b": None if _item == "score" else float(_y.astype(float).mean()),
                  "unsure": _v3_unsure(_item) if _item in ("overall_call", *V3_QUESTIONS) else None}

v3_pairs = fact("v3_pairs", _v3["overall_call"]["pairs"], _n(_v3["overall_call"]["pairs"]), source=_V3)


def _v3_kappa(name: str, item: str):
    return fact(name, _v3[item]["kappa"], _k(_v3[item]["kappa"]), source=_V3)


def _v3_agree(name: str, item: str):
    return fact(name, _v3[item]["agreement"], _pct(_v3[item]["agreement"]), source=_V3)


v3_kappa_overall_call = _v3_kappa("v3_kappa_overall_call", "overall_call")
v3_agree_overall_call = _v3_agree("v3_agree_overall_call", "overall_call")
v3_kappa_product = _v3_kappa("v3_kappa_product", "same_product")
v3_agree_product = _v3_agree("v3_agree_product", "same_product")
v3_kappa_customers = _v3_kappa("v3_kappa_customers", "same_customers")
v3_agree_customers = _v3_agree("v3_agree_customers", "same_customers")
v3_kappa_revenue_model = _v3_kappa("v3_kappa_revenue_model", "same_revenue_model")
v3_agree_revenue_model = _v3_agree("v3_agree_revenue_model", "same_revenue_model")
v3_kappa_chain_step = _v3_kappa("v3_kappa_chain_step", "same_chain_step")
v3_agree_chain_step = _v3_agree("v3_agree_chain_step", "same_chain_step")
v3_kappa_peer = _v3_kappa("v3_kappa_peer", "peer")
v3_agree_peer = _v3_agree("v3_agree_peer", "peer")
v3_kappa_direct = _v3_kappa("v3_kappa_direct", "direct")
v3_agree_direct = _v3_agree("v3_agree_direct", "direct")
v3_kappa_score = _v3_kappa("v3_kappa_score", "score")
v3_agree_score = _v3_agree("v3_agree_score", "score")

# Pairs where the two reviewers gave the same answer to all four questions, and the score both derived there
_all4 = np.logical_and.reduce([_yes(_s3[f"{q}_{_ma}"]) == _yes(_s3[f"{q}_{_ba}"]) for q in V3_QUESTIONS])
_all4_score = _s3.loc[_all4, f"score_{_ma}"]
v3_all_four_agreed = fact("v3_all_four_agreed", int(_all4.sum()), _n(_all4.sum()), source=_V3)
v3_all_four_direct = fact("v3_all_four_direct", int((_all4_score == 2).sum()), _n((_all4_score == 2).sum()), source=_V3)
v3_all_four_adjacent = fact("v3_all_four_adjacent", int((_all4_score == 1).sum()), _n((_all4_score == 1).sum()),
                            source=_V3)
v3_all_four_not = fact("v3_all_four_not", int((_all4_score == 0).sum()), _n((_all4_score == 0).sum()), source=_V3)
_same_score = int((_s3[f"score_{_ma}"] == _s3[f"score_{_ba}"]).sum())
v3_same_score = fact("v3_same_score", _same_score, _n(_same_score), source=_V3)


# Each reviewer's overall call against the score derived from their own four answers
def _v3_call(r: str) -> dict:
    call, score = _yes(_s3[f"overall_call_{r}"]), _s3[f"score_{r}"]
    return {"direct": cohen_kappa(call, score == 2), "peer": cohen_kappa(call, score >= 1),
            "score2": int((score == 2).sum()), "score2_call_yes": int((call & (score == 2)).sum())}


_cm, _cb = _v3_call(_ma), _v3_call(_ba)
v3_call_vs_direct_kappa_matthew = fact("v3_call_vs_direct_kappa_matthew", _cm["direct"], _k(_cm["direct"]), source=_V3)
v3_call_vs_peer_kappa_matthew = fact("v3_call_vs_peer_kappa_matthew", _cm["peer"], _k(_cm["peer"]), source=_V3)
v3_score2_matthew = fact("v3_score2_matthew", _cm["score2"], _n(_cm["score2"]), source=_V3)
v3_score2_call_yes_matthew = fact("v3_score2_call_yes_matthew", _cm["score2_call_yes"], _n(_cm["score2_call_yes"]),
                                  source=_V3)
v3_call_vs_direct_kappa_barbara = fact("v3_call_vs_direct_kappa_barbara", _cb["direct"], _k(_cb["direct"]), source=_V3)
v3_call_vs_peer_kappa_barbara = fact("v3_call_vs_peer_kappa_barbara", _cb["peer"], _k(_cb["peer"]), source=_V3)
v3_score2_barbara = fact("v3_score2_barbara", _cb["score2"], _n(_cb["score2"]), source=_V3)
v3_score2_call_yes_barbara = fact("v3_score2_call_yes_barbara", _cb["score2_call_yes"], _n(_cb["score2_call_yes"]),
                                  source=_V3)


def tbl_v3_agreement() -> pd.DataFrame:
    """Matthew vs Barbara on rubric v3, per item: the rows of rubric_v3.py's agreement.csv, rebuilt from scores.csv."""
    rows = []
    for item, label in V3_ITEMS.items():
        d = _v3[item]
        rows.append({"item": label, "pairs": d["pairs"], "agreement": _pct(d["agreement"]), "kappa": _k(d["kappa"]),
                     "Matthew yes": "" if d["yes_a"] is None else _pct(d["yes_a"], 0),
                     "Barbara yes": "" if d["yes_b"] is None else _pct(d["yes_b"], 0),
                     "unsure": "" if d["unsure"] is None else _n(d["unsure"])})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- round 4: the latest sheet wording, and its fills
# round4_sheet.csv is the blank sheet as the reviewers got it, key rows above the header row (round4_sheet.py, the
# 11-27 rulings); round4_key.csv says which part each pair came from; round4_filled.csv holds Kethan's and Riya's
# answers (round4_labels.py import). Matthew and Barbara answered the earlier wording on rubric_v3_sheet.csv.
SHEET_ANSWERS = ("overall_call", "same_product", "same_customers", "same_revenue_model", "same_chain_step")
SHEET_PREVIEW_ROWS = 10      # the caption says "first ten rows"
SHEET_PREVIEW_REVIEWER = "kethan"

with open(pinned("round4_sheet"), encoding="utf-8-sig", newline="") as _fh:
    _r4_rows = [[c.strip() for c in r] for r in csv.reader(_fh)]
_r4_head = next(i for i, r in enumerate(_r4_rows) if r and r[0] == "pair")
_r4_top = _r4_rows[:_r4_head]


def sheet_lines() -> list[str]:
    """The lines around the key on every reviewer's tab, word for word: the two instructions above it and the score
    line below it."""
    return [r[0] for r in _r4_top if r and r[0]]


def sheet_lines_md() -> str:
    return "\n>\n".join(f"> {line}" for line in sheet_lines())


def tbl_sheet_key() -> pd.DataFrame:
    """The key at the top of every reviewer's tab: one row per column the reviewer fills (`<you>` is the reviewer's
    name), the cell's "question | yes means | no means / notes" split into columns."""
    out = []
    for r in _r4_top:
        if len(r) > 2 and r[1].endswith("_<you>"):
            parts = [p.strip() for p in r[2].split("|")]
            out.append({"your column": f"`{r[1]}`", "question": parts[0],
                        "yes means": parts[1].removeprefix("YES:").strip() if len(parts) > 1 else "",
                        "no means / notes": parts[2].removeprefix("NO:").strip() if len(parts) > 2 else ""})
    return pd.DataFrame(out)


_r4 = pd.read_csv(pinned("round4_filled"), encoding="utf-8-sig", dtype=str).fillna("")


def _derived_score(d: pd.DataFrame, reviewer: str) -> np.ndarray:
    """The rubric v3 score from the four answers: 2 = yes to all four; 1 = yes to product or customers, not all
    four; 0 = no to both product and customers."""
    p, c, r, s = (_yes(d[f"{q}_{reviewer}"]) for q in SHEET_ANSWERS[1:])
    return np.where(p & c & r & s, 2, np.where(p | c, 1, 0))


def tbl_sheet_preview() -> pd.DataFrame:
    """The first rows of one reviewer's filled round 4 tab as they filled it (columns left empty in these rows are
    dropped), with the score the notebook computes from the four answers (not on the sheet)."""
    rv = SHEET_PREVIEW_REVIEWER
    cols = ["pair", "target_company", "comp_company"] + [f"{q}_{rv}" for q in
                                                         (*SHEET_ANSWERS, "unsure", "business_graded", "notes")]
    t = _r4[cols].head(SHEET_PREVIEW_ROWS).copy()
    t = t[[c for c in t.columns if t[c].str.strip().ne("").any()]]
    t["score (computed)"] = _derived_score(_r4.head(SHEET_PREVIEW_ROWS), rv)
    return t


r4_pairs = fact("r4_pairs", len(_r4), _n(len(_r4)), source="round4_filled")
_r4_part = pd.read_csv(pinned("round4_key"), encoding="utf-8-sig", dtype=str)["part"]
assert len(_r4_part) == len(_r4), "round4_key.csv and round4_filled.csv hold the same pairs"
r4_new = fact("r4_new", int(_r4_part.str.startswith("a_").sum()), _n(_r4_part.str.startswith("a_").sum()),
              source="round4_key")
r4_recheck = fact("r4_recheck", int(_r4_part.eq("c_tiebreak_check").sum()), _n(_r4_part.eq("c_tiebreak_check").sum()),
                  source="round4_key")
# Riya's business_graded column holds 0/1/2 numbers instead of the business judged; the score comes from her answers.
_rb = _r4["business_graded_riya"].str.strip()
r4_riya_business_numbers = fact("r4_riya_business_numbers", int(_rb.isin(["0", "1", "2"]).sum()),
                                _n(_rb.isin(["0", "1", "2"]).sum()), source="round4_filled")
_rb_match = int((_rb == pd.Series(_derived_score(_r4, "riya")).astype(str)).sum())
r4_riya_business_matches = fact("r4_riya_business_matches", _rb_match, _n(_rb_match), source="round4_filled")

# The scale of the human review: every scored pair on the v3 sheet had two reviewers (Matthew, Barbara), and every
# round 4 pair two more (Kethan, Riya); each review is the overall call plus the four questions. The LLM judge
# answered every pair on the v3 sheet (anchors included) and round 4's new pairs.
_reviews = 2 * rubric_scored_pairs.value + 2 * r4_pairs.value
human_pair_reviews = fact("human_pair_reviews", _reviews, _n(_reviews), source="rubric_v3_sheet+round4_filled")
human_answers = fact("human_answers", _reviews * len(SHEET_ANSWERS), _n(_reviews * len(SHEET_ANSWERS)),
                     source="rubric_v3_sheet+round4_filled")
judge_pairs = fact("judge_pairs", rubric_pairs.value + r4_new.value, _n(rubric_pairs.value + r4_new.value),
                   source="rubric_v3_sheet+round4_key")
