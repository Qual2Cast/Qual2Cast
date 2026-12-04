"""Facts for Judging comps (the reviewers' sheet, the labels and the tie-break): they match the pinned files and hang
together.

    uv run pytest site/tests/test_facts_ch5_labels.py -q
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from facts import ch5_judging as f5  # noqa: E402
from facts import ch6_results as f6  # noqa: E402
from facts.common import md  # noqa: E402


def test_sheet_key_and_preview():
    key = f5.tbl_sheet_key()
    assert list(key["your column"].str.strip("`").str.removesuffix("_<you>"))[:5] == list(f5.SHEET_ANSWERS)
    assert f5.sheet_lines()[0].startswith("RUBRIC V3 KEY") and f5.sheet_lines()[-1].startswith("Score")
    prev = f5.tbl_sheet_preview()
    assert len(prev) == f5.SHEET_PREVIEW_ROWS and set(prev["score (computed)"]) <= {0, 1, 2}
    for t in (key, prev):
        assert md(t).data.startswith("|")


def test_round4_counts():
    assert f5.r4_new.value + f5.r4_recheck.value == f5.r4_pairs.value
    assert f5.r4_riya_business_matches.value <= f5.r4_riya_business_numbers.value <= f5.r4_pairs.value
    assert f5.human_pair_reviews.value == 2 * (f5.rubric_scored_pairs.value + f5.r4_pairs.value)
    # every scored v3 pair and every new round 4 pair is a label
    assert f5.rubric_scored_pairs.value + f5.r4_new.value == f6.labels_pairs.value


def test_label_sources_add_up():
    by_round = f6.tbl_labels_by_round().set_index("labels")
    assert by_round.loc["round 4 re-checks", "pairs"] == f5.r4_recheck.value
    assert by_round.loc["round 4 new pairs", "pairs"] == f5.r4_new.value
    assert f6.recheck_same.value + f6.recheck_changed.value == f5.r4_recheck.value
    assert f6.r4_on_list.value + f6.r4_off_list.value == f5.r4_new.value
    assert f6.judge_agreed_pairs_direct.value + f6.labels_tiebreak_direct.value + f6.labels_majority_direct.value \
        == f6.labels_pairs.value
