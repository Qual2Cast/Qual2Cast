"""Offline tests for agent_loop.py --rubric v3 and agent_v3_eval.py: no model, no network."""

import json

import pandas as pd
import pytest

import agent_loop as al
import agent_v3_eval as ev


def company(side, iq, name, website, lines):
    return al.Company(iq, name, website, side, "- offering_description: test",
                      {f"P1.{i}": {"text": t, "url": f"https://{website}/"} for i, t in enumerate(lines, 1)})


@pytest.fixture
def state():
    t = company("target", "T1", "Acme Payroll Inc.", "acmepayroll.com",
                ["Payroll software for mid-sized employers.", "Sold as a monthly subscription."])
    c = company("comp", "C1", "Paystar Corp", "paystar.com",
                ["Cloud payroll and HR for businesses.", "Subscription plans per employee."])
    return al.PairState(t, c, rubric="v3")


def answers(*items):
    seen = []

    def model(prompt, run_dir, schema):
        seen.append((prompt, schema))
        return {"llm_status": "ok", "text": json.dumps(items[len(seen) - 1])}
    model.seen = seen
    return model


def q(answer, t=("T:P1.1",), c=("C:P1.1",)):
    return {"answer": answer, "target_citations": list(t), "comp_citations": list(c), "reason": "because"}


def final_v3(product="yes", customers="yes", revenue="yes", chain="yes", **kw):
    base = {"action": "final", "side": None, "query": None, "why": "", "overall_call": "yes",
            "same_product": q(product), "same_customers": q(customers), "same_revenue_model": q(revenue),
            "same_chain_step": q(chain), "business_graded": "whole company", "unsure": [],
            "insufficient_evidence": False, "missing_evidence": "", "reason": "payroll vs payroll"}
    return {**base, **kw}


@pytest.mark.parametrize("answers4, score", [
    (("yes", "yes", "yes", "yes"), 2),
    (("yes", "yes", "no", "yes"), 1),     # revenue model only demotes
    (("no", "yes", "yes", "yes"), 1),     # customers alone: adjacent
    (("no", "no", "yes", "yes"), 0),      # product and customers are the must-pass
])
def test_score_is_derived_from_the_four_answers(state, answers4, score, tmp_path):
    model = answers(final_v3(*answers4))
    res = al.run_pair(state, tmp_path, model, None)
    assert res["status"] == "ok"
    assert res["answer"]["score"] == score
    assert res["answer"]["verdict"] == al.VERDICTS[score]


def test_v3_prompt_and_schema(state, tmp_path):
    model = answers(final_v3())
    al.run_pair(state, tmp_path, model, None)
    prompt, schema = model.seen[0]
    assert prompt.startswith(al.INSTRUCTIONS_V3)
    assert al.PROMPT_VERSION_V3 in prompt
    assert "Boston Omaha" in prompt and "main business" in prompt      # the guide's rulings and anchors
    assert "do not use remembered facts" in prompt
    assert "score" not in schema["properties"]                        # the model never gives a score
    assert set(al.V3_QUESTIONS) <= set(schema["required"])


def test_answer_without_both_citations_is_sent_back_once(state, tmp_path):
    bad = final_v3()
    bad["same_customers"] = q("yes", c=())
    model = answers(bad, final_v3())
    res = al.run_pair(state, tmp_path, model, None)
    assert res["status"] == "ok" and len(model.seen) == 2
    assert "same_customers" in model.seen[1][0] and "EACH company" in model.seen[1][0]


def test_unshown_label_is_rejected(state, tmp_path):
    bad = final_v3()
    bad["same_product"] = q("yes", t=("T:P9.9",))
    res = al.run_pair(state, tmp_path, answers(bad, bad), None)
    assert res["status"] == "invalid"


def test_insufficient_evidence_keeps_answers_but_no_score(state, tmp_path):
    ans = final_v3(insufficient_evidence=True, missing_evidence="who buys from the comp")
    res = al.run_pair(state, tmp_path, answers(ans), None)
    assert res["status"] == "ok" and res["answer"]["score"] is None
    row = al.v3_columns(res["answer"], state)
    assert row["same_product"] == "yes" and row["insufficient_evidence"] is True


def test_v2_default_is_unchanged(tmp_path):
    t = company("target", "T1", "Acme", "acme.com", ["Payroll software."])
    c = company("comp", "C1", "Pay", "pay.com", ["Payroll software."])
    s = al.PairState(t, c)
    s.start()
    p = al.prompt(s, 1, 4)
    assert p.startswith(al.INSTRUCTIONS) and al.PROMPT_VERSION in p and al.PROMPT_VERSION_V3 not in p
    assert al.v3_columns({"score": 2}, s) == {}


def test_eval_keeps_and_agreement():
    v = pd.DataFrame({"target_id": ["T", "T", "T"], "comp_id": ["A", "B", "C"], "status": ["ok", "ok", "invalid"],
                      "score": [2, 1, None], "overall_call": ["yes", "no", None],
                      "same_product": ["yes", "no", None], "same_customers": ["yes", "yes", None],
                      "same_revenue_model": ["yes", "yes", None], "same_chain_step": ["yes", "no", None]})
    k = ev.keeps(v)
    assert k["agent_2"]["keep"].tolist() == [1, 0, 0]
    assert k["agent_ge1"]["keep"].tolist() == [1, 1, 0]
    assert k["agent_overall"]["keep"].tolist() == [1, 0, 0]
    ref = v[ev.KEY].copy()
    for qn in ev.QUESTIONS:
        for who in ["matthew", "barbara", "terra", "agreed"]:
            ref[f"{qn}_{who}"] = [1.0, 0.0, 1.0]
    agr = ev.agreement(v, ref)
    row = agr[(agr.question == "same_product") & (agr.vs == "matthew")].iloc[0]
    assert row.n == 2 and row.raw_agreement == 1.0 and row.kappa == 1.0
