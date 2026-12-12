"""Builds the hand-made workbook fixtures in this folder: fees.ods, cells.ods and cells.xlsx (made-up data only).

Run `uv run python tests/fixtures/made/make_workbooks.py` from dev/v11 after changing it; the outputs are committed.
Zip entries get a fixed date, so a rebuild without changes gives the same bytes."""

import zipfile
from pathlib import Path

HERE = Path(__file__).parent
DATE = (2026, 1, 1, 0, 0, 0)


def write_zip(path: Path, parts: list[tuple[str, str]]) -> None:
    """Write `parts` (name, text) in order; a part named `mimetype` is stored uncompressed, as ODF requires."""
    with zipfile.ZipFile(path, "w") as z:
        for name, text in parts:
            info = zipfile.ZipInfo(name, DATE)
            info.compress_type = zipfile.ZIP_STORED if name == "mimetype" else zipfile.ZIP_DEFLATED
            z.writestr(info, text)


# ---- ODS

ODS_NS = ('xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
          'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
          'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"')
ODS_MANIFEST = ('<?xml version="1.0" encoding="UTF-8"?><manifest:manifest '
                'xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2">'
                '<manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.spreadsheet"/>'
                '<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/></manifest:manifest>')


def ods_string(text: str) -> str:
    return f'<table:table-cell office:value-type="string"><text:p>{text}</text:p></table:table-cell>'


def ods_number(value: str) -> str:
    return f'<table:table-cell office:value-type="float" office:value="{value}"><text:p>{value}</text:p></table:table-cell>'


def ods_row(*cells: str) -> str:
    return "<table:table-row>" + "".join(cells) + "</table:table-row>"


def ods(tables: str) -> list[tuple[str, str]]:
    content = (f'<?xml version="1.0" encoding="UTF-8"?><office:document-content {ODS_NS} office:version="1.2">'
               f"<office:body><office:spreadsheet>{tables}</office:spreadsheet></office:body></office:document-content>")
    return [("mimetype", "application/vnd.oasis.opendocument.spreadsheet"), ("META-INF/manifest.xml", ODS_MANIFEST),
            ("content.xml", content)]


FEES = ('<table:table table:name="Fees">'
        + ods_row(ods_string("Service"), '<table:table-cell table:number-columns-spanned="2" office:value-type="string">'
                  "<text:p>Visit</text:p></table:table-cell><table:covered-table-cell/>")
        + ods_row(ods_string(""), ods_string("short"), ods_string("long"))
        + ods_row(ods_string("Check-up"), ods_number("135"), ods_number("506"))
        + ods_row(ods_string("Repair"), ods_number("72.5"), ods_number("199.99"))
        + '<table:table-row table:number-rows-repeated="1048570"><table:table-cell table:number-columns-repeated="1024"/>'
        "</table:table-row></table:table>"
        '<table:table table:name="Notes">' + ods_row(ods_string("Prices are made up for a test.")) + "</table:table>")

CELLS_ODS = ('<table:table table:name="Cells">'
             + ods_row(ods_string("2025<text:line-break/>2026"), ods_string('a<text:s text:c="3"/>b'), ods_string("x<text:tab/>y"))
             + ods_row('<table:table-cell office:value-type="date" office:date-value="2025-03-04"><text:p>04/03/25</text:p></table:table-cell>',
                       '<table:table-cell office:value-type="date" office:date-value="2025-03-04T09:30:00"><text:p>4 Mar</text:p></table:table-cell>',
                       '<table:table-cell office:value-type="percentage" office:value="0.25"><text:p>25.00 %</text:p></table:table-cell>',
                       '<table:table-cell office:value-type="time" office:time-value="PT18H05M00S"><text:p>6 PM</text:p></table:table-cell>',
                       ods_number("1234567890123456"))
             + "</table:table>")

# ---- XLSX

XLSX_STRINGS = ["Item", "Price", "Code", "Since", "Share", "Checked", "Opened", "Big", "At", "2025", "2026", "Lamp",
                "Made-up test data."]


