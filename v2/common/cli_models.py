"""One structured inference call through Codex CLI or Claude Code CLI.

Uses the CLI's normal login. No HTTP proxy, API key handling, or retry loop.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time


# Removed from the claude-cli environment so calls use the subscription login, never an API key (v1a, 2026-11-18).
SUBSCRIPTION_ONLY_DROP = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
                          "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX")


# Errors after which every next call would fail the same way: the run stops (finished calls are kept; rerun later).
# The Claude subscription limit reads "You've hit your limit · resets 8pm (...)" with HTTP 429.
FATAL_ERRORS = ("usage limit", "rate limit", "hit your limit", "http 429", "not logged in", "/login",
                "credit balance", "quota", "cli not found")


def is_fatal(error: str) -> bool:
    return any(s in error.lower() for s in FATAL_ERRORS)


def executable(backend: str) -> str:
    """Find the CLI even when a notebook kernel has a different PATH."""
    if backend not in ("codex", "claude-cli"):
        raise ValueError(f"Unknown CLI backend: {backend}")
    name = "claude" if backend == "claude-cli" else "codex"
    override = os.environ.get(f"{name.upper()}_BIN")
    if override:
        path = shutil.which(str(Path(override).expanduser()))
        if not path:
            raise RuntimeError(f"{name.upper()}_BIN is not an executable: {override}")
        return path
    path = shutil.which(name)
    if path:
        return path
    if backend == "codex":
        # The macOS desktop app can include Codex without adding it to PATH.
        for applications in (Path("/Applications"), Path.home() / "Applications"):
            bundled = applications / "ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"
            if bundled.is_file() and os.access(bundled, os.X_OK):
                return str(bundled)
    raise RuntimeError(f"{name} CLI not found. Install it and sign in, or set "
                       f"{name.upper()}_BIN in the notebook setup cell to its executable path.")


def usage_from_events(stdout: str) -> dict:
    usage = {}
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and isinstance(event.get("usage"), dict):
            usage = event["usage"]
    return usage


def first_structured_answer(events: list[dict]) -> tuple[dict | None, int]:
    """From a `claude -p --output-format stream-json` log: the input of the first StructuredOutput call the CLI
    accepted (its tool result is not an error, so it passed the schema), and how many such calls the model made."""
    calls, order, accepted = {}, [], set()
    for event in events:
        message = event.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, list):
            continue
        for c in content:
            if not isinstance(c, dict):
                continue
            if event.get("type") == "assistant" and c.get("type") == "tool_use" and c.get("name") == "StructuredOutput":
                calls[c.get("id")] = c.get("input")
                order.append(c.get("id"))
            elif event.get("type") == "user" and c.get("type") == "tool_result" and not c.get("is_error"):
                accepted.add(c.get("tool_use_id"))
    for call_id in order:
        if call_id in accepted and isinstance(calls[call_id], dict):
            return calls[call_id], len(order)
    return None, len(order)


def call_cli(prompt: str, run_dir: Path, schema: dict, backend: str,
             model: str | None = None, effort: str | None = None, timeout: int = 600,
             instructions_len: int = 0, first_answer_at_turn_cap: bool = False) -> dict:
    """Save prompt/schema/raw logs and return the same result shape as the API backend.

    claude-cli runs `claude -p` under the student's own Claude subscription, with no
    MCP servers, no settings files and no CLAUDE.md, so each call carries only the
    prompt (about 1k tokens of overhead instead of 300k). With instructions_len, the
    prompt's first instructions_len characters (the same for every company) go in the
    system prompt, so the CLI's prompt cache covers them across calls, as the API
    backend does.

    first_answer_at_turn_cap (claude-cli only; off by default, 2026-12-02): the model sometimes takes the CLI's
    "Structured output provided successfully" for the result of the action it asked for (a search) and calls
    StructuredOutput again, until the CLI stops at --max-turns and returns no answer. With this on, the call logs
    the CLI's stream (stream-json) and, at the turn cap only, returns the first answer the CLI accepted
    (`recovered.json` in the call folder says so). Every other outcome is unchanged."""
    if backend not in ("codex", "claude-cli"):
        raise ValueError(f"Unknown CLI backend: {backend}")
    run_dir = Path(run_dir).resolve()
    run_dir.mkdir(parents=True, exist_ok=True)
    system_file = None
    if backend == "claude-cli" and instructions_len:
        # The instructions (system prompt) are the same for every call of a run, so they are kept once, beside
        # the per-call folders (<out>/runs/system_<hash>.txt); each call keeps only its own part (prompt_user.txt).
        # direct_llm's system prompt is the whole pool (about 400 KB), so this matters there.
        system = prompt[:instructions_len]
        digest = hashlib.sha256(system.encode("utf-8")).hexdigest()[:8]   # a run can use several (fill_facets: with/without pages)
        system_file = run_dir.parent.parent / f"system_{digest}.txt"
        if not system_file.exists():
            tmp = system_file.with_name(f".system.{os.getpid()}.{run_dir.name}.tmp")
            tmp.write_text(system, encoding="utf-8")
            os.replace(tmp, system_file)
        (run_dir / "prompt_user.txt").write_text(prompt[instructions_len:].lstrip(), encoding="utf-8")
    else:
        (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
    schema_path, response_path = run_dir / "schema.json", run_dir / "response.json"
    schema_path.write_text(json.dumps(schema), encoding="utf-8")
    started = time.monotonic()
    # ignore_cleanup_errors: on Windows a CLI child process can still hold the folder for a moment (v1a 2026-11-18:
    # it crashed the selector run); a leftover empty temp folder is harmless.
    with tempfile.TemporaryDirectory(prefix="qual2cast_inference_", ignore_cleanup_errors=True) as workdir:
        if backend == "codex":
            command = [executable(backend), "exec", "--skip-git-repo-check", "--ephemeral",
                       "--sandbox", "read-only", "--cd", workdir, "-c", 'web_search="disabled"',
                       "--output-schema", str(schema_path), "--output-last-message", str(response_path), "--json"]
            if model:
                command += ["--model", model]
            if effort:
                command += ["-c", f'model_reasoning_effort="{effort}"']
            command.append("-")
        else:
            stream = ["stream-json", "--verbose"] if first_answer_at_turn_cap else ["json"]
            command = [executable(backend), "-p", "--output-format", *stream,
                       "--json-schema", json.dumps(schema), "--tools", "", "--no-session-persistence",
                       "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
                       "--setting-sources", "", "--max-turns", "3"]
            if system_file:
                command += ["--system-prompt-file", str(system_file)]
            if model:
                command += ["--model", model]
            if effort:
                command += ["--effort", effort]
        stdin = prompt[instructions_len:].lstrip() if (backend == "claude-cli" and instructions_len) else prompt
        # a `claude -p` started from inside a Claude Code session must not look nested
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")}
        if backend == "claude-cli":
            # v1a: always the CLI's own sign-in (the Claude subscription). An API key or another provider in the
            # environment would make Claude Code bill the API instead, so it never reaches the CLI.
            for key in SUBSCRIPTION_ONLY_DROP:
                env.pop(key, None)
        try:
            proc = subprocess.run(command, input=stdin, capture_output=True, text=True,
                                  encoding="utf-8", cwd=workdir, timeout=timeout, env=env)
        except subprocess.TimeoutExpired as exc:
            # TimeoutExpired may contain bytes even with text=True.
            for name, value in (("stdout.txt", exc.stdout), ("stderr.txt", exc.stderr)):
                (run_dir / name).write_text(value.decode("utf-8", errors="replace")
                                            if isinstance(value, bytes) else value or "", encoding="utf-8")
            return {"llm_status": "timeout", "stop_run": False, "command": command,
                    "seconds": round(time.monotonic() - started, 2)}
    (run_dir / "stdout.txt").write_text(proc.stdout or "", encoding="utf-8")
    (run_dir / "stderr.txt").write_text(proc.stderr or "", encoding="utf-8")
    if backend == "codex":
        (run_dir / "events.jsonl").write_text(proc.stdout or "", encoding="utf-8")
    meta = {"backend": backend, "command": command, "returncode": proc.returncode,
            "seconds": round(time.monotonic() - started, 2), "usage": {}}
    try:
        recovered = None
        if backend == "claude-cli":
            if first_answer_at_turn_cap:
                events = []
                for line in (proc.stdout or "").splitlines():
                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if isinstance(event, dict):
                        events.append(event)
                envelope = next((e for e in reversed(events) if e.get("type") == "result"), None)
            else:
                try:
                    envelope = json.loads(proc.stdout)
                except json.JSONDecodeError:
                    envelope = None
            if not isinstance(envelope, dict):
                raise ValueError((proc.stderr or proc.stdout or f"Exit code {proc.returncode}")[-2000:])
            if first_answer_at_turn_cap and envelope.get("subtype") == "error_max_turns":
                recovered, n_calls = first_structured_answer(events)
                if recovered is not None:
                    (run_dir / "recovered.json").write_text(json.dumps(
                        {"why": "the CLI stopped at --max-turns; the first accepted StructuredOutput call is used",
                         "structured_output_calls": n_calls, "errors": envelope.get("errors")}, indent=1),
                        encoding="utf-8")
            if recovered is None and (envelope.get("is_error") or envelope.get("subtype", "success") != "success"):
                status = envelope.get("api_error_status")
                raise ValueError((f"HTTP {status}: " if status else "")
                                 + str(envelope.get("errors") or envelope.get("result") or envelope.get("subtype")))
        elif proc.returncode:
            raise ValueError((proc.stderr or proc.stdout or f"Exit code {proc.returncode}")[-2000:])
        if backend == "claude-cli":
            answer = recovered if recovered is not None else envelope.get("structured_output")
            if answer is None:
                answer = json.loads(envelope.get("result", ""))
            text = json.dumps(answer, ensure_ascii=False)
            meta["usage"] = envelope.get("usage", {})
        else:
            meta["usage"] = usage_from_events(proc.stdout)
            text = response_path.read_text(encoding="utf-8")
            json.loads(text)
        response_path.write_text(text, encoding="utf-8")
    except (ValueError, OSError) as exc:
        error = str(exc)
        # stop the whole run only when the next call would fail the same way
        return {"llm_status": "cli_error", "error": error, "stop_run": is_fatal(error), **meta}
    return {"llm_status": "ok", "text": text, **meta}
