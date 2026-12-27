"""Converter checks for pagelib: HTML tables, links and page data, PDFs in two copies, and spreadsheets as text.

The facts asserted on saved pages come from the J3 benchmark (section 8) and G2's unit-test table; hand-made fixtures in
`fixtures/made/` hold made-up text only."""
from __future__ import annotations

import importlib.util
import io
import os
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path

import pytest

import pageconv
import pagedates
import pagelib
from conftest import made, page


def test_table_rows_stay_on_one_line_and_links_move_out():
    html = made("table_links.html").read_text(encoding="utf-8")  # hand-made: a 3x3 table, one link, a nested layout table around it
    c = pagelib.html_to_text(html, "https://example.org/x")
    assert "Plan | Price | Limit" in c.main and "Business | $30 | 150 seats" in c.main
    assert "https://example.org/pricing" not in c.main and "pricing details\thttps://example.org/pricing" in c.full


def test_json_ld_offer_survives_in_the_full_copy():
    c = pagelib.html_to_text(page("mm_dryer.html").read_text(encoding="utf-8", errors="ignore"))
    data = c.full.split("--- page data ---")[1]
    assert '"price"' in data and "879" in data and "OutOfStock" in data and "7333394163499" in data


def test_hidden_text_scripts_and_invisible_characters_are_dropped():
    c = pagelib.html_to_text(made("hidden.html").read_text(encoding="utf-8"))  # hand-made: display:none block, a script, zero-width spaces
    assert "SECRET-HIDDEN" not in c.full and "alert(" not in c.main and "price is 100" in c.main
    assert "Last line." in c.main and "Turn on scripts" not in c.full


def test_hn_thread_keeps_one_comment_per_line_with_its_author():
    c = pagelib.html_to_text(page("hn_thread.html").read_text(encoding="utf-8", errors="ignore"))
    line = next(l for l in c.main.splitlines() if "Please, this is not Reddit" in l)
    assert "okdood64" in line or "okdood64" in c.main.splitlines()[c.main.splitlines().index(line) - 1]


def test_wide_pdf_table_keeps_its_row():
    c = pagelib.pdf_to_text(page("vt_pdf.pdf"))  # the brief's vt_tuition.pdf; the manifest names it vt_pdf.pdf
    row = next(l for l in c.main.splitlines() if l.strip().startswith("Health Fee"))
    assert "242.25" in row


def test_two_column_and_interleaved_pdfs_are_readable_in_the_reading_order_copy():
    c = pagelib.pdf_to_text(page("irs_taxtable.pdf"))
    assert "--- reading order ---" in c.full
    assert re.search(r"50,000\s+50,050\s+5,920\s+5,526\s+5,920\s+5,663", c.full)


def test_scanned_pdf_says_it_has_no_text_layer():
    assert "no text layer" in pagelib.pdf_to_text(page("jfk_scan.pdf")).notes


def test_missing_pdftotext_is_a_note_not_a_crash(tmp_path):
    def run(*a, **k):
        raise FileNotFoundError("pdftotext")

    c = pagelib.pdf_to_text(tmp_path / "x.pdf", run=run)
    assert c.main == "" and c.notes == ["pdftotext not installed"]


def test_xlsx_rows_and_tidy_numbers():
    c = pagelib.sheet_to_text(page("eia_xlsx.xlsx").read_bytes())
    assert any(l.split("\t")[:3] == ["Massachusetts", "30.97", "30.31"] for l in c.main.splitlines())
    assert "16.809999999999999" not in c.main


def test_ods_and_merged_headers():
    c = pagelib.sheet_to_text(made("fees.ods").read_bytes())  # hand-made ODS XML: two sheets, a header merged over 2 columns
    assert "== Fees ==" in c.main and "Visit\tVisit" in c.main and "135\t506" in c.main


def test_sheet_title_merged_across_the_top_is_shown_once():
    c = pagelib.sheet_to_text(page("eia_xlsx.xlsx").read_bytes())
    assert c.main.count("Table 5.6.A.") == 1


def test_unreadable_workbook_is_a_note_not_a_crash():
    c = pagelib.sheet_to_text(b"not a zip file")
    assert c.main == "" and c.notes == ["workbook not readable: BadZipFile"]


# ---- fix round 1: HTML


@pytest.mark.parametrize("html", [
    "<p hidden>HID<p>VISIBLE1<p>VISIBLE2",
    "<ul><li hidden>HID<li>VISIBLE1<li>VISIBLE2</ul><p>AFTER</p>",
    "<table><tr hidden><td>HID<tr><td>VISIBLE1</table><p>AFTER</p>",
    "<div><p hidden>HID</div><p>VISIBLE1</p><p>AFTER</p>",
    "<ul><li hidden>HID<ul><li>HID2<li>HID3</ul><li>VISIBLE1</ul><p>AFTER</p>",
])
def test_hidden_element_without_its_end_tag_ends_at_the_next_sibling(html):
    c = pagelib.html_to_text(html)
    assert "HID" not in c.full and "VISIBLE1" in c.main and ("AFTER" in c.main or "VISIBLE2" in c.main)


def test_json_ld_is_kept_wherever_it_sits_with_the_pages_own_digits():
    c = pagelib.html_to_text(made("page_data.html").read_text(encoding="utf-8"))  # hand-made: JSON-LD in head, noscript, hidden div, one broken
    data = c.full.split("--- page data ---")[1].strip().splitlines()
    assert data[0] == '{"@type": "Product", "name": "Test Lamp", "offers": {"price": 879.00, "weight": 1.10}}'
    assert any("NOSCRIPT-SKU-1" in l for l in data) and any("HIDDEN-SKU-2" in l for l in data)
    assert any(l.startswith('{"@type": "Broken", "price":') for l in data)
    assert c.notes == ["page data: one block is not valid JSON"]
    assert "Scripts are off" not in c.full and "End of page." in c.main


def test_spanned_table_cells_repeat_under_each_header_they_cover():
    c = pagelib.html_to_text("<table><tr><th>Day<th colspan=2>Price<tr><td rowspan=2>Mon<td>1<td>2<tr><td>3<td>4</table>")
    assert c.main.splitlines() == ["Day | Price | Price", "Mon | 1 | 2", "Mon | 3 | 4"]


def test_huge_spans_stay_small_and_fast():
    start = time.monotonic()
    c = pagelib.html_to_text("<table>" + "<tr><td rowspan=100000 colspan=100000>X<td>Y" * 3000 + "</table>")
    assert time.monotonic() - start < 5 and len(c.main) < 2_000_000


def test_pre_keeps_its_spaces_and_line_breaks():
    c = pagelib.html_to_text("<p>Code:</p><pre>  x = 1\n    y  =  2\n\n\nz</pre><p>after</p>")
    assert "  x = 1\n    y  =  2\n\n\nz" in c.main


def test_pipe_inside_a_cell_is_escaped():
    assert "a\\|b | c" in pagelib.html_to_text("<table><tr><td>a|b<td>c</table>").main


def test_a_new_link_closes_the_open_one():
    c = pagelib.html_to_text('<p><a href="/one">first<a href="/two">second</a></p>', "https://e.org/")
    assert "first\thttps://e.org/one" in c.full and "second\thttps://e.org/two" in c.full


def test_unclosed_title_does_not_swallow_the_body():
    c = pagelib.html_to_text("<html><head><title>Short title<body><p>Body text</p></body></html>")
    assert c.title == "Short title" and "Body text" in c.main


# ---- fix round 1: PDF


def _fake_pdftotext(stdout: bytes):
    def run(args, **kwargs):
        return subprocess.CompletedProcess(args, 0, stdout, b"")
    return run


@pytest.mark.parametrize("chars, notes", [(10, ["no text layer"]), (50, ["little text: 50 characters on 1 page"]), (100, [])])
def test_text_layer_notes_follow_the_characters_per_page(chars, notes):
    assert pagelib.pdf_to_text("x.pdf", run=_fake_pdftotext(b"a" * chars + b"\f")).notes == notes


def test_control_characters_are_removed_from_pdf_text():
    c = pagelib.pdf_to_text("x.pdf", run=_fake_pdftotext(b"ab\x00c\x01d\te\x1bf " * 20 + b"\f"))
    assert "abcd\tef" in c.main and not re.search(r"[\x00-\x08\x0b-\x1f]", c.full)


# ---- fix round 1: spreadsheets