def s(ref: str, text: str) -> str:
    return f'<c r="{ref}" t="s"><v>{XLSX_STRINGS.index(text)}</v></c>'


def n(ref: str, value: str, style: int = 0) -> str:
    return f'<c r="{ref}"{f" s={chr(34)}{style}{chr(34)}" if style else ""}><v>{value}</v></c>'


MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"


def sheet(rows: list[str], merges: list[str] = ()) -> str:
    body = "".join(f'<row r="{i}">{r}</row>' for i, r in enumerate(rows, 1))
    merge = (f'<mergeCells count="{len(merges)}">' + "".join(f'<mergeCell ref="{m}"/>' for m in merges) + "</mergeCells>") if merges else ""
    return f'<?xml version="1.0" encoding="UTF-8"?><worksheet xmlns="{MAIN}"><sheetData>{body}</sheetData>{merge}</worksheet>'


PRICES = sheet([s("A1", "Item") + s("B1", "Price") + s("D1", "Code") + s("E1", "Since") + s("F1", "Share") + s("G1", "Checked")
                + s("H1", "Opened") + s("I1", "Big") + s("J1", "At"),
                s("B2", "2025") + s("C2", "2026"),
                s("A3", "Lamp") + n("B3", "16.809999999999999") + n("C3", "30.31") + n("D3", "1234567890123456")
                + n("E3", "45658", 1) + n("F3", "0.153", 2) + n("G3", "45658.5", 3) + n("H3", "45689", 4)
                + n("I3", "12345678901234567") + n("J3", "0.75", 5)],
               ["B1:C1"])
NOTES = sheet([s("A1", "Made-up test data.")])
STYLES = (f'<?xml version="1.0" encoding="UTF-8"?><styleSheet xmlns="{MAIN}">'
          '<numFmts count="2"><numFmt numFmtId="164" formatCode="yyyy-mm-dd hh:mm"/><numFmt numFmtId="165" formatCode="dd/mm/yyyy"/></numFmts>'
          '<cellXfs count="6"><xf numFmtId="0"/><xf numFmtId="14"/><xf numFmtId="10"/><xf numFmtId="164"/><xf numFmtId="165"/>'
          '<xf numFmtId="20"/></cellXfs></styleSheet>')
CELLS_XLSX = [
    ("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
     '<Default Extension="xml" ContentType="application/xml"/></Types>'),
    ("_rels/.rels", f'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="{PKG}">'
     f'<Relationship Id="rId1" Type="{REL}/officeDocument" Target="xl/workbook.xml"/></Relationships>'),
    ("xl/workbook.xml", f'<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="{MAIN}" xmlns:r="{REL}"><sheets>'
     '<sheet name="Prices" sheetId="1" r:id="rId1"/><sheet name="Notes" sheetId="2" r:id="rId2"/></sheets></workbook>'),
    ("xl/_rels/workbook.xml.rels", f'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="{PKG}">'
     f'<Relationship Id="rId1" Type="{REL}/worksheet" Target="worksheets/sheet1.xml"/>'
     f'<Relationship Id="rId2" Type="{REL}/worksheet" Target="worksheets/sheet2.xml"/></Relationships>'),
    ("xl/sharedStrings.xml", f'<?xml version="1.0" encoding="UTF-8"?><sst xmlns="{MAIN}">'
     + "".join(f"<si><t>{t}</t></si>" for t in XLSX_STRINGS) + "</sst>"),
    ("xl/styles.xml", STYLES),
    ("xl/worksheets/sheet1.xml", PRICES),
    ("xl/worksheets/sheet2.xml", NOTES),
]

if __name__ == "__main__":
    write_zip(HERE / "fees.ods", ods(FEES))
    write_zip(HERE / "cells.ods", ods(CELLS_ODS))
    write_zip(HERE / "cells.xlsx", CELLS_XLSX)
