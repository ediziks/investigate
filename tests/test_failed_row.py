"""A failed read leaves one row in `index.tsv`: the same 8 columns as a saved reading, the file columns (main file, sha256,
full file) and the published date empty, the status the NOT CHECKED line as printed. Empty file columns mean "not read".
The output and exit code stay those of the read; a row that cannot be written changes nothing. No test touches the network."""
from __future__ import annotations

import importlib.util
import io
import sys
import types
from pathlib import Path

import pytest

import pagelib
import pagesave
import read_url
from test_chain import ARTICLE
from test_read_url import ALL_FAIL, NO_NETWORK, NOW, failing, never, route, run

COOLBLUE = {"direct": route("shop_coolblue.html", 403), "parallel": never("parallel"), "jina": never("jina"),
            "exa": never("exa"), "archive": failing("archive", "no capture")}


def rows(tmp_path):
    return [r.split("\t") for r in (tmp_path / "pages/index.tsv").read_text(encoding="utf-8").splitlines()]


def test_the_row_of_one_failure_is_pinned(tmp_path):
    code, text = run(["https://www.coolblue.nl/x"], COOLBLUE, tmp_path)
    assert code == 2
    assert (tmp_path / "pages/index.tsv").read_text(encoding="utf-8") == (
        "https://www.coolblue.nl/x\t\tARCHIVE COPY\t\t2026-12-02T10:00Z\t"
        "NOT CHECKED: direct: wall: bot check; archive: not fetched: no capture\t\t\n")  # a 403 with a body is a wall
    assert sorted(p.name for p in (tmp_path / "pages").iterdir()) == ["index.tsv"]  # no page copy, no temp file


def test_the_status_column_is_the_printed_line_and_the_route_the_last_one_tried(tmp_path):
    code, text = run(["https://example.org/x"], {"direct": failing("direct"), **ALL_FAIL}, tmp_path)
    (row,) = rows(tmp_path)
    assert code == 2 and len(row) == 8 and row[5] == text.splitlines()[1] and row[2] == "ARCHIVE COPY"
    assert row[0] == "https://example.org/x" and row[4] == NOW and row[1] == row[3] == row[6] == row[7] == ""


def test_a_reading_service_tried_last_is_named_as_on_the_route_line(tmp_path):
    code, _ = run(["https://example.org/x", "--no-archive"], {"direct": failing("direct"), **ALL_FAIL}, tmp_path)
    assert code == 2 and rows(tmp_path)[0][2].startswith("reading service (")


def test_routes_skipped_for_the_budget_are_not_the_route_tried(tmp_path):
    class Clock:
        now = 0.0
        def __call__(self): return self.now
    clock = Clock()
    def slow(url, timeout=None):
        clock.now += 1000
        return failing("direct")(url)
    code, text = run(["https://example.org/x"], {"direct": slow, **ALL_FAIL}, tmp_path, clock=clock)
    assert code == 2 and "skipped" in text and rows(tmp_path)[0][2] == "direct fetch"


def test_nothing_tried_gives_the_fixed_route_text():
    def failed(tried):
        return pagelib.Read("u", "u", "none", "", pagelib.Verdict(False, "x"), None, tried=tried)
    assert read_url._failed_route_text(failed([]), False) == "none"
    assert read_url._failed_route_text(failed([("direct", pagelib.SKIPPED)]), False) == "none"
    assert read_url._failed_route_text(failed([("archive", "moved"), ("direct (new address)", "HTTP 404")]), False) == "direct fetch"
    assert read_url._failed_route_text(failed([("direct", "wall: bot check")]), True) == "saved file"


def test_a_line_break_or_tab_in_the_status_becomes_a_space(tmp_path):
    pagesave.save_failure("https://e.org/a", tmp_path / "pages", NOW, route_text="direct\tfetch",
                          status="NOT CHECKED: a\tb\nc d")
    text = (tmp_path / "pages/index.tsv").read_text(encoding="utf-8")
    assert text == "https://e.org/a\t\tdirect fetch\t\t2026-12-02T10:00Z\tNOT CHECKED: a b c d\t\t\n"


def test_a_url_with_a_user_name_or_password_leaves_no_row(tmp_path):
    code, text = run(["https://user:secret@example.org/x"], {"direct": failing("direct"), **ALL_FAIL}, tmp_path)
    assert code == 2 and not (tmp_path / "pages").exists()


def test_a_failed_read_of_a_saved_file_writes_a_row_like_a_read_one(tmp_path):
    wall = tmp_path / "wall.html"
    wall.write_bytes(b"<html><head><title>Just a moment...</title></head><body><p>Checking your browser before accessing.</p></body></html>")
    code, text = run(["--file", str(wall)], NO_NETWORK, tmp_path)
    assert code == 2
    assert (tmp_path / "pages/index.tsv").read_text(encoding="utf-8") == (
        "file: wall.html\t\tsaved file\t\t2026-12-02T10:00Z\tNOT CHECKED: saved file: wall: bot check\t\t\n")