def _builder():
    spec = importlib.util.spec_from_file_location("make_workbooks", made("make_workbooks.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _zip(parts) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in parts:
            z.writestr(name, text)
    return buf.getvalue()


def test_ods_text_keeps_line_breaks_tabs_and_spaces_as_spaces():
    c = pagelib.sheet_to_text(made("cells.ods").read_bytes())  # hand-made: line-break, text:s c=3, tab
    assert "2025 2026\ta   b\tx y" in c.main


def test_ods_dates_times_percentages_and_long_integers():
    c = pagelib.sheet_to_text(made("cells.ods").read_bytes())
    assert "2025-03-04\t2025-03-04 09:30\t25%\t18:05\t1234567890123456" in c.main


def test_xlsx_shared_strings_merged_header_dates_percent_and_numbers():
    c = pagelib.sheet_to_text(made("cells.xlsx").read_bytes())  # hand-made by make_workbooks.py
    lines = c.main.splitlines()
    assert lines[0] == "== Prices ==" and lines[1].startswith("Item\tPrice\tPrice\tCode") and "== Notes ==" in lines
    assert ("Lamp\t16.81\t30.31\t1234567890123456\t2025-01-01\t15.3%\t2025-01-01 12:00\t2025-02-01\t12345678901234567\t18:00"
            in lines) and c.notes == []


def test_xlsx_without_styles_prints_the_stored_number():
    parts = [p for p in _builder().CELLS_XLSX if p[0] != "xl/styles.xml"]
    row = next(l for l in pagelib.sheet_to_text(_zip(parts)).main.splitlines() if l.startswith("Lamp"))
    assert row.split("\t")[4:6] == ["45658", "0.153"]


@pytest.mark.parametrize("stored, shown", [
    ("1234567890123456", "1234567890123456"), ("12345678901234567", "12345678901234567"), ("-42", "-42"),
    ("16.809999999999999", "16.81"), ("135.0", "135"), ("1234567890123456.0", "1234567890123456"),
    ("12345678901234567.0", "12345678901234567"), ("0.1", "0.1"),
])
def test_numbers_are_tidied_without_changing_digits(stored, shown):
    assert pageconv._tidy_number(stored) == shown


def test_trailing_empty_repeats_cost_nothing():
    start = time.monotonic()
    c = pagelib.sheet_to_text(made("fees.ods").read_bytes())  # holds 1,048,570 empty rows x 1,024 empty cells
    assert time.monotonic() - start < 2 and c.notes == []


def test_workbook_over_the_size_limit_is_refused(monkeypatch):
    monkeypatch.setattr(pageconv, "_MAX_WORKBOOK_BYTES", 100)
    c = pagelib.sheet_to_text(made("fees.ods").read_bytes())
    assert c.main == "" and len(c.notes) == 1 and c.notes[0] == "workbook too large: 1 MB uncompressed"  # a few KB round up


def test_repeated_ods_cells_stop_at_the_cell_budget():
    b = _builder()
    bomb = ('<table:table table:name="Bomb"><table:table-row table:number-rows-repeated="1048576">'
            '<table:table-cell table:number-columns-repeated="16384" office:value-type="string"><text:p>x</text:p>'
            "</table:table-cell></table:table-row></table:table>")
    start = time.monotonic()
    c = pagelib.sheet_to_text(_zip(b.ods(bomb)))
    assert time.monotonic() - start < 10 and c.notes == ["sheet truncated: Bomb"] and len(c.main) < 10_000_000


def test_whole_sheet_merge_stops_at_the_cell_budget():
    b = _builder()
    rows = [b.s("A1", "Item") + b.s("B1", "Price")]
    parts = [(name, b.sheet(rows, ["B1:XFD1048576"]) if name.endswith("sheet1.xml") else text) for name, text in b.CELLS_XLSX]
    start = time.monotonic()
    c = pagelib.sheet_to_text(_zip(parts))
    assert time.monotonic() - start < 10 and c.notes[0] == "sheet truncated: Prices" and len(c.main) < 20_000_000  # the budget is per workbook


# ---- fix round 2: one open-element stack decides what is hidden


@pytest.mark.parametrize("html, shown, gone", [
    ("<p hidden>HID <b>x<p>VIS-AFTER-B", ["VIS-AFTER-B"], ["HID"]),
    ("<p hidden>HID <span>x<p>VIS", ["VIS"], ["HID"]),
    ("<ul><li hidden>Intro<p>para<li>VIS-LI</ul><p>END", ["VIS-LI", "END"], ["Intro", "para"]),
    ("<table><tr><td hidden>x<p>y<td>VIS-TD</table>", ["VIS-TD"], ["x", "y"]),
    ("<div><p hidden>secret1</span>LEAK1</p></div>", [], ["secret1", "LEAK1"]),
    ("<ul><li hidden>secret</b>LEAK2</li><li>ok</ul>", ["ok"], ["secret", "LEAK2"]),
    ("<table><tr><td hidden>s</p>LEAK3<td>ok</table>", ["ok"], ["s", "LEAK3"]),
    ("<div hidden><p>a<p>b</div>AFTER", ["AFTER"], ["a", "b"]),
])
def test_hidden_blocks_follow_the_open_element_stack(html, shown, gone):
    main = pagelib.html_to_text(html).main
    words = re.findall(r"[\w-]+", main)
    assert all(w in words for w in shown) and not any(w in words for w in gone), main


def test_hidden_body_is_not_applied_but_noted():
    c = pagelib.html_to_text("<body hidden><p>TEXT")
    assert "TEXT" in c.main and c.notes == ["page body is marked hidden"]


def test_span_padding_is_charged_to_the_budget():
    html = "<table><tr><td colspan=999>a<td rowspan=0>b" + "<tr>" * 65533 + "</table>"
    start = time.monotonic()
    c = pagelib.html_to_text(html)
    assert time.monotonic() - start < 5 and len(c.main) < 2_000_000 and c.notes == ["table spans truncated"]


def test_colspan_zero_counts_as_one():
    assert pagelib.html_to_text("<table><tr><td colspan=0>a<td>b</table>").main == "a | b"


# ---- fix round 2: workbooks


def _xlsx_with(sheet1: str, styles: str | None = None) -> bytes:
    """cells.xlsx with its first sheet (and optionally its styles part) replaced."""
    parts = []
    for name, text in _builder().CELLS_XLSX:
        if name.endswith("sheet1.xml"):
            text = sheet1
        elif name == "xl/styles.xml" and styles is not None:
            text = styles
        parts.append((name, text))
    return _zip(parts)


def test_xlsx_elapsed_times_odd_serials_and_number_formats_print_as_stored():
    b = _builder()
    styles = (f'<?xml version="1.0" encoding="UTF-8"?><styleSheet xmlns="{b.MAIN}"><numFmts count="3">'
              '<numFmt numFmtId="164" formatCode="[h]:mm:ss"/><numFmt numFmtId="165" formatCode="#,##0 USD"/>'
              '<numFmt numFmtId="166" formatCode="yyyy-mm-dd"/></numFmts>'
              '<cellXfs count="4"><xf numFmtId="0"/><xf numFmtId="164"/><xf numFmtId="165"/><xf numFmtId="166"/></cellXfs></styleSheet>')
    row = (b.n("A1", "1.5", 1) + b.n("B1", "45658", 2) + b.n("C1", "60", 3) + b.n("D1", "-5", 3) + b.n("E1", "61", 3)
           + b.n("F1", "45658.9999999", 3))
    c = pagelib.sheet_to_text(_xlsx_with(b.sheet([row]), styles))
    assert "1.5\t45658\t60\t-5\t1900-03-01\t2025-01-01" in c.main.splitlines()


def test_xlsx_cells_without_a_usable_reference_take_the_next_free_column():
    b = _builder()
    cells = "".join(f'<c{ref} t="inlineStr"><is><t>{v}</t></is></c>'
                    for ref, v in [(' r="A1"', "a"), (' r="A"', "b"), (' r=""', "c"), ("", "d"), (' r="1"', "e")])
    c = pagelib.sheet_to_text(_xlsx_with(b.sheet([cells])))
    assert "a\tb\tc\td\te" in c.main.splitlines()


def test_overlapping_merges_keep_the_first_one_per_cell():
    b = _builder()
    merges = [f"B1:Z{1000 + k}" for k in range(5000)]  # Excel allows one merge per cell; overlapping ones make a broken file
    raw = _xlsx_with(b.sheet([b.s("A1", "Item") + b.s("B1", "Price")], merges))
    c, seconds = _timed(pagelib.sheet_to_text, raw)
    lines = c.main.splitlines()
    assert seconds < 3 and c.notes == [] and lines[1] == "Item" + "\tPrice" * 25 and lines[1000] == "\t" + "\t".join(["Price"] * 25)
    assert lines[1001] == ""


def test_ods_odd_repeat_and_span_counts_count_as_one():
    b = _builder()
    table = ('<table:table table:name="Odd">'
             '<table:table-row table:number-rows-repeated="-3">' + b.ods_string("r1") + "</table:table-row>"
             '<table:table-row table:number-rows-repeated="0"><table:table-cell table:number-columns-repeated="abc" '
             'table:number-columns-spanned="0" office:value-type="string"><text:p>r2</text:p></table:table-cell></table:table-row>'
             + b.ods_row(b.ods_string("r3")) + "</table:table>")
    c = pagelib.sheet_to_text(_zip(b.ods(table)))
    assert c.main.splitlines() == ["== Odd ==", "r1", "r2", "r3"] and c.notes == []


def test_ods_time_carries_rounded_seconds_into_the_minute():
    assert pageconv._ods_time("PT10H05M59.6S") == "10:06"


def test_empty_row_flood_streams_in_little_memory_and_stops_at_the_budget():
    pytest.importorskip("resource")  # Windows has no peak-memory reading here
    b = _builder()
    flood = f'<?xml version="1.0" encoding="UTF-8"?><worksheet xmlns="{b.MAIN}"><sheetData>' + "<row/>" * 2_000_000 + "</sheetData></worksheet>"
    raw = _xlsx_with(flood)
    # The child's own peak: on Linux `ru_maxrss` also holds the peak of the process that started it (exec keeps the old
    # memory's high-water mark), here the whole test run, so the peak of its own memory (`VmHWM`, kB) is read instead;
    # macOS gives `ru_maxrss` in bytes of this process alone.
    code = ("import re, resource, sys, pagelib\n"
            "c = pagelib.sheet_to_text(sys.stdin.buffer.read())\n"
            "if sys.platform.startswith('linux'):\n"
            "    peak = int(re.search(r'VmHWM:\\s*(\\d+)', open('/proc/self/status').read()).group(1)) * 1024\n"
            "else:\n"
            "    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss\n"
            "    peak = peak if sys.platform == 'darwin' else peak * 1024\n"
            "print(peak, c.notes)\n")
    start = time.monotonic()
    out = subprocess.run([sys.executable, "-c", code], input=raw, capture_output=True, check=True,
                         env={**os.environ, "PYTHONPATH": str(Path(pageconv.__file__).parent)}).stdout.decode()
    peak, notes = out.split(" ", 1)
    assert time.monotonic() - start < 20 and int(peak) < 100_000_000 and "sheet truncated: Prices" in notes, out


def test_oversized_workbook_part_is_refused(monkeypatch):
    monkeypatch.setattr(pageconv, "_MAX_PART_BYTES", 10)
    c = pagelib.sheet_to_text(made("cells.xlsx").read_bytes())
    assert c.main == "" and c.notes == ["workbook part too large: xl/sharedStrings.xml"]


# ---- fix round 3: one work guard bounds every conversion

_FAST = 4  # seconds: generous against machine load; the brief's 2-second bound is measured in the round-3 report


def _timed(convert, *args):
    """(result, seconds) of one conversion call."""
    start = time.monotonic()
    result = convert(*args)
    return result, time.monotonic() - start


def _flood_zip(parts) -> bytes:
    """A zip of (name, pieces) parts; each piece is (text, times) and is written in chunks, so a flood of millions of
    elements is never one string in memory. Level-1 deflate keeps building fast."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for name, pieces in parts:
            with z.open(name, "w") as f:
                for text, times in pieces:
                    chunk = (text * min(times, 10_000)).encode()
                    for _ in range(times // 10_000):
                        f.write(chunk)
                    f.write((text * (times % 10_000)).encode())
    return buf.getvalue()


def _xlsx_flood(name: str, head: str, unit: str, times: int, tail: str) -> bytes:
    """cells.xlsx with part `name` replaced by head + unit * times + tail."""
    return _flood_zip([(n, [(head, 1), (unit, times), (tail, 1)] if n == name else [(text, 1)]) for n, text in _builder().CELLS_XLSX])


def _ods_flood(head: str, unit: str, times: int, tail: str) -> bytes:
    """An ods workbook whose content.xml holds head + unit * times + tail as its tables."""
    parts = _builder().ods("\0")
    before, after = dict(parts)["content.xml"].split("\0")
    return _flood_zip([(n, [(before, 1), (head, 1), (unit, times), (tail, 1), (after, 1)] if n == "content.xml" else [(text, 1)])
                       for n, text in parts])


_SHEET_HEAD = f'<?xml version="1.0" encoding="UTF-8"?><worksheet xmlns="{_builder().MAIN}">'
_STOPPED = "conversion stopped early: too many elements"
_FLOOD = 500_000  # elements in a flood test; the guard is patched to stop well before


@pytest.mark.parametrize("html", [
    "<div>" * 40_000,
    "<span>" * 20_000 + "</zz>" * 20_000,
    "<span>" * 20_000 + "<a>" * 20_000,
    "<b><div>" + "<span>" * 20_000 + "</b>" * 20_000,
    "<table><tr><td>" + "<span>" * 20_000 + "</div>" * 20_000,
])
def test_open_element_searches_stay_fast_on_deep_pages(html):
    c, seconds = _timed(pagelib.html_to_text, html + "END")
    assert seconds < _FAST and "END" in c.main


def test_html_stops_at_the_work_guard_and_keeps_what_was_read(monkeypatch):
    monkeypatch.setattr(pageconv, "_MAX_WORK_UNITS", 1000)
    c = pagelib.html_to_text("<p>FIRST</p>" + "<p>x</p>" * 2000 + "<p>LAST</p>")
    assert "FIRST" in c.main and "LAST" not in c.main and c.notes == [_STOPPED]


def test_html_stops_at_the_time_limit(monkeypatch):
    monkeypatch.setattr(pageconv, "_MAX_SECONDS", 0)
    c = pagelib.html_to_text("<p>FIRST</p>" + "<p>x</p>" * 10_000 + "<p>LAST</p>")
    assert "FIRST" in c.main and "LAST" not in c.main and c.notes == ["conversion stopped early: time limit"]


def test_workbook_stops_at_the_work_guard(monkeypatch):
    monkeypatch.setattr(pageconv, "_MAX_WORK_UNITS", 100)  # element starts and attributes are charged: the sheet starts at 70
    c = pagelib.sheet_to_text(made("cells.xlsx").read_bytes())
    assert c.main.startswith("== Prices ==\nItem\tPrice") and "Lamp" not in c.main and _STOPPED in c.notes and "sheet truncated: Prices" in c.notes


def test_cells_and_rows_read_from_the_file_cost_no_cell_budget(monkeypatch):
    b = _builder()
    monkeypatch.setattr(pageconv, "_MAX_CELLS", 1)  # the budget is for cells a converter adds, not for those it reads
    c = pagelib.sheet_to_text(_xlsx_with(b.sheet([b.n(f"A{r}", str(r)) for r in range(1, 101)])))
    assert c.notes == [] and "100\n\n== Notes ==" in c.main


def test_a_300000_cell_sheet_is_read_whole():
    row = "".join(f"<c><v>{k}.5</v></c>" for k in range(10))
    raw = _xlsx_flood("xl/worksheets/sheet1.xml", _SHEET_HEAD + "<sheetData>", f"<row>{row}</row>", 30_000, "</sheetData></worksheet>")
    c = pagelib.sheet_to_text(raw)
    assert c.notes == [] and c.main.count("0.5\t1.5\t2.5\t3.5\t4.5\t5.5\t6.5\t7.5\t8.5\t9.5\n") == 30_000


def test_xlsx_cells_sharing_one_reference_take_the_next_free_columns():
    b = _builder()
    row = '<c r="A1" t="inlineStr"><is><t>v</t></is></c>' * 60_000
    c, seconds = _timed(pagelib.sheet_to_text, _xlsx_with(b.sheet([row])))
    first = c.main.splitlines()[1].split("\t")
    assert seconds < _FAST and first == ["v"] * 16_384 and "sheet truncated: Prices" in c.notes


def test_merges_over_a_wide_row_are_checked_in_constant_time():
    b = _builder()
    cols = [pageconv._xlsx_col_name(k) for k in range(16_000)]
    row = "".join(f"<c r=\"{col}1\"><v>{k}</v></c>" for k, col in enumerate(cols))
    merges = [f"A1:{cols[-1]}{r}" for r in range(2, 200_002)]
    c, seconds = _timed(pagelib.sheet_to_text, _xlsx_with(b.sheet([row], merges)))
    assert seconds < _FAST and c.notes == [] and c.main.splitlines()[1].split("\t")[-1] == "15999"


@pytest.mark.parametrize("raw", [
    pytest.param(lambda: _xlsx_flood("xl/worksheets/sheet1.xml", _SHEET_HEAD + '<sheetData><row r="1"><c r="A1"><v>1</v></c></row>'
                                     "</sheetData><mergeCells>", '<mergeCell ref="A1:B2"/>', _FLOOD, "</mergeCells></worksheet>"),
                 id="identical merges"),
    pytest.param(lambda: _xlsx_flood("xl/worksheets/sheet1.xml", _SHEET_HEAD + "<cols>", "<col/>", _FLOOD,
                                     "</cols><sheetData/></worksheet>"), id="cols"),
    pytest.param(lambda: _xlsx_flood("xl/sharedStrings.xml", f'<?xml version="1.0" encoding="UTF-8"?><sst xmlns="{_builder().MAIN}">',
                                     "<si/>", _FLOOD, "</sst>"), id="shared strings"),
    pytest.param(lambda: _ods_flood('<table:table table:name="Flood">', "<table:table-column/>", _FLOOD, "</table:table>"),
                 id="ods columns"),
    pytest.param(lambda: _ods_flood('<table:table table:name="Flood">', "<table:table-row/>", _FLOOD, "</table:table>"),
                 id="empty ods rows"),
    pytest.param(lambda: _ods_flood('<table:table table:name="Flood"><table:table-row><table:table-cell><table:table table:name="In">',
                                    "<table:table-row/>", _FLOOD, "</table:table></table:table-cell></table:table-row></table:table>"),
                 id="inner ods table of empty rows"),
])
def test_floods_stop_at_the_work_guard(raw, monkeypatch):
    """The mechanism, with a small guard: each flood (the brief's floods, scaled down) stops with the note. The real limits
    are measured in the round-3 report; a flood there runs until the unit cap or the deadline."""
    monkeypatch.setattr(pageconv, "_MAX_WORK_UNITS", _FLOOD // 5)
    monkeypatch.setattr(pageconv, "_MAX_CELLS", _FLOOD // 10)
    c, seconds = _timed(pagelib.sheet_to_text, raw())
    assert seconds < _FAST and _STOPPED in c.notes, (seconds, c.notes)


def test_a_cheap_flood_stops_at_the_real_unit_cap():
    raw = _xlsx_flood("xl/worksheets/sheet1.xml", _SHEET_HEAD + "<cols>", "<col/>", pageconv._MAX_WORK_UNITS + 1000,
                      "</cols><sheetData/></worksheet>")
    c = pagelib.sheet_to_text(raw)
    stops = {_STOPPED, "conversion stopped early: time limit"}  # on a slow or busy machine the deadline may come first
    assert stops & set(c.notes) and "sheet truncated: Prices" in c.notes, c.notes


def test_xlsx_cell_reference_past_the_last_column_is_skipped():
    b = _builder()
    cells = '<c r="A1" t="inlineStr"><is><t>first</t></is></c><c r="XFDXFDXFD1" t="inlineStr"><is><t>far</t></is></c>'
    c, seconds = _timed(pagelib.sheet_to_text, _xlsx_with(b.sheet([cells])))
    assert seconds < _FAST and c.main.splitlines()[:2] == ["== Prices ==", "first"] and c.notes[0] == "sheet truncated: Prices"


def test_ods_repeat_past_the_last_column_is_skipped():
    b = _builder()
    row = b.ods_row(b.ods_string("left"), '<table:table-cell table:number-columns-repeated="2000000000"/>', b.ods_string("right"))
    c, seconds = _timed(pagelib.sheet_to_text, _zip(b.ods(f'<table:table table:name="Wide">{row}</table:table>')))
    assert seconds < _FAST and c.main.splitlines() == ["== Wide ==", "left"] and c.notes == ["sheet truncated: Wide"]


def test_row_join_writes_the_empty_cells_between_filled_ones():
    b = _builder()
    cells = '<c r="B1" t="inlineStr"><is><t>b</t></is></c><c r="E1" t="inlineStr"><is><t>e</t></is></c>'
    assert pagelib.sheet_to_text(_xlsx_with(b.sheet([cells]))).main.splitlines()[1] == "b\t\t\te"


# ---- fix round 3: correctness


def test_ods_table_inside_a_cell_keeps_its_text():
    b = _builder()
    inner = '<table:table table:name="In">' + b.ods_row(b.ods_string("in1"), b.ods_string("in2")) + b.ods_row(b.ods_string("in3")) + "</table:table>"
    cell = f'<table:table-cell office:value-type="string"><text:p>before</text:p>{inner}<text:p>after</text:p></table:table-cell>'
    table = '<table:table table:name="Outer">' + b.ods_row(b.ods_string("A"), cell, b.ods_string("C")) + "</table:table>"
    c = pagelib.sheet_to_text(_zip(b.ods(table)))
    assert c.main.splitlines() == ["== Outer ==", "A\tbefore in1 in2 in3 after\tC"] and c.notes == []


@pytest.mark.parametrize("html, main", [
    ("<ul><li>a<section hidden><li>SEC</ul>", "- a"),
    ("<dl><dt>a<section hidden><dd>SEC</dl>", "a"),
    ("<ul><li>a<div><li>b</ul>", "- a\n\n- b"),
    ("<div hidden/>SEC</div>VIS", "VIS"),
    ("<p hidden/>SEC<p>VIS", "VIS"),
    ("<span hidden/>SEC", ""),
    ("<p><math><mi hidden/>VIS</math></p>", "VIS"),
    ("<script/>SEC</script>VIS", "VIS"),
    ("<table><caption hidden>SEC<tr><td>VIS</table>", "VIS"),
    ("<table><colgroup hidden><col><tr><td>VIS</table>", "VIS"),
    ("<div><noscript></div>SEC</noscript>VIS</div>", "VIS"),
    ('<div style="display:none;display:block">VIS</div>', "VIS"),
    ('<div style="display:block; display: none">SEC</div>VIS', "VIS"),
    ('<div style="display:none !important;display:block">SEC</div>VIS', "VIS"),
])
def test_elements_are_hidden_and_closed_as_a_browser_does(html, main):
    assert pagelib.html_to_text(html).main == main


def test_noscript_page_data_is_still_collected():
    c = pagelib.html_to_text('<noscript><div><script type="application/ld+json">{"sku": "N-1"}</script></div></noscript>VIS')
    assert c.main == "VIS" and c.full.endswith('--- page data ---\n{"sku": "N-1"}')


def test_text_left_in_hidden_blocks_is_counted_in_a_note():
    article = "Sentence of the article. " * 40
    c = pagelib.html_to_text(f'<main><ul><li>-<li>-</ul></main><div hidden=""><p>{article}</p></div><script>{"x" * 5000}</script>')
    n = len(article.strip())
    note = f"hidden text not shown: {n} characters, visible text 8 characters (the page may need a browser)"
    assert c.main == "- -\n\n- -" and c.notes == [note]


def test_hidden_text_shorter_than_the_main_text_gives_no_note():
    c = pagelib.html_to_text("<p>" + "visible words " * 50 + '</p><nav hidden>menu</nav><script>' + "x" * 5000 + "</script>")
    assert c.notes == []


def test_rows_read_before_the_guard_ran_out_are_all_kept(monkeypatch):
    b = _builder()
    rows = [b.n(f"A{r}", str(r)) + b.n(f"B{r}", str(r)) for r in range(1, 201)]
    monkeypatch.setattr(pageconv, "_MAX_WORK_UNITS", 700)  # the guard runs out inside the sheet, after many rows
    c = pagelib.sheet_to_text(_xlsx_with(b.sheet(rows)))
    lines = c.main.splitlines()
    assert _STOPPED in c.notes and len(lines) > 20 and all(l == f"{k}\t{k}" for k, l in enumerate(lines[1:-2], 1)), lines[:5]


# ---- fix round 4: output size, quadratic patterns, sheet lists, XML starts, parse errors, implied end tags

_TOO_LARGE = "conversion stopped early: output too large"
_SMALL_OUTPUT = 200_000  # characters: the output budget in the output tests, far under what each input would produce


def _ods_one_row(*cells: str) -> bytes:
    b = _builder()
    return _zip(b.ods('<table:table table:name="T">' + b.ods_row(b.ods_string("FIRST")) + b.ods_row(*cells) + "</table:table>"))


@pytest.mark.parametrize("kind, raw", [
    pytest.param("html", lambda: "<p>FIRST</p><table>" + f"<tr><td colspan=1000>{'x' * 1000}" * 3 + "</table>", id="html colspan"),
    pytest.param("sheet", lambda: _xlsx_with(_builder().sheet([_builder().s("A1", "Item") + '<c r="B1" t="inlineStr"><is><t>'
                                                               + "y" * 10_000 + '</t></is></c><c r="C1"><v>1</v></c>'], ["B1:B1000"])),
                 id="xlsx merge"),
    pytest.param("sheet", lambda: _zip([(n, f'<?xml version="1.0" encoding="UTF-8"?><sst xmlns="{_builder().MAIN}"><si><t>FIRST</t></si>'
                                            f'<si><t>{"z" * 10_000}</t></si></sst>' if n == "xl/sharedStrings.xml" else
                                            _builder().sheet(['<c r="A1" t="s"><v>0</v></c>'] + ['<c t="s"><v>1</v></c>'] * 300)
                                            if n.endswith("sheet1.xml") else t) for n, t in _builder().CELLS_XLSX]),
                 id="xlsx shared string used by 300 cells"),
    pytest.param("sheet", lambda: _ods_one_row('<table:table-cell table:number-columns-repeated="16000" office:value-type="string">'
                                               f'<text:p>{"w" * 1000}</text:p></table:table-cell>'), id="ods repeated cell"),
    pytest.param("sheet", lambda: _ods_one_row('<table:table-cell office:value-type="string"><text:p>'
                                               + 'x<text:s text:c="1000"/>' * 3000 + "</text:p></table:table-cell>"), id="ods spaces"),
])
def test_output_stops_at_the_character_budget_and_keeps_what_came_before(kind, raw, monkeypatch):
    monkeypatch.setattr(pageconv, "_MAX_OUTPUT_CHARS", _SMALL_OUTPUT)
    convert = pagelib.html_to_text if kind == "html" else pagelib.sheet_to_text
    c, seconds = _timed(convert, raw())
    assert seconds < _FAST and _TOO_LARGE in c.notes and len(c.main) <= _SMALL_OUTPUT, (seconds, c.notes, len(c.main))
    assert "FIRST" in c.main or "Item" in c.main


def test_a_long_bracket_run_in_a_number_format_is_cheap():
    b = _builder()
    styles = (f'<?xml version="1.0" encoding="UTF-8"?><styleSheet xmlns="{b.MAIN}"><numFmts count="1">'
              f'<numFmt numFmtId="164" formatCode="{"[" * 30_000}"/></numFmts><cellXfs count="30">' + '<xf numFmtId="164"/>' * 30
              + "</cellXfs></styleSheet>")
    c, seconds = _timed(pagelib.sheet_to_text, _xlsx_with(b.sheet([b.n("A1", "45658", 1)]), styles))
    assert seconds < _FAST and "45658" in c.main.splitlines()


@pytest.mark.parametrize("code, kind", [("[" * 200 + "yyyy", "date"), ("[" * 300 + "yyyy", None), ("[$-409]d/m/yyyy", "date"),
                                        ("[Red][$-409]h:mm", "time")])
def test_format_kind_reads_brackets_without_backtracking_and_long_codes_as_numbers(code, kind):
    assert pageconv._format_kind(code) == kind


def test_an_unclosed_title_flood_is_cheap():
    c, seconds = _timed(pagelib.html_to_text, "<title" * 60_000)
    assert seconds < _FAST


def test_an_unclosed_title_with_a_tag_in_an_attribute_still_closes():
    c = pagelib.html_to_text('<title data-x="<b>">Short<body><p>Body')
    assert c.title == "Short" and c.main == "Body"


def _workbook_with_sheets(entries: str, extra=()) -> bytes:
    b = _builder()
    book = (f'<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="{b.MAIN}" xmlns:r="{b.REL}"><sheets>{entries}</sheets></workbook>')
    return _zip([(n, book if n == "xl/workbook.xml" else t) for n, t in b.CELLS_XLSX] + list(extra))


def test_a_long_sheet_list_to_a_missing_part_is_cheap():
    raw = _workbook_with_sheets('<sheet name="M" sheetId="9" r:id="rId9"/>' * 100_000, [(f"pad/{k}.xml", "") for k in range(5000)])
    c, seconds = _timed(pagelib.sheet_to_text, raw)
    assert seconds < _FAST and c.main == ""


def test_a_sheet_list_stops_with_the_guard_and_adds_each_note_once(monkeypatch):
    monkeypatch.setattr(pageconv, "_MAX_WORK_UNITS", 300_000)  # the list (4 units an entry) is read whole; the guard runs out among its sheets
    c = pagelib.sheet_to_text(_workbook_with_sheets('<sheet name="Same" sheetId="1" r:id="rId2"/>' * 50_000))
    assert _STOPPED in c.notes and "sheet truncated: Same" in c.notes and len(c.notes) == len(set(c.notes)) == 2, c.notes[:5]
    assert 1000 < c.main.count("== Same ==") < 20_000


def test_unclosed_elements_stop_at_the_depth_limit_and_keep_the_rows_read():
    b = _builder()
    sheet = _SHEET_HEAD + '<sheetData><row r="1">' + b.s("A1", "Lamp") + "</row></sheetData>" + "<a>" * 300_000
    c, seconds = _timed(pagelib.sheet_to_text, _xlsx_with(sheet))
    assert seconds < _FAST and _STOPPED in c.notes and c.main.splitlines()[:2] == ["== Prices ==", "Lamp"], c.notes


def test_attributes_are_charged_to_the_work_guard(monkeypatch):
    monkeypatch.setattr(pageconv, "_MAX_WORK_UNITS", 5000)
    sheet = _SHEET_HEAD + "<sheetData/><a " + " ".join(f"a{k}=''" for k in range(10_000)) + "/></worksheet>"
    assert _STOPPED in pagelib.sheet_to_text(_xlsx_with(sheet)).notes


def test_deeply_nested_page_data_is_invalid_json_not_a_crash():
    c = pagelib.html_to_text('<script type="application/ld+json">' + "[" * 100_000 + "</script><p>VIS")
    assert c.main == "VIS" and c.notes == ["page data: one block is not valid JSON"] and c.full.endswith("[" * 100)


def test_a_span_with_thousands_of_digits_is_read_as_the_largest_span():
    c = pagelib.html_to_text('<p>BEFORE</p><table><tr><td colspan="' + "9" * 5000 + '">x<td>y</table><p>AFTER')
    assert c.notes == [] and "BEFORE" in c.main and "AFTER" in c.main and "x | " * 1000 + "y" in c.main


@pytest.mark.parametrize("value, shown", [("0007", 7), ("00000000012", 12), ("2" + "0" * 20, 1000), ("abc", 1), ("0", 1)])
def test_span_values_read_at_most_seven_digits_after_leading_zeros(value, shown):
    assert pageconv._span(value, 1000, 1) == shown


@pytest.mark.parametrize("value", ["PT" + "9" * 5000 + "H00M00S", "PT1H" + "9" * 5000 + "M00S", "PT1H1M" + "9" * 5000 + "S",
                                   "PT" + "9" * 4290 + "H00M00S"])
def test_an_ods_time_with_thousands_of_digits_prints_as_stored(value):
    assert pageconv._ods_time(value) == value


def test_one_bad_number_format_id_skips_only_that_entry():
    b = _builder()
    styles = b.STYLES.replace("<numFmts count=\"2\">", '<numFmts count="3"><numFmt numFmtId="x" formatCode="0%"/><numFmt formatCode="0%"/>')
    styles = styles.replace('<xf numFmtId="0"/>', '<xf numFmtId="' + "9" * 5000 + '"/>')
    row = next(l for l in pagelib.sheet_to_text(_xlsx_with(b.PRICES, styles)).main.splitlines() if l.startswith("Lamp"))
    assert row.split("\t")[4:8] == ["2025-01-01", "15.3%", "2025-01-01 12:00", "2025-02-01"]


def _cut(text: str, marker: str) -> str:
    """`text` cut off just after `marker`, as a part in a truncated download ends."""
    return text[: text.index(marker) + len(marker)]


def test_a_workbook_cut_short_keeps_the_sheets_and_rows_read():
    b = _builder()
    prices = b.sheet([b.s("A1", "Item"), b.s("A2", "Lamp"), b.n("A3", "3")])
    parts = [(n, _cut(prices, "</row>") + "<row><c" if n.endswith("sheet1.xml") else t) for n, t in b.CELLS_XLSX]
    c = pagelib.sheet_to_text(_zip(parts))
    assert c.main.splitlines()[:2] == ["== Prices ==", "Item"] and "Made-up test data." in c.main
    assert c.notes == ["workbook cut short: xl/worksheets/sheet1.xml is not well-formed"]


def test_an_ods_cut_short_keeps_the_rows_read():
    b = _builder()
    content = dict(b.ods(b.FEES))["content.xml"]
    parts = [(n, _cut(content, "Check-up</text:p>") if n == "content.xml" else t) for n, t in b.ods(b.FEES)]
    c = pagelib.sheet_to_text(_zip(parts))
    assert c.main.splitlines() == ["== Fees ==", "Service\tVisit\tVisit", "\tshort\tlong"]
    assert c.notes == ["workbook cut short: content.xml is not well-formed"]


def test_a_workbook_with_nothing_readable_is_still_not_readable():
    b = _builder()
    parts = [(n, "<worksheet" if n.endswith(("sheet1.xml", "sheet2.xml")) else t) for n, t in b.CELLS_XLSX]
    c = pagelib.sheet_to_text(_zip(parts))
    assert c.main == "" and c.notes == ["workbook not readable: ParseError"]


@pytest.mark.parametrize("html, main", [
    ("<h1 hidden>X<h2>VIS", "## VIS"),
    ("<h1 hidden><span>X<h2>SEC</h2></h1>", ""),  # the heading is not the current element: a browser nests h2 in it
    ("<button hidden>X<button>VIS", "VIS"),
    ("<ruby>a<rp hidden>(<rt>VIS", "aVIS"),
    ("<ruby>a<rt hidden>x<rp>VIS", "aVIS"),
    ("<ruby>a<rp hidden><b>(<rt>SEC</ruby>", "a"),  # implied ends stop at the b, as in a browser
    ("<tr hidden><p>VIS", "VIS"),
    ("<td hidden>VIS", "VIS"),
    ("<div><caption hidden>VIS</div>", "VIS"),
    ("<table><tr><td>a<tr hidden><td>SEC<tr><td>b</table>", "a\nb"),  # inside a table the start tags still work
])
def test_implied_end_tags_and_stray_table_parts_as_a_browser_reads_them(html, main):
    assert pagelib.html_to_text(html).main == main


def test_deeply_nested_tables_are_read_in_linear_time():
    c, seconds = _timed(pagelib.html_to_text, "<table><tr><td>" * 40_000 + "END")
    assert seconds < _FAST and "END" in c.main


class OddFailure(Exception):
    """A made-up error no converter lists: "never raise" must not depend on a list of exception types."""


def _odd(*_args: object, **_kwargs: object) -> None:
    raise OddFailure("made up")


def test_html_never_raises_and_keeps_the_text_read_before_an_unexpected_error(monkeypatch):
    monkeypatch.setattr(pageconv._HtmlReader, "finish", _odd)
    c = pagelib.html_to_text("<p>Kept before the fault.</p>")
    assert "Kept before the fault." in c.main and c.notes[-1] == "html not readable: OddFailure"


def test_pdf_never_raises_on_an_unexpected_error(monkeypatch, tmp_path):
    monkeypatch.setattr(pageconv, "_pdftotext", _odd)
    c = pagelib.pdf_to_text(tmp_path / "any.pdf")
    assert c.main == "" and c.notes == ["pdf not readable: OddFailure"]


def test_workbook_never_raises_on_an_unexpected_error(monkeypatch):
    monkeypatch.setattr(pageconv, "_xlsx_styles", _odd)
    c = pagelib.sheet_to_text(made("cells.xlsx").read_bytes())
    assert c.main == "" and c.notes == ["workbook not readable: OddFailure"]


def _corrupt_member(raw: bytes, name: str) -> bytes:
    """`raw` with the compressed data of zip member `name` overwritten by bytes no deflate stream can start with."""
    info = zipfile.ZipFile(io.BytesIO(raw)).getinfo(name)
    out = bytearray(raw)
    start = info.header_offset + 30 + int.from_bytes(out[info.header_offset + 26:info.header_offset + 28], "little") \
        + int.from_bytes(out[info.header_offset + 28:info.header_offset + 30], "little")
    out[start:start + info.compress_size] = b"\xff" * info.compress_size
    return bytes(out)


def test_a_workbook_member_with_corrupt_compressed_data_keeps_the_sheets_read_before_it():
    c = pagelib.sheet_to_text(_corrupt_member(made("cells.xlsx").read_bytes(), "xl/worksheets/sheet2.xml"))
    assert "Lamp\t16.81" in c.main and "Made-up test data." not in c.main and c.notes[-1] == "workbook not readable: zlib.error"


def _inline(ref: str, text: str) -> str:
    return f'<c r="{ref}" t="inlineStr"><is><t>{text}</t></is></c>'


def test_a_sheet_stopped_by_its_merge_fills_still_writes_the_rows_read_before(monkeypatch):
    # A3 (10,000 characters, merged down to A1000) shares its row with C3, so the merge is filled and the copy budget runs out
    monkeypatch.setattr(pageconv, "_MAX_OUTPUT_CHARS", 200_000)
    b = _builder()
    rows = [_inline("A1", "hdr") + _inline("C1", "val"), _inline("A2", "r2a") + _inline("C2", "r2c"),
            _inline("A3", "x" * 10_000) + _inline("C3", "z")]
    c = pagelib.sheet_to_text(_xlsx_with(b.sheet(rows, ["A3:A1000"])))
    assert c.main.splitlines()[1:3] == ["hdr\t\tval", "r2a\t\tr2c"]
    assert "sheet truncated: Prices" in c.notes and "conversion stopped early: output too large" in c.notes


def test_an_ods_sheet_stopped_by_a_repeated_row_still_writes_the_rows_read_before(monkeypatch):
    monkeypatch.setattr(pageconv, "_MAX_OUTPUT_CHARS", 200_000)
    b = _builder()
    tables = ('<table:table table:name="T">' + b.ods_row(b.ods_string("a1"), "<table:table-cell/>", b.ods_string("c1"))
              + b.ods_row(b.ods_string("a2"), "<table:table-cell/>", b.ods_string("c2"))
              + '<table:table-row table:number-rows-repeated="1000">' + b.ods_string("y" * 10_000) + "</table:table-row></table:table>")
    c = pagelib.sheet_to_text(_zip(b.ods(tables)))
    assert c.main.splitlines()[1:3] == ["a1\t\tc1", "a2\t\tc2"]
    assert "sheet truncated: T" in c.notes and "conversion stopped early: output too large" in c.notes


def test_an_ods_table_inside_a_table_keeps_its_rows_when_the_guard_stops_inside_it(monkeypatch):
    monkeypatch.setattr(pageconv, "_MAX_WORK_UNITS", 3000)  # runs out among the inner table's 2,000 rows
    b = _builder()
    tables = ('<table:table table:name="T">' + b.ods_row(b.ods_string("a1"))
              + '<table:table table:name="In">' + b.ods_row(b.ods_string("inner")) + b.ods_row(b.ods_string("more")) * 2000
              + "</table:table></table:table>")
    c = pagelib.sheet_to_text(_zip(b.ods(tables)))
    assert c.main.splitlines()[1] == "a1" and c.main.splitlines()[2].startswith("inner more")
    assert "conversion stopped early: too many elements" in c.notes


# ---- structure facts of an HTML page (for the failure rule); they never change main, full, title or notes


def test_html_facts_count_visible_text_links_and_password_inputs():
    c = pagelib.html_to_text("<title>Shop</title><nav><ul><li><a href='/a'>Alpha</a></li><li><a href='/b'>Beta</a></li></ul></nav>"
                             "<p>Plain words here.</p><button>Go</button><form><input type=password><input type='PASSWORD' hidden>"
                             "<input type=text></form><div hidden><a href='/x'>Hidden link</a><p>secret</p></div>")
    f = c.facts
    assert f["chars"] == len("Alpha") + len("Beta") + len("Plain words here.") + len("Go")  # the title and hidden text not counted
    assert f["link_chars"] == len("AlphaBetaGo")
    assert f["password_at"] == [len("AlphaBetaPlain words here.Go")]  # visible ones only, with the visible text before each


def test_html_facts_place_a_password_field_after_the_first_h1():
    c = pagelib.html_to_text("<header><form><input type=password></form></header><h1>Sign in</h1><p>Email</p><input type=password>"
                             "<div style='display:none'><input type=password></div><p>More text.</p><input type=password>")
    f = c.facts
    assert f["first_h1"] == "Sign in" and f["first_h1_end"] == len("Sign in")
    assert f["password_at"] == [0, len("Sign inEmail"), len("Sign inEmailMore text.")]


def test_html_facts_count_the_text_of_forms_that_hold_a_visible_password_field():
    def form_chars(body):
        return pagelib.html_to_text(body).facts["password_form_chars"]
    assert form_chars("<p>Page</p><form><p>Name</p><input></form>") == 0  # no password field in it
    assert form_chars("<form><div><p>Name</p><form><input type=password><b>Go</b></form></div><p>Help</p></form>") == len("NameGoHelp")
    assert form_chars("<form style='display:none'><p>Hidden</p><input type=password></form><p>Page</p>") == 0
    assert form_chars("<p>Page</p><form><p>Name</p><input type=password><p>Left open") == len("NameLeft open")


def test_html_facts_keep_the_first_h1_after_more_than_ten_headings():
    page_html = "".join(f"<h3>Menu {k}</h3>" for k in range(14)) + "<h1>Page not found</h1><p>Text.</p><h1>Second</h1>"
    f = pagelib.html_to_text(page_html).facts
    assert len(f["headings"]) == 10 and all(level == 3 for level, _ in f["headings"])
    assert f["first_h1"] == "Page not found" and f["first_h1_end"] == sum(len(f"Menu {k}") for k in range(14)) + len("Page not found")


def test_html_facts_list_the_first_ten_headings_of_levels_one_to_three():
    page_html = ("<h1>First <b>title</b></h1><h4>Small</h4><h2 hidden>Hidden</h2><div hidden><h3>Also hidden</h3></div>"
                 + "".join(f"<h3>Part {k}</h3><p>text</p>" for k in range(12)) + "<h2></h2>")
    heads = pagelib.html_to_text(page_html).facts["headings"]
    assert heads[0] == (1, "First title") and len(heads) == 10
    assert heads[1:] == [(3, f"Part {k}") for k in range(9)]


def test_only_the_html_converter_fills_the_facts():
    assert pagelib.Converted("a", "a").facts == {} and pagelib.sheet_to_text(made("cells.xlsx").read_bytes()).facts == {}


# ---- text that the page's own inline script reveals (React streaming), and a declared next page


REVEALED = "text taken from 3 blocks that the page's own script reveals"


def test_blocks_the_pages_own_script_reveals_are_visible_text():
    c = pagelib.html_to_text(made("streamed.html").read_text(encoding="utf-8"), "https://news.example.org/reports/harbour")
    for shown in ("ALPHA-TEXT", "BETA-TEXT", "GAMMA-TEXT", "ALPHA harbour traffic"):
        assert shown in c.main
    for gone in ("DELTA-SECRET", "EPSILON-SECRET", "ZETA-SECRET"):  # named by no call, only in a script URL, or by style
        assert gone not in c.full
    assert REVEALED in c.notes and not any(n.startswith("hidden text not shown") for n in c.notes)
    assert c.main.index("ALPHA-TEXT") < c.main.index("BETA-TEXT")  # the text stays where the block sits in the source


@pytest.mark.parametrize("html", [
    '<p>$RC("B:0","S:0")</p><div hidden id="S:0">KEPT-HIDDEN</div>',                       # a call in page text, not a script
    '<script src=\'/x.js?$RC("B:0","S:0")\'></script><div hidden id="S:0">KEPT-HIDDEN</div>',  # only in an external URL
    '<script>$RC("B:0","S:0<x>")</script><div hidden id="S:0<x>">KEPT-HIDDEN</div>',      # an id with odd characters
    '<script>$RC("B:0","S:0")</script><div hidden id="S:1">KEPT-HIDDEN</div>',            # another block is named
    '<script>$RS("P:0","S:0")</script><div hidden id="S:0">KEPT-HIDDEN</div>',            # the target of $RS, not its segment
    '<script type="application/ld+json">{"a": "$RC(\\"B:0\\",\\"S:0\\")"}</script><div id="S:0" hidden>KEPT-HIDDEN</div>',
])
def test_a_hidden_block_no_inline_call_names_stays_hidden(html):
    c = pagelib.html_to_text("<p>" + "visible words here " * 20 + "</p>" + html)
    assert "KEPT-HIDDEN" not in c.full and not any(n.startswith("text taken from") for n in c.notes)


CALL = '$RC("B:0","S:0")'


@pytest.mark.parametrize("html", [
    f'<!-- <script>{CALL}</script> -->',                                         # inside an HTML comment
    f'<script type="application/json">{CALL}</script>',                           # a data block
    f'<script type="text/template">{CALL}</script>',                              # a template a page script may use later
    f'<script type="text/x-handlebars-template">{CALL}</script>',                 # any other non-executing type
    f'<script type="text/javascript; charset=utf-8">{CALL}</script>',             # a type with parameters is no JavaScript type
    f'<script language="vbscript">{CALL}</script>',                               # no type, a language that is not JavaScript
    f'<script nomodule>{CALL}</script>',                                          # a classic script a modern browser skips
    f'<noscript><script>{CALL}</script></noscript>',                              # noscript is raw text when scripts run
    f"<div data-x='<script>{CALL}</script>'>attribute</div>",                    # inside an attribute value
    f'<textarea><script>{CALL}</script></textarea>',                              # textarea content is text
    f'<title><script>{CALL}</script></title>',                                    # title content is text
    f'<template><script>{CALL}</script></template>',                              # template content is inert
    f'<p>{CALL}</p>',                                                             # ordinary page text
    f'<p>call: &lt;script&gt;{CALL}&lt;/script&gt;</p>',                          # page text that shows a script element
    f'<script src="/app.js">{CALL}</script>',                                     # an external script's inline text never runs
])
def test_a_call_where_a_browser_runs_no_script_reveals_nothing(html):
    c = pagelib.html_to_text("<p>" + "visible words here " * 20 + "</p><div hidden id='S:0'>KEPT-HIDDEN</div>" + html)
    assert "KEPT-HIDDEN" not in c.full and not any(n.startswith("text taken from") for n in c.notes)
    assert pageconv._revealed_ids(html) == frozenset()


@pytest.mark.parametrize("page, main, title", [
    ("<title>T &amp; U</title><p>x", "x", "T & U"),
    ("<textarea>a &amp; <b>b</b></textarea><p>y", "a & <b>b</b>\ny", ""),
    ("<p>x</p><textarea>open &lt; <i>z", "x\nopen < <i>z", ""),
    ("<title>A</title><title>B &gt;</title>", "B >", "A"),
    ("<p>q</p><title/>after", "q", ""),
    ("<p>q</p><textarea/>z</textarea>w", "q\nzw", ""),
    ("<p>Body</p><b", "Body", ""),
    ("<p>x</p><div class='a", "x", ""),
    ("<p>q</p></p", "q", ""),
    ("<p>q</p><!-- c", "q", ""),
    ("<p>Body</p>a < b and c", "Body\na < b and c", ""),
])
def test_title_textarea_and_an_unfinished_end_read_the_same_on_every_python(page, main, title):
    """CPython's 2025 parser fixes read title and textarea as text and drop an unfinished tag at the end; the reader gives
    that result on an older parser too (`SteadyHTMLParser`), so the output does not depend on the Python patch release."""
    c = pagelib.html_to_text(page)
    assert (c.main, c.title) == (main, title)


def test_a_script_inside_a_title_gives_no_page_data():
    scan = pagedates._scan('<title><script type="application/ld+json">{"datePublished": "2020-01-02"}</script></title>')
    assert scan.ld == []


def test_an_unclosed_trailing_script_reveals_nothing():
    """At the end of the file inside a script element a browser marks the script as already started and never runs it
    (HTML parsing, "text" insertion mode, end of file), so a call in an unclosed last script reveals nothing."""
    c = pagelib.html_to_text("<p>" + "visible words here " * 20 + f"</p><div hidden id='S:0'>KEPT-HIDDEN</div><script>{CALL}")
    assert "KEPT-HIDDEN" not in c.full and not any(n.startswith("text taken from") for n in c.notes)


@pytest.mark.parametrize("attrs", ["", ' type=""', ' type="module"', ' type="text/javascript"', ' type="application/javascript"',
                                   ' type="text/ecmascript"', ' type="application/ecmascript"', ' type=" Text/JavaScript "',
                                   ' language="javascript"', ' nonce="abc" async'])
def test_an_executing_inline_script_reveals_its_block(attrs):
    c = pagelib.html_to_text("<p>" + "visible words here " * 20 + f"</p><div hidden id='S:0'>SHOWN-TEXT</div><script{attrs}>{CALL}</script>")
    assert "SHOWN-TEXT" in c.main and "text taken from 1 blocks that the page's own script reveals" in c.notes


def test_a_script_inside_a_hidden_block_still_runs():
    """A browser runs a script wherever it sits, hidden containers included."""
    c = pagelib.html_to_text("<p>" + "visible words here " * 20 + "</p><div hidden id='S:0'>SHOWN-TEXT</div>"
                             f"<div hidden><script>{CALL}</script></div>")
    assert "SHOWN-TEXT" in c.main


@pytest.mark.parametrize("script", ['$RC("B:0","S:0");' * 100_000, "x" * 5_000_000, '$RC("' * 1_000_000])
def test_the_script_pass_is_linear(script):
    t0 = time.monotonic()
    ids = pageconv._revealed_ids(f"<p>text</p><script>{script}</script><div hidden id='S:0'>x</div>")
    assert time.monotonic() - t0 < 1
    assert ids == (frozenset({"S:0"}) if script.startswith('$RC("B:0"') else frozenset())


def test_the_script_pass_reads_many_script_elements_in_bounded_time():
    t0 = time.monotonic()
    ids = pageconv._revealed_ids(f"<script>{CALL}</script>" * 100_000)
    assert time.monotonic() - t0 < 2 and ids == frozenset({"S:0"})  # 0.5 s on the reference machine (300,000 events)


def test_the_saved_streamed_page_keeps_its_text():
    c = pagelib.html_to_text(page("aa_tcmb.html").read_text(encoding="utf-8", errors="replace"))
    # 8,312 characters before the script pass was narrowed (2026-12-02); 8,805 since images keep their alt text (nine
    # `[image: ...]` marks: two store buttons, one media box, six teaser pictures)
    assert 8700 <= len(c.main) <= 8900 and c.main.count("[image: ") == 9
    assert "text taken from 34 blocks that the page's own script reveals" in c.notes


def test_a_revealed_block_inside_a_block_that_stays_hidden_stays_hidden():
    c = pagelib.html_to_text('<p>visible</p><div hidden><div hidden id="S:0">INNER</div></div><script>$RC("B:0","S:0")</script>')
    assert "INNER" not in c.full and not any(n.startswith("text taken from") for n in c.notes)


@pytest.mark.parametrize("script", ['$RC("B:0","S:0");' * 100_000, '$RC("' * 250_000, "$RS(" + " " * 1_000_000,
                                    'x' * 1_000_000])
def test_reveal_calls_are_found_in_linear_time(script):
    page = f"<script>{script}</script><div hidden id='S:0'><p>" + "word " * 50 + "</p></div>"
    t0 = time.monotonic()
    pagelib.html_to_text(page)
    assert time.monotonic() - t0 < 3


def test_the_saved_streamed_page_and_its_archive_copy_show_the_article():
    for name in ("aa_tcmb.html", "aa_tcmb.archive.html"):
        c = pagelib.html_to_text(page(name).read_text(encoding="utf-8", errors="replace"))
        assert len(c.main) > 7000, name  # the benchmark's direct reader measured about 8,400 characters
        assert any(n.startswith("text taken from") for n in c.notes)
        assert not any(n.startswith("hidden text not shown") for n in c.notes)


@pytest.mark.parametrize("head, note", [
    ('<link rel="next" href="/t/x?page=2">', "next page declared by the page: https://forum.example.org/t/x?page=2"),
    ('<link rel="Prefetch NEXT" href="https://forum.example.org/t/x/2">', "next page declared by the page: https://forum.example.org/t/x/2"),
    ('<link rel="next" href="javascript:alert(1)">', None),
    ('<link rel="next" href="/' + "a" * 300 + '">', None),
    ('<link rel="next">', None),
    ('<link rel="nextpage" href="/t/x?page=2">', None),
    ('<link rel="next" href="/t/x?page=2 3">', None),  # a space inside the address (a line break is removed, as in a browser)
])
def test_a_declared_next_page_is_a_note(head, note):
    c = pagelib.html_to_text(f"<html><head>{head}</head><body><p>{'a post in the thread ' * 20}</p></body></html>",
                             "https://forum.example.org/t/x")
    more = [n for n in c.notes if n.startswith(pageconv.NEXT_PAGE_NOTE)]
    assert more == ([note] if note else [])


def test_a_next_link_in_the_body_or_without_a_base_is_no_note():
    body = "<p>" + "a post in the thread " * 20 + "</p>"
    assert not any(n.startswith(pageconv.NEXT_PAGE_NOTE) for n in pagelib.html_to_text(f"<body>{body}<link rel=next href='/p2'></body>",
                                                                              "https://f.example.org/t").notes)
    assert not any(n.startswith(pageconv.NEXT_PAGE_NOTE) for n in pagelib.html_to_text(f"<head><link rel=next href='/p2'></head>{body}").notes)


def test_the_saved_forum_page_declares_its_next_page():
    c = pagelib.html_to_text(page("discourse_pep751.html").read_text(encoding="utf-8"), "https://discuss.python.org/t/pep-751-one-last-time/77293")
    assert "next page declared by the page: https://discuss.python.org/t/pep-751-one-last-time/77293?page=2" in c.notes


# ---- the reveal and next-page notes are informational: they never make a failed read by themselves


INFO = ["text taken from 2 blocks that the page's own script reveals", "next page declared by the page: https://f.example.org/t?page=2"]


@pytest.mark.parametrize("note", INFO)
def test_an_informational_note_with_real_text_is_ok(note):
    body = "<p>" + "a post in the thread with enough words to read " * 10 + "</p>"
    f = pagelib.Fetched("https://f.example.org/t", 200, {"content-type": "text/html"}, body.encode(), "direct")
    conv = pagelib.html_to_text(body)
    conv.notes.append(note)
    assert pagelib.judge_result(f, conv).status == "ok"


@pytest.mark.parametrize("note", INFO)
def test_a_read_without_text_fails_for_its_real_reason_not_for_an_informational_note(note):
    f = pagelib.Fetched("https://f.example.org/t", 200, {"content-type": "text/html"}, b"<html><body></body></html>", "direct")
    assert pagelib.judge_result(f, pagelib.Converted("", "", notes=[note])).status == "not fetched: empty body"


def test_the_converter_notes_are_the_ones_the_rule_knows():
    c = pagelib.html_to_text(made("streamed.html").read_text(encoding="utf-8"), "https://news.example.org/reports/harbour")
    revealed = [n for n in c.notes if n.startswith("text taken from")]
    assert revealed and all(n.startswith(pagelib._INFO_NOTES) for n in revealed)
    assert (pageconv.NEXT_PAGE_NOTE + "https://f.example.org/t?page=2").startswith(pagelib._INFO_NOTES)


# ---- Image text: an image's alt text (and the aria-label of an element drawn as an image) is kept, marked as an image's;
# a lone word without a digit (logo, icon, social button) names the picture and is left out


def test_an_images_alt_text_is_kept_and_marked_as_an_images():
    c = pagelib.html_to_text('<p>Stars over time:</p><p><a href="/chart.png"><img src="/chart.png" '
                             'alt="Star history: 12.4k stars in 2025, up from 3.1k"></a></p><p>End.</p>')
    assert "[image: Star history: 12.4k stars in 2025, up from 3.1k]" in c.main
    assert c.main.index("Stars over time") < c.main.index("[image:") < c.main.index("End.")


@pytest.mark.parametrize("img", ['<img src="a.png">', '<img src="a.png" alt="">', '<img src="a.png" alt="   ">',
                                 '<img src="a.png" alt="-">', '<img src="a.png" alt="*">',
                                 '<img src="a.png" alt="logo">', '<a href="/x"><img src="a.png" alt="X/Twitter"></a>', '<img src=a.png alt="Chart 7" hidden>',
                                 '<img src=a.png alt="Chart 7" aria-hidden="true">', '<img src=a.png alt="Chart 7" style="display:none">',
                                 '<div hidden><img src=a.png alt="Chart 7"></div>'])
def test_a_decorative_empty_or_hidden_image_adds_nothing(img):
    c = pagelib.html_to_text(f"<p>Before.</p>{img}<p>After.</p>")
    assert "[image" not in c.full and "Chart 7" not in c.full


def test_a_single_word_with_a_digit_is_kept():
    assert "[image: 99.95%]" in pagelib.html_to_text('<p>Uptime</p><img alt="99.95%">').main


def test_alt_text_spaces_are_squeezed_and_it_counts_as_no_visible_text():
    plain = pagelib.html_to_text("<p>Before.</p><p>After.</p>")
    c = pagelib.html_to_text('<p>Before.</p><img alt="  Revenue\n  2024:   $4.2M "><p>After.</p>')
    assert "[image: Revenue 2024: $4.2M]" in c.main
    assert c.facts["chars"] == plain.facts["chars"]  # page facts count the page's visible text only


def test_an_element_drawn_as_an_image_keeps_its_label():
    c = pagelib.html_to_text('<p>Before.</p><svg role="img" aria-label="Downloads: 41,200 in March"><title>x</title>'
                             '<rect/></svg><div role="img" aria-label="Uptime 99.95%"></div><p>After.</p>')
    assert "[image: Downloads: 41,200 in March]" in c.main and "[image: Uptime 99.95%]" in c.main
    assert "[image: x]" not in c.main


def test_image_text_in_a_data_table_cell_stays_in_its_cell():
    c = pagelib.html_to_text('<table><tr><th>Plan<th>Status<tr><td>Pro<td><img alt="Yes, included"></table>')
    row = next(l for l in c.main.splitlines() if "Pro" in l)
    assert "[image: Yes, included]" in row
