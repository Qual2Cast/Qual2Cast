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


def test_table_draws():
    t = f6.tbl_coverage_split()
    assert len(t) == len(f6.COV_HALVES) * len(f6.COV_SETUPS)
    assert t["no-direct targets with a keep"].str.contains(" of ").all()
