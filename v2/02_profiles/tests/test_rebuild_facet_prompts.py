"""The rebuilt facet prompts (rebuild_facet_prompts.py) match the hashes the Sonnet fill saved, no model call."""

import json

import rebuild_facet_prompts as rb


def profile(iq_id):
    return json.loads((rb.PROFILES / f"{iq_id}.json").read_text(encoding="utf-8"))


def test_first_pass_prompt_matches_saved_hash():
    (row,) = rb.rebuild(profile("IQ100918"))   # Avista: name and website only
    assert row["pass"] == "pass1" and row["match"]
    assert row["user"] == "Company: Avista Corporation\nWebsite: avistacorp.com"


def test_gap_fill_prompt_with_pages_matches_saved_hash():
    rows = rb.rebuild(profile("IQ1819655244"))  # TIC Solutions: second pass with its saved page text
    assert [r["pass"] for r in rows] == ["pass1", "pass2_gap_fill"]
    assert all(r["match"] for r in rows)
    assert "<page id=" in rows[1]["user"]


def test_system_and_user_make_the_whole_prompt():
    for row in rb.rebuild(profile("IQ1819655244")):
        assert rb.sha256(row["system"] + "\n\n" + row["user"]) == row["saved_sha256"]
