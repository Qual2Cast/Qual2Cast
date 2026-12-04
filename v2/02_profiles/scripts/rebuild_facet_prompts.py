"""
Rebuild the prompts of the general facet fill (Sonnet 5.5, prompt 2026-10-25k), with no model call.

The fill (fill_facets.py, 2026-11-04/05, outputs-local/v1/facets_sonnet/) saved each company's answer in its
profile, but its per-call folders (codex_runs/, where each prompt was written) were local-only under the v1 git
rule and are gone. Each profile does keep the sha256 of the whole prompt it was made from (input_sha256; for the
second pass, gap_fill.input_sha256). This script rebuilds every prompt with facets.build_prompt from the
company's name, website and saved page text, checks it against that hash, and writes it out in the layout the
Claude Code CLI received it (cli_models.call_cli with instructions_len): the instructions once as a system
prompt file, and per call the user message. The whole prompt is system + "\\n\\n" + user.

Passes (fill_facets.py): pass 1, every company from its name and website only; pass 2, only companies left with
an unknown facet, the same instructions plus their saved page text (profile["gap_fill"]). No profile of this run
had the third pass (split check). A prompt whose hash does not match is still written and marked match=False.

  uv run python v2/02_profiles/scripts/rebuild_facet_prompts.py

Output: outputs-local/v2/02_profiles/facets_sonnet_prompts/ (system_<hash>.txt, runs/<IQ_ID>/<pass>/
prompt_user.txt, manifest.csv, run.json). An existing output folder moves to history/ first.
"""

from __future__ import annotations

import sys as _sys  # v2: shared paths (common/paths.py) put every component's scripts on the path
_sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "common"))
import paths as v2  # noqa: E402
v2.setup()

import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facets as fc  # noqa: E402
from fill_facets import company_record  # noqa: E402  (name, website and, with pages, the saved page text)

PROFILES = v2.path("outputs-local/v1/facets_sonnet/profiles")
OUT = v2.out("02_profiles") / "facets_sonnet_prompts"


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def split_prompt(prompt: str, with_pages: bool) -> tuple[str, str]:
    """(system, user) as call_cli sent them: the instructions, then the rest without its leading blank line."""
    n = len(fc.instructions(with_pages))
    return prompt[:n], prompt[n:].lstrip()


def rebuild(profile: dict) -> list[dict]:
    """One row per call the profile was made from: the rebuilt prompt and whether its hash matches."""
    iq, name, website = profile["IQ_COMPANY_ID"], profile["company_name"], profile["website"]
    calls = [("pass1", False, profile["input_sha256"])]
    if "gap_fill" in profile:
        calls.append(("pass2_gap_fill", True, profile["gap_fill"]["input_sha256"]))
    if "split_check" in profile:
        raise ValueError(f"{iq}: a split-check pass, which this script does not rebuild")
    rows = []
    for name_of_pass, with_pages, saved in calls:
        prompt, _ = fc.build_prompt(company_record(iq, name, website, with_pages), with_pages)
        system, user = split_prompt(prompt, with_pages)
        rows.append({"IQ_COMPANY_ID": iq, "company_name": name, "pass": name_of_pass, "with_pages": with_pages,
                     "system": system, "user": user, "prompt_sha256": sha256(prompt), "saved_sha256": saved,
                     "match": sha256(prompt) == saved})
    return rows


def main() -> None:
    profiles = sorted(PROFILES.glob("*.json"))
    rows = [r for p in profiles for r in rebuild(json.loads(p.read_text(encoding="utf-8")))]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    if OUT.exists():                                    # never overwrite: the old output moves to history/
        target = OUT.parent / "history" / f"facets_sonnet_prompts_{stamp}"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(OUT), str(target))
    OUT.mkdir(parents=True)
    for r in rows:
        r["system_file"] = f"system_{sha256(r['system'])[:8]}.txt"   # call_cli's name for the shared system prompt
        system_path = OUT / r["system_file"]
        if not system_path.exists():
            system_path.write_text(r["system"], encoding="utf-8")
        call_dir = OUT / "runs" / r["IQ_COMPANY_ID"] / r["pass"]
        call_dir.mkdir(parents=True)
        (call_dir / "prompt_user.txt").write_text(r["user"], encoding="utf-8")
    manifest = pd.DataFrame(rows).drop(columns=["system", "user"])
    manifest.to_csv(OUT / "manifest.csv", index=False)
    run = {"created_at": stamp, "script": "v2/02_profiles/scripts/rebuild_facet_prompts.py",
           "prompt_version": fc.PROMPT_VERSION, "profiles": PROFILES.relative_to(v2.path(".")).as_posix(),
           "companies": len(profiles), "calls": len(rows),
           "calls_by_pass": manifest["pass"].value_counts().to_dict(),
           "hash_matches": int(manifest["match"].sum()), "system_files": sorted(manifest["system_file"].unique())}
    (OUT / "run.json").write_text(json.dumps(run, indent=1), encoding="utf-8")
    print(json.dumps(run, indent=1))
    if not manifest["match"].all():
        sys.exit(f"{(~manifest['match']).sum()} rebuilt prompts do not match their saved hash (manifest.csv)")


if __name__ == "__main__":
    main()
