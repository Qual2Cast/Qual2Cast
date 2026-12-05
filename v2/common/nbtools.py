"""Small helpers every v2 component notebook uses: the inputs table and the checks.

    inputs([...])   one row per input file: rows, sha256, and whether it still matches the seeded copy
                    (outputs-local/v1a/seed_manifest.json) or is new in v1a.
    matches(p, h)   whether file p is still the one a run recorded with sha256 h, line endings aside.
    Checks()        collect named pass/fail checks against the saved v1 numbers; .show() prints them and
                    raises if any failed, so a notebook run fails loudly instead of drifting.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

import paths


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# A recorded hash of a file with mixed line endings, which no checkout reproduces (git stores the file with LF) ->
# the hash of the same bytes with LF line endings. Taken 2026-12-05 from the original file in Michael's working copy,
# whose raw bytes match the recorded hash: v2/09_analysis/PREREG_TRAITS.md (169 CRLF lines plus the 2026-11-27
# amendment appended with LF), recorded by the trait X-learner's v3_final runs.
MIXED_LINE_ENDINGS = {
    "ee3cf1b55841fc0d6d8bd493ace7998bdb4ff3f1833847f99307d7dd60b2f5e4":
        "2da76fe99e602494f111fbbfaaa623cb19cba59c558e01b2ca43c19ace44d434",
}


def matches(path: Path, recorded: str) -> bool:
    """Whether a file is still the one a run recorded, line endings aside. A run records the sha256 of the file as
    checked out on its machine; a clone with other line-ending settings (Windows core.autocrlf, or Mac and Linux)
    has the same content with LF or CRLF line ends. So the file matches if the recorded hash is that of its bytes
    as they are, with LF line ends, or with CRLF line ends. Any other difference still fails."""
    data = Path(path).read_bytes()
    lf = data.replace(b"\r\n", b"\n")
    forms = {hashlib.sha256(b).hexdigest() for b in (data, lf, lf.replace(b"\n", b"\r\n"))}
    return recorded in forms or MIXED_LINE_ENDINGS.get(recorded) == hashlib.sha256(lf).hexdigest()


def _seeded() -> dict[str, str]:
    manifest = paths.V1A_OUTPUTS / "seed_manifest.json"   # v1a seeded from v1; v2 reads those files in place
    if not manifest.exists():
        return {}
    return {c["v1a_path"]: c["sha256"] for c in json.loads(manifest.read_text(encoding="utf-8"))["copied"]}


def inputs(relative_paths: list[str]) -> pd.DataFrame:
    seeded = _seeded()
    rows = []
    for rel in relative_paths:
        p = paths.path(rel)
        if p.is_dir():
            rows.append({"input": rel, "rows": None, "sha256": "(folder)", "status": "folder"})
            continue
        digest = sha256(p)
        n = None
        if p.suffix == ".csv" or p.name.endswith(".csv.gz"):
            n = len(pd.read_csv(p, usecols=[0]))
        status = ("matches seed" if rel in seeded and matches(p, seeded[rel]) else
                  "CHANGED since seed" if rel in seeded else "new in v1a")
        rows.append({"input": rel, "rows": n, "sha256": digest[:12], "status": status})
    return pd.DataFrame(rows)


class Checks:
    def __init__(self) -> None:
        self.rows: list[dict] = []

    def add(self, name: str, ok: bool, detail: str = "") -> None:
        self.rows.append({"check": name, "result": "pass" if ok else "FAIL", "detail": detail})

    def show(self) -> pd.DataFrame:
        table = pd.DataFrame(self.rows)
        failed = table[table["result"] == "FAIL"]
        print(f"{len(table) - len(failed)}/{len(table)} checks pass")
        if len(failed):
            raise AssertionError("failed checks:\n" + failed.to_string(index=False))
        return table
