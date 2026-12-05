"""
Rerun every v2 notebook from top to bottom and print one line per notebook with its checks.

Each notebook reads the saved results, rebuilds its tables and figures, and ends with checks against the saved
numbers (common/nbtools.Checks: "12/12 checks pass"). No notebook calls a model: the cells that would are behind
switches that are off (FINAL_CHECK, EXECUTE). The executed copies go to rerun/ at the repository root (ignored by
git); the committed notebooks are not changed. Some notebooks save their figures in a new dated folder under
outputs-local/v2/ (nothing is overwritten); the folders a rerun added are listed at the end.

  uv run python v2/rerun_notebooks.py              # every notebook, in pipeline order
  uv run python v2/rerun_notebooks.py 03 06        # only notebooks whose path contains "03" or "06"

Exit code 1 if any notebook stops on an error or a failed check.
"""

from __future__ import annotations

import asyncio
import re
import subprocess
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

ROOT = Path(__file__).resolve().parents[1]
V2 = ROOT / "v2"
OUT = ROOT / "rerun"
CHECKS = re.compile(r"(\d+)/(\d+) checks pass")


def notebooks(filters: list[str]) -> list[Path]:
    found = sorted([*V2.glob("*.ipynb"), *V2.glob("*/*.ipynb")], key=lambda p: p.relative_to(V2).as_posix())
    return [p for p in found if not filters or any(f in p.relative_to(V2).as_posix() for f in filters)]


def untracked_outputs() -> set[str]:
    """Untracked folders and files under outputs-local/, as git lists them (one entry per new folder)."""
    res = subprocess.run(["git", "status", "--porcelain", "--untracked-files=normal", "outputs-local"], cwd=ROOT,
                         capture_output=True, text=True)
    return {line[3:] for line in res.stdout.splitlines() if line.startswith("?? ")}


def checks_line(nb) -> str:
    """The last "N/M checks pass" the notebook printed, or "" if it has no checks."""
    found = ""
    for cell in nb.cells:
        for out in cell.get("outputs", []):
            text = out.get("text", "") if out.get("output_type") == "stream" else ""
            for m in CHECKS.finditer(text):
                found = m.group(0)
    return found


def failed_checks(error: str) -> list[str]:
    """The names of the failed checks in a Checks.show() error, or the error's last line."""
    plain = re.sub(r"\x1b\[[0-9;]*m", "", error)
    rows = [ln.strip() for ln in plain.splitlines() if re.search(r"\sFAIL(\s|$)", ln)]
    if rows:
        return [re.split(r"\s{2,}FAIL", r)[0].strip() for r in rows]
    lines = [ln for ln in plain.strip().splitlines() if ln.strip()]
    return [lines[-1].strip()] if lines else ["error"]


def run(path: Path) -> tuple[bool, str, list[str]]:
    nb = nbformat.read(path, as_version=4)
    client = NotebookClient(nb, timeout=3600, kernel_name="python3",
                            resources={"metadata": {"path": str(path.parent)}})
    problems: list[str] = []
    try:
        client.execute(stderr=subprocess.DEVNULL)   # the kernel's own start-up warnings; cell errors still come through
        ok = True
    except CellExecutionError as exc:
        ok, problems = False, failed_checks(str(exc))
    target = OUT / path.relative_to(V2)
    target.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(nb, target)
    return ok, checks_line(nb), problems


def main() -> None:
    if sys.platform == "win32":   # the Jupyter kernel's zmq needs the selector event loop on Windows
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    paths = notebooks(sys.argv[1:])
    if not paths:
        sys.exit(f"no notebook matches {sys.argv[1:]}")
    before = untracked_outputs()
    width = max(len(p.relative_to(V2).as_posix()) for p in paths) + 2
    failures = 0
    for path in paths:
        name = path.relative_to(V2).as_posix()
        print(f"{name:<{width}}", end="", flush=True)
        start = time.monotonic()
        ok, checks, problems = run(path)
        secs = f"({time.monotonic() - start:.0f} s)"
        status = (checks or "ran (no checks)") if ok else (f"{checks}, stopped" if checks else "stopped on an error")
        print(f"{status:<30}{secs}")
        for problem in problems:
            print(f"{'':<{width}}  failed: {problem}")
        failures += not ok
    added = sorted(untracked_outputs() - before)
    print(f"\n{len(paths) - failures} of {len(paths)} notebooks ran with no failed check. "
          f"Executed copies: {OUT.relative_to(ROOT).as_posix()}/")
    if added:
        print("These notebooks also saved new figure folders (nothing was overwritten):")
        for item in added:
            print(f"  {item}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
