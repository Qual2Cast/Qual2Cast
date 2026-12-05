"""nbtools.matches: a file still matches the hash a run recorded when only its line endings differ."""

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402
paths.setup()
import nbtools  # noqa: E402


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def test_same_bytes_and_other_line_endings_match(tmp_path):
    lf = b"a,b\n1,2\n"
    crlf = lf.replace(b"\n", b"\r\n")
    for recorded in (sha(lf), sha(crlf)):
        for on_disk in (lf, crlf):
            (tmp_path / "f.csv").write_bytes(on_disk)
            assert nbtools.matches(tmp_path / "f.csv", recorded)


def test_changed_content_does_not_match(tmp_path):
    (tmp_path / "f.csv").write_bytes(b"a,b\n1,3\n")
    assert not nbtools.matches(tmp_path / "f.csv", sha(b"a,b\n1,2\n"))


def test_binary_file_matches_only_as_is(tmp_path):
    data = bytes(range(256))
    (tmp_path / "f.bin").write_bytes(data)
    assert nbtools.matches(tmp_path / "f.bin", sha(data))
    assert not nbtools.matches(tmp_path / "f.bin", sha(data + b"x"))


def test_mixed_line_endings_plan_matches_its_lf_form(tmp_path):
    (recorded, lf_sha), = nbtools.MIXED_LINE_ENDINGS.items()
    plan = paths.path("v2/09_analysis/PREREG_TRAITS.md")
    lf = plan.read_bytes().replace(b"\r\n", b"\n")
    assert sha(lf) == lf_sha                       # the committed plan is the recorded one, line endings aside
    (tmp_path / "plan.md").write_bytes(lf.replace(b"\n", b"\r\n"))   # a Windows clone's checkout
    assert nbtools.matches(tmp_path / "plan.md", recorded)