def test_a_failed_row_goes_to_the_pages_folder_only_not_the_mirror(tmp_path):
    mirror = tmp_path / "mirror"
    code, _ = run(["https://www.coolblue.nl/x"], COOLBLUE, tmp_path, env={"INVESTIGATE_PAGES_MIRROR": str(mirror)})
    assert code == 2 and len(rows(tmp_path)) == 1 and not mirror.exists()


# ---- a row that cannot be written changes nothing


@pytest.mark.parametrize("block", ["file in place of the folder", "folder in place of the index", "read-only folder",
                                   "parent not creatable"])
def test_an_index_that_cannot_be_written_leaves_the_output_and_exit_code_as_they_were(tmp_path, block):
    want = run(["https://www.coolblue.nl/x"], COOLBLUE, tmp_path / "ok")
    base = tmp_path / "blocked"
    base.mkdir()
    pages = base / "pages"
    if block == "file in place of the folder":
        pages.write_text("a file", encoding="utf-8")
    elif block == "folder in place of the index":
        (pages / "index.tsv").mkdir(parents=True)
    elif block == "read-only folder":
        pages.mkdir()
        pages.chmod(0o500)
    else:  # --dir under a file: the folder can never be made
        (base / "plain").write_text("x", encoding="utf-8")
    argv = ["https://www.coolblue.nl/x"]
    out = io.StringIO()
    target = base / "plain" / "pages" if block == "parent not creatable" else pages
    try:
        code = read_url.main(argv + ["--dir", str(target)], routes=COOLBLUE, now=lambda: NOW, out=out, env={})
    finally:
        if block == "read-only folder":
            pages.chmod(0o700)
    assert (code, out.getvalue()) == want
    if block == "read-only folder":
        assert list(pages.iterdir()) == []


def test_any_error_of_the_row_writer_is_swallowed(tmp_path, monkeypatch):
    want = run(["https://www.coolblue.nl/x"], COOLBLUE, tmp_path / "ok")
    def broken(*a, **k): raise RuntimeError("boom")
    monkeypatch.setattr(pagesave, "save_failure", broken)
    assert run(["https://www.coolblue.nl/x"], COOLBLUE, tmp_path / "b") == want


# ---- readers of index.tsv: a row with empty file columns is not a read page

RUNPAGES = Path(__file__).resolve().parents[2] / "eval" / "evalkit" / "runpages.py"


@pytest.fixture
def runpages(monkeypatch):
    """The eval's real `runpages` (it reads the mirrored index to find the run's copy of a page), loaded with its imports
    stubbed: its own dependencies are not in this test project. The URL key is the URL itself."""
    if not RUNPAGES.is_file():
        pytest.skip("dev/eval/evalkit/runpages.py not in this checkout")
    pkg = types.ModuleType("evalkit")
    checks = types.ModuleType("evalkit.checks")
    checks.Page, checks.normalize_url = object, lambda u: u
    judge = types.ModuleType("evalkit.judge")
    judge.Claim = judge.ClaimVerdict = object
    pkg.checks, pkg.judge = checks, judge
    for name, mod in (("evalkit", pkg), ("evalkit.checks", checks), ("evalkit.judge", judge)):
        monkeypatch.setitem(sys.modules, name, mod)
    spec = importlib.util.spec_from_file_location("runpages_under_test", RUNPAGES)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


URL = "https://example.org/a"
FAILS = {"direct": failing("direct", "HTTP 503"), **ALL_FAIL}


def test_a_failed_row_alone_never_satisfies_a_lookup(tmp_path, runpages):
    code, _ = run([URL], FAILS, tmp_path)
    assert code == 2 and len(rows(tmp_path)) == 1
    assert runpages.load(tmp_path / "pages") == {}


@pytest.mark.parametrize("order", ["failed first", "failed after"])
def test_a_failed_row_beside_a_read_of_the_same_url_gives_the_saved_copy(tmp_path, runpages, order):
    ok = {"direct": route(ARTICLE)}
    for routes in ([FAILS, ok] if order == "failed first" else [ok, FAILS]):
        run([URL], routes, tmp_path)
    got = rows(tmp_path)
    saved = next(r for r in got if r[1])
    assert len(got) == 2 and [bool(r[1]) for r in got] == ([False, True] if order == "failed first" else [True, False])
    assert runpages.load(tmp_path / "pages") == {URL: (tmp_path / "pages" / saved[1]).read_text(encoding="utf-8")}
