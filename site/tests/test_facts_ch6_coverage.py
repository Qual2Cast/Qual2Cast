"""Facts for Results, section 4 (coverage and precision on targets with no direct peer): they match the pinned
coverage_split.csv and hang together.

    uv run pytest site/tests/test_facts_ch6_coverage.py -q
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from facts import ch6_results as f6  # noqa: E402
from facts.common import pinned  # noqa: E402


def test_halves_add_up():
    for h in f6.COV_HALVES:
        targets, with_direct, no_direct = (getattr(f6, f"cov_{h}_{k}").value for k in ("targets", "with_direct", "no_direct"))
        assert with_direct + no_direct == targets


@pytest.mark.parametrize("h", list(f6.COV_HALVES))
@pytest.mark.parametrize("s", list(f6.COV_SETUPS))
def test_setup_facts_hang_together(h, s):
    get = lambda k: getattr(f6, f"cov_{h}_{s}_{k}").value  # noqa: E731
    for k in ("precision", "precision_with_direct", "recall", "coverage"):
        assert 0 <= get(k) <= 1, k
    # covered targets = targets with a direct peer - those left empty + no-direct targets with a keep (run means)
    with_direct, targets = getattr(f6, f"cov_{h}_with_direct").value, getattr(f6, f"cov_{h}_targets").value
    assert get("coverage") == pytest.approx((with_direct - get("missed") + get("no_direct_kept")) / targets)
    assert 0 <= get("no_direct_kept") <= getattr(f6, f"cov_{h}_no_direct").value


def test_matches_pinned_csv():
    cs = pd.read_csv(pinned("coverage_split"), encoding="utf-8-sig").set_index(["half", "setup"])
    assert f6.cov_chk_agent_precision.value == cs.loc[("checking", "Fiona's agent"), "direct_precision"]
    assert f6.cov_chk_sel04a_runs.value == 5 and f6.cov_chk_sel02c_runs.value == 3 and f6.cov_chk_agent_runs.value == 1


def test_selector_overlap_tables_draw():
    # every table the Results and Finding comps chapters show from selector_overlap.ipynb builds and prints
    from facts import ch4_finding as f4
    from facts.common import md
    for fn in [f6.tbl_glance, f6.tbl_labels_by_round, f6.tbl_labels_sources, f6.tbl_labels_on_list,
               f6.tbl_labels_agreement, f6.tbl_judge_vs_agreed, f6.tbl_labels_recheck, f6.tbl_agent_combined,
               f6.tbl_checking_records, f6.tbl_both_halves, f6.tbl_both_halves_means, f6.tbl_coverage_summary,
               f6.tbl_coverage_split, f6.tbl_holdout_coverage, f6.tbl_holdout_valuation, f6.tbl_holdout_gain,
               f4.tbl_noise_band, f4.tbl_rules, f4.tbl_votes]:
        t = fn()
        assert len(t), fn.__name__
        assert md(t).data.startswith("|"), fn.__name__


def test_selector_overlap_tables_match_the_notebook():
    g = f6.tbl_glance().set_index("setup")
    assert g.loc[f6.BASELINE, "checking runs"] == 5
    assert g.loc[f6.BASELINE, "checking F1 (mean)"] == pytest.approx(0.776, abs=5e-4)
    assert g.loc[f6.PINNED, "checking F1 (mean)"] == pytest.approx(0.885, abs=5e-4)
    assert g.loc["selector 02c", "tuning F1 (mean)"] == pytest.approx(0.905, abs=5e-4)
    # the pinned setup and the baseline carry the same name in every table that shows them
    for fn in (f6.tbl_agent_combined, f6.tbl_checking_records, f6.tbl_coverage_summary, f6.tbl_coverage_split):
        names = set(fn()["setup"])
        assert {f6.PINNED, f6.BASELINE} <= names, fn.__name__
    assert set(f6.tbl_both_halves()["setup"]) >= {f6.PINNED, f6.BASELINE}
    means = f6.tbl_both_halves_means().set_index("setup")
    assert means.loc[f6.PINNED, "direct_f1"] == pytest.approx(0.895, abs=5e-4)
    rules = " ".join(f6.tbl_holdout_gain()["comp rule"])
    assert f6.PINNED in rules and f6.BASELINE in rules and "gain on no matching" in f6.tbl_holdout_gain().columns
    assert "entry_utc" not in f6.tbl_checking_records().columns
    labels = f6.tbl_labels_by_round().set_index("labels")
    assert labels.loc["total", "pairs"] == 399 and labels.loc["total", "direct"] == 148
    assert not f6.tbl_holdout_gain()["comp rule"].str.contains("turn-cap").any()
