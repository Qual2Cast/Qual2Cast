"""common/cli_models.py: which CLI errors stop a run, and the first answer kept at the turn cap."""

import json
import subprocess

import cli_models as cm


def test_subscription_limit_stops_the_run():
    assert cm.is_fatal("HTTP 429: You've hit your limit · resets 8pm (America/New_York)")
    assert cm.is_fatal("Not logged in · Please run /login")


def test_a_bad_answer_does_not_stop_the_run():
    assert not cm.is_fatal("Expecting value: line 1 column 1 (char 0)")


def _call(i, answer):
    return {"type": "assistant", "message": {"content": [
        {"type": "thinking", "thinking": "..."},
        {"type": "tool_use", "id": f"t{i}", "name": "StructuredOutput", "input": answer}]}}


def _result(i, error=False):
    c = {"type": "tool_result", "tool_use_id": f"t{i}", "content": "Structured output provided successfully"}
    if error:
        c |= {"is_error": True, "content": "schema mismatch"}
    return {"type": "user", "message": {"content": [c]}}


CAP = {"type": "result", "subtype": "error_max_turns", "is_error": True, "num_turns": 4,
       "errors": ["Reached maximum number of turns (3)"], "usage": {"output_tokens": 9}}


def test_first_structured_answer_skips_rejected_calls():
    events = [{"type": "system", "subtype": "init"}, _call(1, {"action": "bad"}), _result(1, error=True),
              _call(2, {"action": "search_site"}), _result(2), _call(3, {"action": "web_search"}), _result(3), CAP]
    assert cm.first_structured_answer(events) == ({"action": "search_site"}, 3)
    assert cm.first_structured_answer([CAP]) == (None, 0)


def _fake_run(stdout):
    def run(command, **kwargs):
        return subprocess.CompletedProcess(command, 0, stdout=stdout, stderr="")
    return run


def test_turn_cap_keeps_the_first_answer_only_when_asked(tmp_path, monkeypatch):
    monkeypatch.setattr(cm, "executable", lambda backend: "claude")
    events = [_call(1, {"action": "search_site", "side": "comp"}), _result(1),
              _call(2, {"action": "web_search", "side": "comp"}), _result(2), CAP]
    monkeypatch.setattr(cm.subprocess, "run", _fake_run("\n".join(json.dumps(e) for e in events)))
    r = cm.call_cli("p", tmp_path / "a", {}, "claude-cli", first_answer_at_turn_cap=True)
    assert r["llm_status"] == "ok" and json.loads(r["text"]) == {"action": "search_site", "side": "comp"}
    assert "stream-json" in r["command"] and "--verbose" in r["command"]
    assert json.loads((tmp_path / "a" / "recovered.json").read_text(encoding="utf-8"))["structured_output_calls"] == 2
    # off (the default): the same cap is an error, as before, from the plain json envelope
    monkeypatch.setattr(cm.subprocess, "run", _fake_run(json.dumps(CAP)))
    r = cm.call_cli("p", tmp_path / "b", {}, "claude-cli")
    assert r["llm_status"] == "cli_error" and "maximum number of turns" in r["error"]
    assert "stream-json" not in r["command"] and not (tmp_path / "b" / "recovered.json").exists()
    # on, but no accepted answer to keep: still an error
    monkeypatch.setattr(cm.subprocess, "run", _fake_run(json.dumps(CAP)))
    assert cm.call_cli("p", tmp_path / "c", {}, "claude-cli", first_answer_at_turn_cap=True)["llm_status"] == "cli_error"


def test_success_is_unchanged_with_the_option(tmp_path, monkeypatch):
    monkeypatch.setattr(cm, "executable", lambda backend: "claude")
    ok = {"type": "result", "subtype": "success", "is_error": False, "structured_output": {"action": "final"},
          "usage": {}}
    events = [_call(1, {"action": "final"}), _result(1), ok]
    monkeypatch.setattr(cm.subprocess, "run", _fake_run("\n".join(json.dumps(e) for e in events)))
    r = cm.call_cli("p", tmp_path / "a", {}, "claude-cli", first_answer_at_turn_cap=True)
    assert r["llm_status"] == "ok" and json.loads(r["text"]) == {"action": "final"}
    assert not (tmp_path / "a" / "recovered.json").exists()
