"""Page converters of the reader: turn a fetched page (HTML, PDF, spreadsheet) into text a model can read.

The public names are re-exported by `pagelib`, the reader's library, so callers use `pagelib.<name>`; this module keeps
the converters and their work guard apart from the route and failure logic.

Standard library only. Text from a page is data: nothing in it is executed or followed. A missing external program gives
a result with a note ("<program> not installed"), never an exception.

Sections:
  - Result type      `Converted`, shared text helpers, the work guard and the expansion budget
  - HTML             `html_to_text`: table rows on one line, links and JSON-LD page data moved to marked sections
  - PDF              `pdf_to_text`: `pdftotext -layout`, plus a reading-order copy for two-column pages
  - Spreadsheets     `sheet_to_text`: .xlsx and .ods through zip + a streaming XML reader
"""

from __future__ import annotations

import html
import io
import math
import json
import posixpath
import re
import subprocess
import time
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable, NamedTuple
from xml.parsers import expat

# ---- Result type


@dataclass
class Converted:
    """One converted page. `main` is for reading; `full` adds the marked sections (links, page data, reading order).
    `facts` describe the page's structure for the failure rule (only `html_to_text` fills them; see `_HtmlReader.facts`)."""

    main: str
    full: str
    title: str = ""
    notes: list[str] = field(default_factory=list)
    facts: dict[str, object] = field(default_factory=dict)


# Zero-width characters, bidi marks and the soft hyphen: invisible on screen, but they split words and numbers in text.
_INVISIBLE = re.compile("[\u00ad\u061c\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff]")


def _tidy_text(text: str) -> str:
    """Remove invisible characters, squeeze spaces on each line, strip lines, and collapse runs of blank lines to one."""
    text = _INVISIBLE.sub("", text)
    lines = (re.sub(r"[ \t\u00a0\r\f\v]+", " ", line).strip() for line in text.split("\n"))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _join_sections(main: str, sections: list[tuple[str, list[str]]]) -> str:
    """`main`, then each non-empty section under a `--- <name> ---` line."""
    parts = [main] + [f"--- {name} ---\n" + "\n".join(lines) for name, lines in sections if lines]
    return "\n\n".join(parts)


def _error_name(e: BaseException) -> str:
    """The class name of `e` for a note; a bare `error` (zlib, binascii) gets its module so the note says which."""
    name = type(e).__name__
    return f"{type(e).__module__}.{name}" if name == "error" else name


def _salvage(text_of: Callable[[], str], notes: list[str], note: str) -> Converted:
    """The last-resort result of a converter that met an error it does not expect: the text read so far (from
    `text_of`, empty when that fails too), the notes gathered so far and `note`. A converter never raises."""
    try:
        text = text_of()
    except Exception:
        text = ""
    return Converted(main=text, full=text, notes=[*notes, note])


# One conversion call may do this much work. A unit is one parser event (an HTML start tag, end tag or text node; an XML
# element start in a workbook part, plus one per attribute) or one cell a converter adds beyond those it reads (span copies,
# repeats, merges). Measured on the reference machine: the largest saved page takes 61,000 units in 0.2 s; a 1,000,000-cell
# sheet takes 2.1 million units (numbers, no attributes) to 5.8 million (Excel-like cells with r, s and t attributes and
# shared strings) in 5-8 s. The unit limit leaves 3x or more.
_MAX_WORK_UNITS = 18_000_000
_MAX_SECONDS = 18.0  # wall-clock limit of one conversion call
_CLOCK_EVERY = 4096  # units between two looks at the clock
# Characters one conversion call may copy, and as many it may produce, in bulk: a small file can name one long text many
# times. Copies are span copies, merge fills, shared-string uses and ODS repeats and spaces; produced text is table rows and
# sheet lines. The two are counted apart, so rows read before the copies ran out are still written. A 1,000,000-cell sheet
# of ordinary cells copies up to 11 million and produces up to 14.3 million characters; the largest saved page under 0.1
# million. The limit leaves 5x or more.
_MAX_OUTPUT_CHARS = 80_000_000
_MAX_XML_DEPTH = 256  # elements open at once in one workbook part; real parts nest under 10


class _Stop(Exception):
    """Raised inside a parser callback to stop reading: the work guard ran out, or a sheet used up its cell budget."""


class _Work:
    """The work guard of one conversion call: a unit counter, a wall-clock deadline and an output budget in characters,
    shared by everything in the call.

    Every parser event and every produced cell takes units, and text copied or produced in bulk takes characters; when any
    limit is reached, `stopped` holds the reason and every later unit request is refused, so the caller stops reading and
    keeps what it produced. Produced text has its own budget, so what was read before a stop can still be written."""

    def __init__(self) -> None:
        self.left = _MAX_WORK_UNITS
        self.deadline = time.monotonic() + _MAX_SECONDS
        self.until_clock = _CLOCK_EVERY
        self.copies_left = _MAX_OUTPUT_CHARS
        self.chars_left = _MAX_OUTPUT_CHARS
        self.stopped = ""  # "too many elements", "time limit" or "output too large" once the guard ran out

    def take(self, n: int = 1) -> int:
        """Grant up to `n` units; returns how many were granted (fewer than `n` only when the guard ran out)."""
        if self.stopped:
            return 0
        if n > self.left:
            granted, self.left, self.stopped = self.left, 0, "too many elements"
            return granted
        self.left -= n
        self.until_clock -= n
        if self.until_clock <= 0:
            self.until_clock = _CLOCK_EVERY
            if time.monotonic() > self.deadline:
                self.stopped = "time limit"
                return 0
        return n

    def copy(self, n: int) -> bool:
        """Pay for `n` characters of text copied from elsewhere in the file; False (and the guard stops) when the copy
        budget cannot."""
        if n > self.copies_left:
            self.stopped = self.stopped or "output too large"
            return False
        self.copies_left -= n
        return True

    def write(self, n: int) -> bool:
        """Pay for `n` characters of produced text (a table row, a sheet line); False (and the guard stops) when the output
        budget cannot. It is asked even after another stop, so rows read before the stop are written while it lasts."""
        if n > self.chars_left:
            self.stopped = self.stopped or "output too large"
            return False
        self.chars_left -= n
        return True

    def notes(self) -> list[str]:
        return [f"conversion stopped early: {self.stopped}"] if self.stopped else []


class _Notes(list):
    """The notes of one conversion. `add` is the one way notes are added: a note that is already there is not added again,
    so a loop that runs on after a stop cannot repeat it."""

    def __init__(self) -> None:
        super().__init__()
        self.seen: set[str] = set()

    def add(self, note: str) -> None:
        if note not in self.seen:
            self.seen.add(note)
            self.append(note)


class _Budget:
    """How many cells a converter may add when one source item stands for many (spans, repeats, merges, empty rows).

    A tiny file can declare a huge expansion (a cell repeated over a whole sheet); the budget keeps the output small and
    ends with its own note ("table spans truncated", "sheet truncated: <name>"). Every unit is also charged to the work
    guard."""

    def __init__(self, left: int, work: _Work) -> None:
        self.left = left
        self.work = work
        self.hit = False  # set when the budget itself refused a request; the caller turns it into a note

    def take(self, n: int = 1) -> int:
        """Grant up to `n` units; returns how many were granted."""
        granted = self.work.take(min(n, self.left))
        self.left -= granted
        if granted < n and not self.work.stopped:
            self.hit = True
        return granted


# ---- HTML

_SKIP = {"script", "style", "noscript", "template", "svg", "iframe", "canvas", "object"}
_BLOCK = {"p", "div", "section", "article", "main", "header", "footer", "nav", "aside", "form", "fieldset", "ul", "ol", "dl",
          "dt", "dd", "li", "blockquote", "figure", "figcaption", "details", "summary", "h1", "h2", "h3", "h4", "h5", "h6",
          "hr", "address", "caption", "center", "label", "legend", "option", "select", "button", "pre", "br"}
_VOID = {"br", "img", "hr", "input", "meta", "link", "area", "base", "col", "embed", "source", "track", "wbr", "param"}
_FOREIGN = {"svg", "math"}  # inside these, `<x/>` closes the element; elsewhere the `/` is ignored

# Structure facts for the failure rule.
_FACT_HEADINGS = 10  # headings kept in the facts (levels 1 to 3, in page order); the first h1 is kept apart, wherever it is
_FACT_PASSWORDS = 10  # GUESS: visible password fields whose place is kept (a login page has one or two)
_LINKISH = ("a", "button", "nav")  # text inside these counts as link text

# The open-element stack follows a small part of the HTML parsing standard, enough to know where a hidden element ends:
# - A start tag first closes the elements it ends implicitly (`_IMPLIED`): the search for such an element runs from the
#   top of the stack down and stops at a scope boundary, so a `li` closes only a `li` of the same list.
# - An end tag closes the nearest matching element within its scope, with everything opened inside it. An end tag with
#   no match is stray and ignored: it never ends a hidden block. A phrasing end tag (`</b>`, `</span>`) never crosses a
#   block-level ("special") element.
# - Text is hidden while any element on the stack is hidden; `hidden` on html or body is not applied (pages un-hide it by
#   script), only noted.
# - `noscript` content is raw text (as in a browser with scripts on): its tags cannot close anything outside it. It is
#   read apart only for its JSON-LD page data.
# Each search takes constant time: the reader keeps, per tag and per boundary set, the stack positions of the open
# elements, so the nearest target and the nearest boundary are each one look-up, however deep the page nests.
_SPECIAL = frozenset({
    "address", "applet", "area", "article", "aside", "base", "blockquote", "body", "br", "button", "caption", "center",
    "col", "colgroup", "dd", "details", "dir", "div", "dl", "dt", "embed", "fieldset", "figcaption", "figure", "footer",
    "form", "frame", "frameset", "h1", "h2", "h3", "h4", "h5", "h6", "head", "header", "hgroup", "hr", "html", "iframe",
    "img", "input", "li", "link", "listing", "main", "marquee", "math", "menu", "meta", "nav", "noembed", "noframes",
    "noscript", "object", "ol", "p", "param", "plaintext", "pre", "script", "section", "select", "source", "style",
    "summary", "svg", "table", "tbody", "td", "template", "textarea", "tfoot", "th", "thead", "title", "tr", "track",
    "ul", "wbr", "xmp"})
_SCOPE = frozenset({"applet", "caption", "html", "table", "td", "th", "marquee", "object", "template"})
_BUTTON_SCOPE = _SCOPE | {"button"}
_LIST_SCOPE = _SCOPE | {"ol", "ul", "menu"}
_ITEM_SCOPE = _SPECIAL - {"address", "div", "p"}  # where the search for an open li, dd or dt stops
_TABLE_SCOPE = frozenset({"html", "table", "template"})
_OPTION_SCOPE = frozenset({"select", "datalist", "optgroup"})
_OPTGROUP_SCOPE = frozenset({"select", "datalist"})
_BOUNDARIES = (_SPECIAL, _SCOPE, _BUTTON_SCOPE, _LIST_SCOPE, _ITEM_SCOPE, _TABLE_SCOPE, _OPTION_SCOPE, _OPTGROUP_SCOPE)
_BOUNDARY_ID = {b: k for k, b in enumerate(_BOUNDARIES)}
_IN_BOUNDARIES = {tag: tuple(k for k, b in enumerate(_BOUNDARIES) if tag in b) for tag in frozenset().union(*_BOUNDARIES)}

_TABLE_PARTS = frozenset({"td", "th", "tr", "tbody", "thead", "tfoot"})
_P_ENDERS = {"address", "article", "aside", "blockquote", "center", "details", "div", "dl", "fieldset", "figcaption", "figure",
             "footer", "form", "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "main", "menu", "nav", "ol", "p", "pre",
             "section", "summary", "table", "ul", "li", "dd", "dt"}
_IMPLIED: dict[str, list[tuple[frozenset[str], frozenset[str]]]] = {tag: [(frozenset({"p"}), _BUTTON_SCOPE)] for tag in _P_ENDERS}
_IMPLIED["li"] = _IMPLIED["li"] + [(frozenset({"li"}), _ITEM_SCOPE)]
_IMPLIED["dt"] = _IMPLIED["dd"] = _IMPLIED["dt"] + [(frozenset({"dt", "dd"}), _ITEM_SCOPE)]
# A table part start tag ends an open caption or column group (a col only a caption) before its own closing rules.
_CAPTION_ENDS = [(frozenset({"caption"}), _TABLE_SCOPE), (frozenset({"colgroup"}), _TABLE_SCOPE)]
_IMPLIED.update({"td": _CAPTION_ENDS + [(frozenset({"td", "th"}), _TABLE_SCOPE)],
                 "th": _CAPTION_ENDS + [(frozenset({"td", "th"}), _TABLE_SCOPE)],
                 "tr": _CAPTION_ENDS + [(frozenset({"td", "th", "tr"}), _TABLE_SCOPE)],
                 "tbody": _CAPTION_ENDS + [(_TABLE_PARTS, _TABLE_SCOPE)], "thead": _CAPTION_ENDS + [(_TABLE_PARTS, _TABLE_SCOPE)],
                 "tfoot": _CAPTION_ENDS + [(_TABLE_PARTS, _TABLE_SCOPE)], "caption": _CAPTION_ENDS, "colgroup": _CAPTION_ENDS,
                 "col": _CAPTION_ENDS[:1], "option": [(frozenset({"option"}), _OPTION_SCOPE)],
                 "optgroup": [(frozenset({"option", "optgroup"}), _OPTGROUP_SCOPE)], "a": [(frozenset({"a"}), _SPECIAL)],
                 "button": [(frozenset({"button"}), _SCOPE)]})
_HEADINGS = frozenset({"h1", "h2", "h3", "h4", "h5", "h6"})  # a heading start closes a heading that is the current element
_IN_TABLE_ONLY = frozenset({"caption", "col", "colgroup", "tbody", "td", "tfoot", "th", "thead", "tr"})  # ignored outside one
# A ruby part start, with a ruby open in scope, first closes the current elements that end implicitly (the standard's
# "generate implied end tags"; rp and rt leave an rtc open).
_IMPLIED_ENDS = frozenset({"dd", "dt", "li", "optgroup", "option", "p", "rb", "rp", "rt", "rtc"})
_RUBY_ENDS = {"rb": _IMPLIED_ENDS, "rtc": _IMPLIED_ENDS, "rp": _IMPLIED_ENDS - {"rtc"}, "rt": _IMPLIED_ENDS - {"rtc"}}


def _end_scope(tag: str) -> frozenset[str]:
    """Where the search for the element an end tag closes stops."""
    if tag == "p":
        return _BUTTON_SCOPE
    if tag == "li":
        return _LIST_SCOPE
    if tag in _TABLE_PARTS or tag in ("table", "caption", "colgroup"):
        return _TABLE_SCOPE
    return _SCOPE if tag in _SPECIAL else _SPECIAL


def _style_hides(style: str) -> bool:
    """True when an inline style hides the element: its last `display` declaration is `none`, or its last `visibility`
    one is `hidden`. As in a browser, an `!important` declaration wins over plain ones."""
    if not style:
        return False
    for prop, value in (("display", "none"), ("visibility", "hidden")):
        found = [d.lower() for d in re.findall(rf"(?:^|;)\s*{prop}\s*:([^;]*)", style, re.I)]
        found = [d for d in found if "!important" in d] or found
        if found and found[-1].replace("!important", "").strip() == value:
            return True
    return False


_MAX_COLSPAN, _MAX_ROWSPAN = 1000, 65534  # the HTML standard's own limits
_SPAN_COPIES = 100_000  # cells that rowspan/colspan may add on one page (copies and padding)

# <pre> text is carried through the space-squeezing tidy step in these private-use characters, then turned back.
_PRE_IN = {ord(" "): "\ue000", ord("\n"): "\ue001", ord("\t"): "\ue002", ord("\r"): None}
_PRE_OUT = {0xE000: " ", 0xE001: "\n", 0xE002: "\t"}


def _cell_text(parts: list[str]) -> str:
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def _span(value: str | None, top: int, zero: int) -> int:
    """A rowspan/colspan attribute as a count from 1 to `top`; 0 counts as `zero` (rowspan: "to the end", colspan: 1).
    Only the first 7 digits after leading zeros are read: both limits have fewer, and a longer number cannot be converted."""
    m = re.match(r"\s*(\d+)", value or "")
    if not m:
        return 1
    n = int(m.group(1).lstrip("0")[:7] or "0")
    return zero if n == 0 else min(n, top)


@dataclass
class _Table:
    """A table being read. A table that turns out to hold another table is a layout table: its rows become plain lines.

    A spanned cell's text is repeated in every position it covers, so each value stays under its header. Every cell a span
    adds (a copy or the padding before a carried column) is charged to the budget; when it runs out, spans stop. The
    characters of each copy are charged to the work guard's copy budget, and those of each finished row to its output
    budget."""

    budget: _Budget
    rows: list[str] = field(default_factory=list)
    row: list[str] | None = None
    cell: list[str] | None = None
    span: tuple[int, int] = (1, 1)  # colspan, rowspan of the open cell
    carry: dict[int, list] = field(default_factory=dict)  # column -> [rows left, text] from a rowspan above
    layout: bool = False

    def _fill_carried(self) -> None:
        """Put rowspan text from rows above into the open row while the next column is taken by one."""
        while self.row is not None and len(self.row) in self.carry:
            col = len(self.row)
            left, text = self.carry.pop(col)
            if not self.budget.take() or not self.budget.work.copy(len(text)):
                self.carry.clear()
                return
            self.row.append(text)
            if left > 1:
                self.carry[col] = [left - 1, text]

    def end_cell(self) -> None:
        if self.cell is None:
            return
        if self.row is None:
            self.row = []
        text = _cell_text(self.cell).replace("|", "\\|")
        colspan, rowspan = self.span
        for k in range(colspan):
            if k and (not self.budget.take() or not self.budget.work.copy(len(text))):
                self.carry.clear()
                break
            self._fill_carried()
            if rowspan > 1 and self.budget.left:
                self.carry[len(self.row)] = [rowspan - 1, text]
            self.row.append(text)
        self.cell, self.span = None, (1, 1)

    def end_row(self) -> None:
        self.end_cell()
        if self.row is None:
            return
        for col in sorted(self.carry):
            if col >= len(self.row) and col in self.carry:
                pad = col - len(self.row)
                if self.budget.take(pad) < pad:
                    self.carry.clear()
                    break
                self.row.extend([""] * pad)
                self._fill_carried()
        if any(self.row):
            kept = []  # the cells the output budget pays for; a row cut by it keeps its first cells
            for text in self.row:
                if not self.budget.work.write(len(text) + 3):
                    break
                kept.append(text)
            if any(kept):
                self.rows.append(" | ".join(kept))
        self.row = None

    def flush(self) -> str:
        """Close the open row and hand back the rows read so far as lines."""
        self.end_row()
        body, self.rows = "\n".join(self.rows), []
        return "\n" + body + "\n" if body else ""


def _close_open_title(page: str) -> str:
    """End an unclosed `<title>` at the next tag: the parser reads a title as raw text up to `</title>`, so a missing end tag
    would turn the whole body into the title. The first `<title` and the next `>` are found by plain searches: a pattern
    that scans to a `>` from every `<title` takes quadratic time on a page of them without one."""
    m = re.search(r"<title\b", page, re.I)
    gt = page.find(">", m.end()) if m else -1
    if gt != -1 and not re.search(r"</title\s*>", page[gt + 1:], re.I):
        lt = page.find("<", gt + 1)
        if lt != -1:
            return page[:lt] + "</title>" + page[lt:]
    return page


# React's streaming server rendering sends content in `<div hidden id="S:<id>">` blocks and swaps each into place with an
# inline script: `$RC("B:<id>","S:<id>")` completes a boundary, `$RS("S:<id>","P:<id>")` moves a segment. A browser shows
# that text as soon as the inline scripts run, so it is visible text; the reader learns which blocks without running any
# script, from the calls in the text of the inline script elements a browser runs (`_ScriptText`). Ids are short tokens of
# letters, digits and `:`. The pattern starts with a literal and uses bounded runs only: linear.
_REVEAL_ID = r"[A-Za-z0-9:]{1,64}"
_REVEAL_CALL = re.compile(rf"""\$RC\(\s{{0,20}}(["']){_REVEAL_ID}\1\s{{0,20}},\s{{0,20}}(["'])({_REVEAL_ID})\2\s{{0,20}}\)"""
                          rf"""|\$RS\(\s{{0,20}}(["'])({_REVEAL_ID})\4\s{{0,20}},""")
# The script types a browser runs (HTML, "prepare the script element"): no type or an empty one, `module`, or a JavaScript
# MIME type essence, matched whole after trimming and case folding (a type with parameters is none of them).
_JS_TYPES = frozenset({"", "module", "text/javascript", "application/javascript", "text/ecmascript", "application/ecmascript",
                       "application/x-ecmascript", "application/x-javascript", "text/javascript1.0", "text/javascript1.1",
                       "text/javascript1.2", "text/javascript1.3", "text/javascript1.4", "text/javascript1.5", "text/jscript",
                       "text/livescript", "text/x-ecmascript", "text/x-javascript"})
_ASCII_SPACE = " \t\n\f\r"
# The note on a page whose head declares a next page (`<link rel="next">`), followed by its absolute address. It says what
# the page declares, not that the text goes on there: documentation pages declare their next chapter the same way.
NEXT_PAGE_NOTE = "next page declared by the page: "
_NEXT_MAX = 300  # characters of a declared next-page address kept in the note; a longer one gives no note
_URL_BREAKS = re.compile(r"[\s\x00-\x1f\x7f]")


def _runs_inline(attrs: list[tuple[str, str | None]]) -> bool:
    """True when a browser runs the text of a script element with these attributes: no `src` (an external script's own
    text never runs), a type it runs (`_JS_TYPES`; with no type, `language` names it as `text/<language>`), and not a
    classic script marked `nomodule`. A repeated attribute counts once, its first value, as in a browser."""
    a: dict[str, str | None] = {}
    for k, v in attrs:
        a.setdefault(k, v)
    if "src" in a:
        return False
    if "type" in a:
        kind = a["type"] or ""  # a bare `type` is an empty one
    else:
        language = a.get("language") or ""
        kind = f"text/{language}" if language else ""
    kind = kind.strip(_ASCII_SPACE).lower()
    if kind not in _JS_TYPES:
        return False
    return kind == "module" or "nomodule" not in a


_RCDATA_NATIVE = hasattr(HTMLParser, "RCDATA_CONTENT_ELEMENTS")  # the parser itself reads title and textarea as text
_RCDATA = ("textarea", "title")


class SteadyHTMLParser(HTMLParser):
    """`HTMLParser` that reads a page the same on every supported Python. CPython's 2025 parser fixes (3.13.4+, 3.14, and
    the security releases of 3.9-3.12; the last Python 3.11 installers, such as 3.11.9 on macOS, lack them) read the
    content of `title` and `textarea` as text with character references (RCDATA), and at the end of the input drop an
    unfinished tag and keep the text of an open raw-text element. On an older parser this class does the same:

      - after a `<title>` or `<textarea>` start tag (not `<x/>`), the content up to its end tag is one run of text, its
        character references replaced (`_rcdata_text`, for a reader that keeps the text), so a `<script>` in it is no
        script;
      - at `close()`, an unfinished tag or end tag at the end is dropped (the old parser reads it as text one `<` at a
        time, rescanning the rest each time: quadratic on a flood of `<title`), an unfinished comment, declaration or
        processing instruction goes to its handler, and the text of a still open raw-text element is kept.

    On a fixed parser it changes nothing."""

    if not _RCDATA_NATIVE:
        _rcdata = False  # the open raw-text element is title or textarea

        def parse_starttag(self, i: int) -> int:
            started: list[str] = []  # the start tag the parser reported, if any (it may read the markup as text instead)
            own = self.handle_starttag
            self.handle_starttag = lambda tag, attrs: (started.append(tag), own(tag, attrs))  # type: ignore[method-assign]
            try:
                k = super().parse_starttag(i)
            finally:
                del self.handle_starttag
            if k >= 0 and started and started[0] in _RCDATA and not self.cdata_elem \
                    and not self.rawdata[i:k].endswith("/>"):
                self.set_cdata_mode(started[0])
                self._rcdata = True
            return k

        def clear_cdata_mode(self) -> None:
            super().clear_cdata_mode()
            self._rcdata = False

        def close(self) -> None:
            raw = self.rawdata  # what `feed` left: from the first construct it could not finish
            if self.cdata_elem:
                self.rawdata = ""
                if raw:
                    self.handle_data(self._rcdata_text(raw))
            elif raw.startswith("<") and len(raw) > 1:
                if re.match(r"</?[a-zA-Z]", raw):
                    self.rawdata = ""
                elif raw.startswith("<!--"):
                    self.rawdata = ""
                    self.handle_comment(re.sub(r"(--!|--|-)\Z", "", raw[4:]))
                elif raw.startswith("<?"):
                    self.rawdata = ""
                    self.handle_pi(raw[2:])
                elif raw.startswith("<!"):
                    self.rawdata = ""
                    self.handle_comment(raw[2:])
            super().close()

        def _rcdata_text(self, data: str) -> str:
            """`data` as a fixed parser gives it: inside title or textarea, character references replaced."""
            return html.unescape(data) if self._rcdata and self.convert_charrefs else data
    else:
        def _rcdata_text(self, data: str) -> str:
            """`data` as it is: the parser already replaced the character references."""
            return data


class _ScriptText(SteadyHTMLParser):
    """The first light pass over a page: collects the reveal calls (`_REVEAL_CALL`) in the text of each inline script
    element a browser runs (`_runs_inline`), and nowhere else. The parser keeps comments, attribute values and the raw text
    of other elements apart; `noscript` is raw text (a browser that runs scripts reads it so), `template` content is inert,
    `plaintext` makes the rest of the page text, and a script still open at the end of the file never runs (the parser
    marks it as already started). Every parser event takes a unit of `work`, so the pass is bounded like the reader's."""

    def __init__(self, work: _Work) -> None:
        super().__init__(convert_charrefs=True)
        self.work = work
        self.ids: set[str] = set()
        self.parts: list[str] | None = None  # text of the open script element, when a browser runs it
        self.template = 0  # open template elements
        self.foreign = 0  # open svg and math elements: there `<script/>` closes at once

    def _tick(self) -> None:
        if not self.work.take():
            raise _Stop

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._tick()
        if tag == "script":
            self.parts = [] if not self.template and _runs_inline(attrs) else None
        elif tag == "noscript":
            self.set_cdata_mode(tag)
        elif tag == "template":
            self.template += 1
        elif tag in ("svg", "math"):
            self.foreign += 1
        elif tag == "plaintext":
            raise _Stop

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """`<x/>`: as in the reader, the `/` is ignored outside svg and math, so a script or a raw-text element stays open."""
        if self.foreign or tag in ("svg", "math"):
            self._tick()
            return
        self.handle_starttag(tag, attrs)
        if tag in self.CDATA_CONTENT_ELEMENTS:
            self.set_cdata_mode(tag)

    def handle_endtag(self, tag: str) -> None:
        self._tick()
        if tag == "script" and self.parts is not None:
            self.ids.update(c.group(3) or c.group(5) for c in _REVEAL_CALL.finditer("".join(self.parts)))
            self.parts = None
        elif tag == "template" and self.template:
            self.template -= 1
        elif tag in ("svg", "math") and self.foreign:
            self.foreign -= 1

    def handle_data(self, data: str) -> None:
        self._tick()
        if self.parts is not None:
            self.parts.append(data)


def _revealed_ids(page: str, work: _Work | None = None) -> frozenset[str]:
    """The ids of the hidden blocks the page's own inline scripts reveal: the second argument of each `$RC(` call and the
    first of each `$RS(` call, in the text of the inline script elements a browser runs (`_ScriptText`). One pass over the
    page before the reader's own, since a hidden block comes before the script that reveals it; `work` bounds it (a fresh
    guard when none is given). The ids found before a stop are kept."""
    reader = _ScriptText(work or _Work())
    try:
        reader.feed(page)
        reader.close()
    except _Stop:
        pass
    except Exception:  # HTMLParser can still trip on broken markup; keep the ids of the scripts read whole
        pass
    return frozenset(reader.ids)


class _Open(NamedTuple):
    """An element on the open-element stack. `read` is set when its start tag was read (it was not inside hidden content),
    so closing it runs the matching end handling. Equal entries are shared, so a deep page costs little memory."""

    tag: str
    hidden: bool
    read: bool


def _image_text(tag: str, a: dict[str, str | None]) -> str:
    """The words an image carries for a reader who cannot see it: an `<img>`'s alt text, or the aria-label of an element
    drawn as an image (`<svg>`, or any element with `role="img"`), whitespace squeezed. Empty for an image marked
    `aria-hidden`, a decorative one (`alt=""`), a placeholder without a letter or digit (`-`, `*`) and a single word without
    a digit (`logo`, `avatar`, `X/Twitter`): those name the picture, they do not say what it shows."""
    if (a.get("aria-hidden") or "").strip().lower() == "true":
        return ""
    if tag == "img":
        text = a.get("alt") or ""
    elif tag == "svg" or (a.get("role") or "").strip().lower() == "img":
        text = a.get("aria-label") or ""
    else:
        return ""
    text = " ".join(re.sub("[\ue000-\ue002]", "", text).split())  # the <pre> carriers must not come from the page itself
    if not any(ch.isalnum() for ch in text) or (" " not in text and not any(ch.isdigit() for ch in text)):
        return ""
    return text


class _HtmlReader(SteadyHTMLParser):
    """Collects the visible text (tables row by row), the links with their text, the JSON-LD blocks and the title.

    Every parser event takes a unit of `work`; when the guard runs out, the event raises `_Stop`."""

    def __init__(self, base_url: str, work: _Work, revealed: frozenset[str] = frozenset()) -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.work = work
        self.revealed = revealed  # ids of hidden blocks the page's own inline scripts reveal (`_revealed_ids`)
        self.revealed_blocks = 0  # such blocks read as visible text
        self.next_page = ""  # the next page the head declares (`<link rel="next">`), absolute
        self.out: list[str] = []
        self.notes = _Notes()
        self.title_parts: list[str] | None = None
        self.title = ""
        self.links: list[tuple[str, str]] = []
        self.anchor: tuple[str, list[str]] | None = None  # (address, text parts) of the open link
        self.jsonld: list[str] = []
        self.ld_parts: list[str] | None = None
        self.noscript: list[str] | None = None  # raw text of the open noscript element
        self.stack: list[_Open] = []
        self.entries: dict[_Open, _Open] = {}  # one shared entry per (tag, hidden, read)
        self.where: dict[str, list[int]] = {}  # tag -> stack positions of its open elements, nearest last
        self.stops: list[list[int]] = [[] for _ in _BOUNDARIES]  # boundary set -> stack positions of its open elements
        self.hidden_open = 0  # hidden elements on the stack
        self.skip_open = 0  # script, style and the other `_SKIP` elements on the stack
        self.hidden_chars = 0  # characters of text skipped in hidden elements (not counting `_SKIP` content)
        self.pre = 0
        self.tables: list[_Table] = []
        self.data_from = 0  # tables below this index are layout tables; those from it on are data tables
        self.budget = _Budget(_SPAN_COPIES, work)
        # structure facts (see `facts`): visible characters counted per text node, whitespace squeezed
        self.chars = 0
        self.link_chars = 0
        self.password_at: list[int] = []  # visible characters before each visible password field
        self.forms: list[list[int]] = []  # per open form: [visible characters at its start, 1 once it holds a visible password]
        self.password_form_chars = 0  # visible characters inside closed outermost forms that hold a visible password field
        self.headings: list[tuple[int, str]] = []
        self.heading: tuple[int, list[str]] | None = None  # (level, text parts) of the open h1-h3
        self.first_h1: tuple[str, int] | None = None  # (text, visible characters at its end) of the first h1 with text

    def _tick(self) -> None:
        if not self.work.take():
            raise _Stop

    # -- where text goes: the open table cell, or the main flow

    def _in_data_cell(self) -> bool:
        return bool(self.tables) and not self.tables[-1].layout and self.tables[-1].cell is not None

    def _emit(self, text: str) -> None:
        table = self.tables[-1] if self.tables else None
        if self._in_data_cell():
            table.cell.append(text)
        elif table and not table.layout and not text.strip():
            return  # whitespace between rows and cells of a data table
        else:
            self.out.append(text)

    def _break(self) -> None:
        self._emit("\n")

    def _close_anchor(self) -> None:
        if self.anchor:
            url, parts = self.anchor
            self.links.append((_tidy_text(_cell_text(parts)), url))
            self.anchor = None

    # -- the open-element stack

    def _push(self, tag: str, hidden: bool, read: bool) -> None:
        pos = len(self.stack)
        entry = _Open(tag, hidden, read)
        self.stack.append(self.entries.setdefault(entry, entry))
        self.where.setdefault(tag, []).append(pos)
        for k in _IN_BOUNDARIES.get(tag, ()):
            self.stops[k].append(pos)
        self.hidden_open += hidden
        self.skip_open += tag in _SKIP
        if tag == "form":
            self.forms.append([self.chars, 0])

    def _pop_to(self, index: int) -> None:
        """Close the element at `index` and everything opened inside it."""
        while len(self.stack) > index:
            el = self.stack.pop()
            self.where[el.tag].pop()
            for k in _IN_BOUNDARIES.get(el.tag, ()):
                self.stops[k].pop()
            self.hidden_open -= el.hidden
            self.skip_open -= el.tag in _SKIP
            if el.tag == "form":
                start, password = self.forms.pop()
                self.password_form_chars += self.chars - start if password else 0  # only an outermost form is marked
            if el.read:
                self._on_end(el.tag)

    def _find(self, targets: frozenset[str] | tuple[str, ...], boundary: frozenset[str]) -> int | None:
        """Stack index of the nearest open element in `targets`, unless a `boundary` element is open above it."""
        top = max((self.where[t][-1] for t in targets if self.where.get(t)), default=-1)
        stops = self.stops[_BOUNDARY_ID[boundary]]
        return top if top >= 0 and (not stops or top >= stops[-1]) else None

    def _is_hidden(self, tag: str, attrs: dict[str, str | None]) -> bool:
        by_attribute = "hidden" in attrs
        style = _style_hides(attrs.get("style") or "")
        if by_attribute and attrs.get("id") in self.revealed:  # the page's own script reveals it: visible text
            by_attribute = False
            self.revealed_blocks += not (tag in _SKIP or style or self.hidden_open)
        hidden = tag in _SKIP or by_attribute or style
        if hidden and tag in ("html", "body"):
            self.notes.add("page body is marked hidden")
            return False
        return hidden

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._tick()
        a = dict(attrs)
        if tag == "link" and not self.next_page and not self.where.get("body"):
            self._next_page(a)
        if tag == "script" and (a.get("type") or "").strip().lower() == "application/ld+json":
            self.ld_parts = []  # page data is kept wherever it sits, hidden containers included
            return
        if tag in _IN_TABLE_ONLY and not self.where.get("table"):
            return  # a table part outside any table is ignored, as in a browser
        for targets, boundary in _IMPLIED.get(tag, ()):
            while (i := self._find(targets, boundary)) is not None:  # a new <tr> closes the open <td>, then the <tr>
                self._pop_to(i)
        if tag in _HEADINGS and self.stack and self.stack[-1].tag in _HEADINGS:
            self._pop_to(len(self.stack) - 1)
        if tag in _RUBY_ENDS and self._find(("ruby",), _SCOPE) is not None:
            while self.stack and self.stack[-1].tag in _RUBY_ENDS[tag]:
                self._pop_to(len(self.stack) - 1)
        if self.title_parts is not None:
            self._end_title()
        hidden = self._is_hidden(tag, a)
        read = not self.hidden_open and not hidden
        if read and tag == "input" and (a.get("type") or "").strip().lower() == "password" \
                and len(self.password_at) < _FACT_PASSWORDS:
            self.password_at.append(self.chars)
            if self.forms:
                self.forms[0][1] = 1  # the outermost open form holds it: its text is the login box's, not the page's
        drawn = tag == "svg" and not self.hidden_open and "hidden" not in a and not _style_hides(a.get("style") or "")
        if (read or drawn) and (label := _image_text(tag, a)):
            self._emit(f" [image: {label}] ")  # an image's own words; never counted as visible text (`_count_text`)
        if tag not in _VOID:
            self._push(tag, hidden, read)
        if tag == "noscript":
            self.noscript = []
            self.set_cdata_mode(tag)
        if read:
            self._on_start(tag, a)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """`<x/>`: outside svg and math the `/` is ignored, so a non-void element stays open (a `<script/>` still starts
        raw text); inside them the element closes at once."""
        self.handle_starttag(tag, attrs)
        if tag in _VOID or tag == "noscript":
            return
        if tag in _FOREIGN or self.where.get("svg") or self.where.get("math"):
            self.handle_endtag(tag)
        elif tag in self.CDATA_CONTENT_ELEMENTS:
            self.set_cdata_mode(tag)

    def handle_endtag(self, tag: str) -> None:
        self._tick()
        if tag == "script" and self.ld_parts is not None:
            self.jsonld.append("".join(self.ld_parts).strip())
            self.ld_parts = None
            return
        if tag == "noscript" and self.noscript is not None:
            self._read_noscript()
        i = self._find((tag,), _end_scope(tag)) if tag not in _VOID else None
        if i is not None:
            self._pop_to(i)
        elif not self.hidden_open:  # a stray end tag in visible text: only harmless effects
            if tag == "a":
                self._close_anchor()
            elif tag in _BLOCK:
                self._break()

    def handle_data(self, data: str) -> None:
        self._tick()
        data = self._rcdata_text(data)
        if self.ld_parts is not None:
            self.ld_parts.append(data)
            return
        if self.noscript is not None:
            self.noscript.append(data)
            return
        if self.hidden_open:
            if not self.skip_open:
                self.hidden_chars += len(" ".join(data.split()))
            return
        data = re.sub("[\ue000-\ue002]", "", data)  # the <pre> carriers must not come from the page itself
        if self.title_parts is not None:
            self.title_parts.append(data)
            return
        self._count_text(data)
        plain = re.sub(r"\s+", " ", data)
        if self.anchor:
            self.anchor[1].append(plain)
        self._emit(data.translate(_PRE_IN) if self.pre and not self._in_data_cell() else plain)

    def _count_text(self, data: str) -> None:
        """Add one visible text node to the structure facts."""
        words = " ".join(data.split())
        if not words:
            return
        n = len(words)
        self.chars += n
        if any(self.where.get(t) for t in _LINKISH):
            self.link_chars += n
        if self.heading:
            self.heading[1].append(words)

    def _end_heading(self) -> None:
        if self.heading:
            level, parts = self.heading
            self.heading = None
            if parts and len(self.headings) < _FACT_HEADINGS:
                self.headings.append((level, " ".join(parts)))
            if parts and level == 1 and self.first_h1 is None:
                self.first_h1 = (" ".join(parts), self.chars)

    def facts(self) -> dict[str, object]:
        """The page's structure facts: `chars` (visible characters, counted per text node with whitespace squeezed, so
        the shares below compare like with like), `headings` (the first ten h1-h3 as (level, text)), `link_chars` (visible
        characters inside a, button and nav; a list item that holds only a link has all its text there), `first_h1` and
        `first_h1_end` (the first h1 with text, wherever it is, and the visible characters up to its end), `password_at`
        (for each visible password field, the visible characters before it) and `password_form_chars` (visible characters
        inside the outermost forms that hold a visible password field, a form left open included)."""
        h1, h1_end = self.first_h1 or ("", 0)
        open_form = self.chars - self.forms[0][0] if self.forms and self.forms[0][1] else 0
        return {"chars": self.chars, "headings": list(self.headings), "link_chars": self.link_chars, "first_h1": h1,
                "first_h1_end": h1_end, "password_at": list(self.password_at),
                "password_form_chars": self.password_form_chars + open_form}

    def handle_comment(self, data: str) -> None:
        self._tick()

    def handle_decl(self, decl: str) -> None:
        self._tick()

    def handle_pi(self, data: str) -> None:
        self._tick()

    def unknown_decl(self, data: str) -> None:
        self._tick()

    def _next_page(self, a: dict[str, str | None]) -> None:
        """Keep the next page a `<link rel="next" href>` in the head declares, resolved against the base URL: an http or
        https address of at most `_NEXT_MAX` characters without spaces or control characters; anything else is ignored."""
        if "next" not in (a.get("rel") or "").lower().split():
            return
        href = (a.get("href") or "").strip()
        try:
            url = urllib.parse.urljoin(self.base_url, href) if href else ""
            parts = urllib.parse.urlsplit(url)
        except ValueError:
            return
        if parts.scheme.lower() in ("http", "https") and parts.netloc and len(url) <= _NEXT_MAX and not _URL_BREAKS.search(url):
            self.next_page = url

    def _read_noscript(self) -> None:
        """Collect the JSON-LD of a finished noscript element by reading its raw text apart; its text is never shown."""
        raw, self.noscript = "".join(self.noscript), None
        inner = _HtmlReader(self.base_url, self.work)
        try:
            inner.feed(raw)
            inner.close()
        except _Stop:
            raise
        except Exception:  # broken markup inside noscript only loses that block's own page data
            pass
        self.jsonld += inner.jsonld

    # -- what a read element does to the text

    def _on_start(self, tag: str, a: dict[str, str | None]) -> None:
        if tag == "title" and not self.title:
            self.title_parts = []
        elif tag == "a":
            self._close_anchor()
            href = (a.get("href") or "").strip()
            if href and not href.startswith(("javascript:", "#", "data:")):
                self.anchor = (urllib.parse.urljoin(self.base_url, href), [])
        elif tag == "table":
            self._start_table()
        elif tag in ("tr", "td", "th"):
            self._start_table_part(tag, a)
        elif tag == "pre":
            self.pre += 1
            self._break()
        elif tag == "li":
            self._break()
            self._emit("- ")
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._break()
            self._emit("#" * int(tag[1]) + " ")
            self._end_heading()
            if tag in ("h1", "h2", "h3"):
                self.heading = (int(tag[1]), [])
        elif tag in _BLOCK:
            self._break()

    def _on_end(self, tag: str) -> None:
        if tag in ("h1", "h2", "h3"):
            self._end_heading()
        if tag == "title" and self.title_parts is not None:
            self._end_title()
        elif tag == "a":
            self._close_anchor()
        elif tag == "table":
            self._end_table()
        elif tag in ("tr", "td", "th"):
            self._end_table_part(tag)
        elif tag == "pre":
            self.pre = max(0, self.pre - 1)
            self._break()
        elif tag in _BLOCK:
            self._break()

    def _end_title(self) -> None:
        self.title = re.sub(r"\s+", " ", "".join(self.title_parts)).strip()
        self.title_parts = None

    # -- tables: a data table gives one line per row; a table holding a table is layout, so the innermost rows win

    def _start_table(self) -> None:
        """A table inside a data table's cell or row turns every open data table into a layout table. Layout tables are
        always below data tables on the list, so only the data tables from `data_from` on are visited, each once."""
        outer = self.tables[-1] if self.tables else None
        if outer and not outer.layout and (outer.cell is not None or outer.row):
            for t in self.tables[self.data_from:]:
                self.out.append(t.flush())
                t.layout = True
            self.data_from = len(self.tables)
        self._break()
        self.tables.append(_Table(self.budget))

    def _end_table(self) -> None:
        if not self.tables:
            return
        t = self.tables.pop()
        self.data_from = min(self.data_from, len(self.tables))
        self.out.append("\n" if t.layout else t.flush())

    def _start_table_part(self, tag: str, attrs: dict[str, str | None]) -> None:
        t = self.tables[-1] if self.tables else None
        if not t:
            self._break()
        elif t.layout:
            self.out.append("\n" if tag == "tr" else " ")
        elif tag == "tr":
            t.end_row()
            t.row = []
        else:
            t.end_cell()
            t.cell = []
            t.span = (_span(attrs.get("colspan"), _MAX_COLSPAN, 1), _span(attrs.get("rowspan"), _MAX_ROWSPAN, _MAX_ROWSPAN))

    def _end_table_part(self, tag: str) -> None:
        t = self.tables[-1] if self.tables else None
        if not t:
            self._break()
        elif t.layout:
            if tag == "tr":
                self.out.append("\n")
        elif tag == "tr":
            t.end_row()
        else:
            t.end_cell()

    def finish(self) -> None:
        """Close a link and flush tables a broken page left open."""
        self._close_anchor()
        while self.tables:
            t = self.tables.pop()
            if not t.layout:
                self.out.append(t.flush())


def html_to_text(page: str, base_url: str = "") -> Converted:
    """Convert an HTML page: `main` is the visible text, `full` adds a links section (`text<TAB>url`) and JSON-LD page data.

    Tables keep one row per line so a price stays next to its plan; link addresses leave the reading text so they do not
    drown it; JSON-LD is kept because shops put the offer (price, stock, GTIN) there. Each JSON-LD block keeps its own text
    (whitespace squeezed onto one line), so prices keep the page's digits. When more text sits in hidden blocks than is
    visible (a page that shows its article by script), a note says how much was not shown.

    Hidden blocks that the page's own inline script reveals (React's streaming `$RC`/`$RS` calls in an inline script a
    browser runs, `_revealed_ids`) are read as visible text, with a note saying from how many blocks. Their text stays where
    the block sits in the source, not where the script moves it, so the reading order may differ a little from the
    browser's; a boundary's fallback text (the placeholder the script replaces) stays in the output too. A next page the head
    declares (`<link rel="next">`) gives the note `next page declared by the page: <absolute URL>` (`NEXT_PAGE_NOTE`): the
    text may be one part of a longer thread or document, or the page may name its next chapter."""
    readers: list[_HtmlReader] = []
    try:
        return _html_convert(page, base_url, readers)
    except Exception as e:  # last resort: "never raise" must not depend on a list of exception types
        return _salvage(lambda: _tidy_text("".join(readers[0].out)).translate(_PRE_OUT) if readers else "",
                        list(readers[0].notes) if readers else [], f"html not readable: {_error_name(e)}")


def _html_convert(page: str, base_url: str, readers: list[_HtmlReader]) -> Converted:
    """The work of `html_to_text`; the reader is put in `readers` first, so the caller can keep its text on a fault."""
    work = _Work()
    page = _close_open_title(page)
    scripts = _Work()  # the script pass has its own units, so it cannot use up the reader's, but the reader's deadline
    scripts.deadline = work.deadline
    reader = _HtmlReader(base_url, work, _revealed_ids(page, scripts))
    readers.append(reader)
    notes = reader.notes
    try:
        reader.feed(page)
        reader.close()
        if reader.noscript is not None:  # a noscript left open runs to the end of the page; its page data still counts
            reader._read_noscript()
    except _Stop:
        pass
    except Exception as e:  # HTMLParser can still trip on broken markup; keep what was read
        notes.add(f"html parse stopped early: {type(e).__name__}")
    reader.finish()
    for note in work.notes():
        notes.add(note)
    if reader.budget.hit:
        notes.add("table spans truncated")
    main = _tidy_text("".join(reader.out)).translate(_PRE_OUT)
    if reader.hidden_chars > len(main):
        notes.add(f"hidden text not shown: {reader.hidden_chars} characters, visible text {len(main)} characters"
                  " (the page may need a browser)")
    if main.strip():  # notes on a usable read only: on a read without text, the rule would take a note as its reason
        if reader.revealed_blocks:
            notes.add(f"text taken from {reader.revealed_blocks} blocks that the page's own script reveals")
        if reader.next_page:
            notes.add(NEXT_PAGE_NOTE + reader.next_page)
    links = [f"{text}\t{url}" for text, url in dict.fromkeys(reader.links)]
    data = []
    for blob in reader.jsonld:
        if blob:
            data.append(re.sub(r"\s+", " ", blob))
            try:
                json.loads(blob)
            except (ValueError, RecursionError):  # a block nested too deep for the decoder is not valid JSON either
                notes.add("page data: one block is not valid JSON")
    full = _join_sections(main, [("links", links), ("page data", data)])
    reader._end_heading()
    return Converted(main=main, full=full, title=_tidy_text(reader.title), notes=list(notes), facts=reader.facts())


# ---- PDF

_NO_TEXT_PER_PAGE = 20  # under this many characters per page on average, the PDF is a scan without a text layer
_LITTLE_TEXT_PER_PAGE = 80  # under this, the text layer is thin (a short page, or a scan with a few printed words)
_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f]")  # C0 control characters except tab and newline
Runner = Callable[..., subprocess.CompletedProcess]  # subprocess.run, or a fake in tests


def _pdftotext(path: Path, layout: bool, run: Runner) -> str:
    """Text of `path` from poppler's pdftotext; raises FileNotFoundError when the program is missing, RuntimeError when it
    fails without output (a broken file)."""
    args = ["pdftotext", *(["-layout"] if layout else []), str(path), "-"]
    result = run(args, capture_output=True, timeout=180)
    if result.returncode != 0 and not result.stdout:
        lines = (result.stderr or b"").decode("utf-8", "replace").strip().splitlines()
        raise RuntimeError(lines[0] if lines else f"exit code {result.returncode}")
    return result.stdout.decode("utf-8", "replace")


def _pdf_clean(text: str) -> str:
    """Page breaks become blank lines; other control characters (NUL and the like) are removed."""
    return _CONTROL.sub("", text.replace("\f", "\n\n"))


def pdf_to_text(path: Path, run: Runner = subprocess.run) -> Converted:
    """Convert a PDF: `main` is `pdftotext -layout` (wide table rows stay on one line); `full` appends the reading-order
    copy, because `-layout` interleaves the columns of two-column pages. `run` is the subprocess runner (a fake in tests)."""
    read: list[str] = []
    try:
        return _pdf_convert(path, run, read)
    except Exception as e:  # last resort: "never raise" must not depend on a list of exception types
        return _salvage(lambda: _pdf_clean(read[0]).rstrip() if read else "", [], f"pdf not readable: {_error_name(e)}")


def _pdf_convert(path: Path, run: Runner, read: list[str]) -> Converted:
    """The work of `pdf_to_text`; the layout text is put in `read` once it is there, so the caller can keep it on a fault."""
    try:
        layout = _pdftotext(path, True, run)
        read.append(layout)
        reading = _pdftotext(path, False, run)
    except FileNotFoundError:
        return Converted(main="", full="", notes=["pdftotext not installed"])
    except subprocess.TimeoutExpired:
        return Converted(main="", full="", notes=["pdftotext timed out"])
    except RuntimeError as e:
        return Converted(main="", full="", notes=[f"pdftotext failed: {e}"])
    pages = max(layout.count("\f"), 1)
    main = _pdf_clean(layout).rstrip()
    reading = _pdf_clean(reading).strip()
    chars = len(re.sub(r"\s", "", main))
    notes = _Notes()
    if chars / pages < _NO_TEXT_PER_PAGE:
        notes.add("no text layer")
    elif chars / pages < _LITTLE_TEXT_PER_PAGE:
        notes.add(f"little text: {chars} characters on {pages} page{'' if pages == 1 else 's'}")
    return Converted(main=main, full=_join_sections(main, [("reading order", [reading] if reading else [])]), notes=list(notes))


# ---- Spreadsheets (.xlsx, .ods)

_MAX_WORKBOOK_BYTES = 200 * 1024 * 1024  # declared uncompressed size of all zip members together
_MAX_PART_BYTES = 50 * 1024 * 1024  # declared size of a part whose content is kept (shared strings, styles, workbook list)
_MAX_CELLS = 1_000_000  # cells one workbook may add beyond those it reads: repeats, merge cells visited, empty row elements
_MAX_ODS_SPACES = 1000  # a single <text:s text:c="n"/> gives at most this many spaces
_MAX_ROWS, _MAX_COLS = 1_048_576, 16_384  # a sheet's size in Excel and LibreOffice; a cell past it is skipped

_XLSX = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
         "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
_ODS_TABLE = "urn:oasis:names:tc:opendocument:xmlns:table:1.0"
_ODS_OFFICE = "urn:oasis:names:tc:opendocument:xmlns:office:1.0"
_ODS_TEXT = "urn:oasis:names:tc:opendocument:xmlns:text:1.0"

# Built-in xlsx number formats (ECMA-376 18.8.30) that show a date, a time, both, or a percentage. 46 ([h]:mm:ss) is an
# elapsed time and prints as the stored number.
_XLSX_BUILTIN_KINDS = {**{i: "date" for i in (14, 15, 16, 17, *range(27, 37), *range(50, 59))},
                       **{i: "time" for i in (18, 19, 20, 21, 45, 47)}, 22: "datetime", 9: "percent", 10: "percent"}
_FIRST_REAL_SERIAL = 61  # 1900-03-01: Excel's serials below it count a 1900-02-29 that never was

Grid = dict[tuple[int, int], str]  # (row, column) -> cell text, both from 0
Merges = dict[tuple[int, int], tuple[int, int]]  # (first row, first column) -> (last row, last column) of a merged range


class _PartTooLarge(Exception):
    """A workbook part whose content is kept is over `_MAX_PART_BYTES`; the argument is the part's name."""


def _tidy_number(value: str) -> str:
    """`16.809999999999999` -> `16.81`, `135.0` -> `135`: the shortest text that reads back as the same number.

    An integer keeps its digits as stored, and a plain decimal never turns into scientific notation (a long ID or
    `0.00001234` would lose digits or readability)."""
    text = value.strip()
    if re.fullmatch(r"-?\d+", text):
        return text
    try:
        f = float(text)
    except ValueError:
        return value
    if not math.isfinite(f):
        return value
    shown = repr(f)
    if "e" in shown:
        if re.search(r"[eE]", text):
            return shown
        return text.rstrip("0").rstrip(".") if "." in text else text
    return shown[:-2] if shown.endswith(".0") else shown


def _percent_text(value: str) -> str:
    """A stored fraction as a percentage: `0.153` -> `15.3%`."""
    try:
        return _tidy_number(repr(round(float(value) * 100, 10))) + "%"
    except ValueError:
        return value


def _clock_text(dt: datetime, kind: str) -> str:
    """A date, time or date-time in ISO order; seconds only when not zero."""
    clock = f"{dt.hour:02d}:{dt.minute:02d}" + (f":{dt.second:02d}" if dt.second else "")
    if kind == "date":
        return dt.date().isoformat()
    if kind == "time":
        return clock
    return f"{dt.date().isoformat()} {clock}"


def _whole(value: str | None) -> int | None:
    """A whole number written in ASCII digits, or None. Past twelve digits it only matters that it is huge."""
    if not value or not value.isascii() or not value.isdigit():
        return None
    return int(value) if len(value) <= 12 else 10**12


def _count(value: str | None) -> int:
    """A repeat or span count; anything but a positive whole number counts as 1."""
    n = _whole(value)
    return n if n else 1


def _read_part(z: zipfile.ZipFile, name: str, work: _Work, reader: object, kept: bool = False) -> None:
    """Stream one XML part through expat in chunks; no tree is built, so no finished element stays in memory.

    `reader` has start(tag, attrs), end(tag) and text(data); tags and attribute names come as `<namespace>}<name>`. Every
    element start takes a unit of `work` plus one per attribute, so unclosed elements and long attribute lists are paid
    for; past `_MAX_XML_DEPTH` open elements the guard stops (expat keeps every open element). When the guard runs out, or
    the reader raises `_Stop`, the rest of the part is not read. A DTD is refused (no entity expansion). A part whose
    content is `kept` in memory is refused over `_MAX_PART_BYTES` before it is read."""
    if work.stopped:
        return
    if kept and z.getinfo(name).file_size > _MAX_PART_BYTES:
        raise _PartTooLarge(name)
    parser = expat.ParserCreate(namespace_separator="}")
    parser.buffer_text = True

    # Element starts are counted locally and charged in batches, so one costs a counter step. A batch is due before it
    # is larger than what the guard has left, so the guard still stops on its last unit.
    pending, due, depth = 0, min(_CLOCK_EVERY, work.left) or 1, 0

    def settle() -> bool:
        nonlocal pending, due
        work.take(pending)
        pending, due = 0, min(_CLOCK_EVERY, work.left) or 1
        return not work.stopped

    def refuse(*_: object) -> None:
        raise ValueError(f"{name} declares a DTD")

    def start(tag: str, attrs: dict[str, str]) -> None:
        nonlocal pending, depth
        depth += 1
        if depth > _MAX_XML_DEPTH:
            work.stopped = work.stopped or "too many elements"
            raise _Stop
        pending += 1 + len(attrs)
        if pending >= due and not settle():
            raise _Stop
        reader.start(tag, attrs)

    def end(tag: str) -> None:
        nonlocal depth
        depth -= 1
        reader.end(tag)

    parser.StartDoctypeDeclHandler = refuse
    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.CharacterDataHandler = reader.text
    try:
        with z.open(name) as f:
            while chunk := f.read(1 << 16):
                parser.Parse(chunk, False)
        parser.Parse(b"", True)
    except _Stop:
        pass
    except expat.ExpatError as e:
        raise ET.ParseError(str(e)) from None
    finally:
        settle()


def _sheet_lines(name: str, grid: Grid, merges: Merges, budget: _Budget) -> list[str]:
    """A sheet as `== name ==` and one tab-separated line per non-empty row.

    A merged header cell's value fills the empty cells of its span, so each column below it keeps its header. A merge that
    is alone in its row (a sheet title across the top) stays a single cell: repeating it would only add noise. Every cell a
    merge fills and every empty cell written between filled ones is charged, so a sparse or merge-heavy sheet stays cheap;
    the characters of each line are charged to the output budget, and the sheet ends where it runs out."""
    spread: dict[int, tuple[int, int]] = {}  # row -> first and last filled column
    for (r, c), v in grid.items():
        if v:
            lo, hi = spread.get(r, (c, c))
            spread[r] = (min(lo, c), max(hi, c))
    for (r1, c1), (r2, c2) in merges.items():
        value = grid.get((r1, c1), "")
        lo, hi = spread.get(r1, (c1, c1))
        if not value or c1 <= lo and hi <= c2:
            continue
        if not _fill_merge(grid, r1, c1, r2, c2, value, budget):
            break
    lines = [f"== {name} =="]
    if not budget.work.write(len(lines[0]) + 1):
        return []
    rows: dict[int, list[tuple[int, str]]] = {}
    for (r, c), v in grid.items():
        if v:
            rows.setdefault(r, []).append((c, v))
    first = min((lo for lo, _ in spread.values()), default=0)
    for r in sorted(rows):
        pieces, prev = [], first - 1
        for c, v in sorted(rows[r]):
            empty = c - prev - 1
            # empty cells are charged only while the guard runs: after a stop, rows read before it are still written whole
            # (`write` counts the empty cells too, so the output stays bounded)
            if (empty and not budget.work.stopped and budget.work.take(empty) < empty) or not budget.work.write(empty + len(v) + 1):
                if pieces:
                    lines.append("\t".join(pieces))
                return lines
            pieces.append("\t" * empty + v)
            prev = c
        lines.append("\t".join(pieces))
    return lines


def _fill_merge(grid: Grid, r1: int, c1: int, r2: int, c2: int, value: str, budget: _Budget) -> bool:
    """Write `value` into the empty cells of the merged range; False when the cell budget or the copy budget ran out."""
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            if not budget.take():
                return False
            if not grid.get((r, c)):
                if not budget.work.copy(len(value)):
                    return False
                grid[(r, c)] = value
    return True


def _clean_cell(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


# -- xlsx


def _xlsx_ref(ref: str) -> tuple[int, int] | None:
    """`B3` -> (2, 1); None for anything that is not letters followed by a row number from 1. A row or column past the
    sheet's last one comes back as that bound (out of range for the caller), without reading more digits than needed."""
    m = re.fullmatch(r"([A-Za-z]+)0*([1-9][0-9]*)", ref)
    if not m:
        return None
    col = 0
    for ch in m.group(1)[:4].upper():
        col = col * 26 + ord(ch) - 64
    return min(int(m.group(2)[:8]), _MAX_ROWS + 1) - 1, min(col, _MAX_COLS + 1) - 1


def _xlsx_col_name(col: int) -> str:
    """0 -> `A`, 26 -> `AA`: the letters of a column index."""
    name = ""
    col += 1
    while col:
        col, rest = divmod(col - 1, 26)
        name = chr(65 + rest) + name
    return name


class _SharedStrings:
    """Reads xl/sharedStrings.xml: one string per item, from its direct `t` or the `t` of its rich-text runs (`r`);
    phonetic hints (`rPh`) are left out."""

    def __init__(self) -> None:
        m = f"{_XLSX['m']}}}"
        self.t, self.r = m + "t", m + "r"
        self.out: list[str] = []
        self.parts: list[str] | None = None
        self.depth = 0
        self.parent = ""  # tag of the open element at depth 3
        self.capture = False

    def start(self, tag: str, attrs: dict[str, str]) -> None:
        self.depth += 1
        if self.depth == 2:
            self.parts = []
        elif self.depth == 3:
            self.parent = tag
        self.capture = tag == self.t and (self.depth == 3 or self.depth == 4 and self.parent == self.r)

    def end(self, tag: str) -> None:
        if self.depth == 2:
            self.out.append("".join(self.parts))
            self.parts = None
        self.capture = False
        self.depth -= 1

    def text(self, data: str) -> None:
        if self.capture:
            self.parts.append(data)


class _Styles:
    """Reads xl/styles.xml: the custom number formats and the number format of each cell style (`cellXfs`)."""

    def __init__(self) -> None:
        m = f"{_XLSX['m']}}}"
        self.numfmt, self.cellxfs = m + "numFmt", m + "cellXfs"
        self.custom: dict[int, str] = {}
        self.ids: list[int] = []
        self.depth = 0
        self.state = 0  # 0: before the first cellXfs, 1: in it, 2: after it

    def start(self, tag: str, attrs: dict[str, str]) -> None:
        """A custom format without a usable id is skipped; a cell style without one keeps its place as a plain number."""
        self.depth += 1
        if tag == self.numfmt:
            if (fmt_id := _whole(attrs.get("numFmtId"))) is not None:
                self.custom[fmt_id] = attrs.get("formatCode", "")
        elif self.state == 0 and self.depth == 2 and tag == self.cellxfs:
            self.state = 1
        elif self.state == 1 and self.depth == 3:
            self.ids.append(_whole(attrs.get("numFmtId", "0")) or 0)

    def end(self, tag: str) -> None:
        if self.state == 1 and self.depth == 2:
            self.state = 2
        self.depth -= 1

    def text(self, data: str) -> None:
        pass


class _Starts:
    """Keeps chosen attributes of the elements that match a spec (depth, tag, attribute names); depth 0 is any depth and
    an empty tag any tag. Reads the relations of workbook.xml.rels, and the sheets and options of workbook.xml."""

    def __init__(self, *specs: tuple[int, str, tuple[str, ...]]) -> None:
        self.specs = specs
        self.found: list[list[tuple[str | None, ...]]] = [[] for _ in specs]
        self.depth = 0

    def start(self, tag: str, attrs: dict[str, str]) -> None:
        self.depth += 1
        for (depth, want, names), found in zip(self.specs, self.found):
            if (depth == self.depth or not depth) and (not want or tag == want):
                found.append(tuple(attrs.get(n) for n in names))

    def end(self, tag: str) -> None:
        self.depth -= 1

    def text(self, data: str) -> None:
        pass


def _xlsx_styles(z: zipfile.ZipFile, work: _Work) -> list[str | None]:
    """The kind of each cell style (index = the cell's `s`); empty when the workbook has no readable styles part."""
    if "xl/styles.xml" not in z.namelist():
        return []
    styles = _Styles()
    try:
        _read_part(z, "xl/styles.xml", work, styles, kept=True)
    except (ValueError, TypeError, ET.ParseError):
        return []
    kinds = {i: _format_kind(code) for i, code in styles.custom.items()}  # once per format, however many styles use it
    return [kinds[i] if i in kinds else _XLSX_BUILTIN_KINDS.get(i) for i in styles.ids]


def _format_kind(code: str) -> str | None:
    """What a custom number format shows: "percent", "date", "time", "datetime", or None for a plain number.

    Only the first section counts. An elapsed time ([h], [m], [s]) is a number. Quoted text, escaped characters, other
    [..] parts and padding are ignored; a format with digit placeholders (0 # ?) is a number even if letters remain. A code
    over 255 characters (Excel's own limit) is a plain number, and a bracket part cannot contain `[`, so no pattern here
    backtracks."""
    if len(code) > 255:
        return None
    section = code.split(";")[0]
    if re.search(r"\[(h+|m+|s+)\]", section, re.I):
        return None
    bare = re.sub(r'"[^"]*"|\\.|\[[^\[\]]*\]|_.|\*.', "", section).lower()
    if "%" in bare:
        return "percent"
    if re.search(r"[0#?]", bare):
        return None
    has_date, has_time = bool(re.search(r"[dy]", bare)), bool(re.search(r"[hs]", bare))
    return "datetime" if has_date and has_time else "date" if has_date else "time" if has_time else None


def _xlsx_number(value: str, kind: str | None, date1904: bool) -> str:
    """A numeric cell as shown by its style: a date/time from its serial day number, a percentage, or the tidied number.

    A date before 1900-03-01 (serial below 61) or a negative serial prints as stored; a date-only format drops the time."""
    if kind == "percent":
        return _percent_text(value)
    if kind in ("date", "time", "datetime"):
        try:
            serial = float(value)
            if serial < 0 or (kind != "time" and not date1904 and serial < _FIRST_REAL_SERIAL):
                return _tidy_number(value)
            if kind == "date":
                serial = math.floor(serial)
            base = datetime(1904, 1, 1) if date1904 else datetime(1899, 12, 30)
            return _clock_text(base + timedelta(seconds=round(serial * 86400)), kind)
        except (ValueError, OverflowError):
            pass
    return _tidy_number(value)


@dataclass
class _XlsxContext:
    shared: list[str]
    styles: list[str | None]
    date1904: bool
    budget: _Budget


def _xlsx_cell_value(kind: str | None, style: str | None, v: str | None, inline: str, ctx: _XlsxContext) -> str:
    """A cell's text from its type `t`, style `s`, first `<v>` text and inline-string text."""
    index = _whole(v)
    if kind == "s" and index is not None and index < len(ctx.shared):
        if not ctx.budget.work.copy(len(ctx.shared[index])):  # each use copies the string into the sheet
            raise _Stop
        return ctx.shared[index]
    if kind == "inlineStr":
        return inline
    if not v:
        return ""
    if kind in (None, "n"):
        s = _whole(style) or 0
        return _xlsx_number(v, ctx.styles[s] if s < len(ctx.styles) else None, ctx.date1904)
    return v


class _XlsxSheet:
    """Reads one worksheet cell by cell into a grid and a set of merges.

    A cell without a usable reference takes the column after the previous cell; a cell whose column is taken goes to the
    row's next free column (a cursor that only moves forward), so no cell is overwritten and no search repeats. A cell or
    row past the sheet's last column or row is skipped and noted. A cell costs only its element ends; a row element costs a
    unit of the budget when it gave no filled cell."""

    def __init__(self, ctx: _XlsxContext) -> None:
        m = f"{_XLSX['m']}}}"
        self.on_start = {m + "c": self._start_cell, m + "v": self._start_v, m + "t": self._start_t, m + "row": self._start_row,
                         m + "mergeCell": self._merge}
        self.on_end = {m + "c": self._end_cell, m + "v": self._end_text, m + "t": self._end_text, m + "row": self._end_row}
        self.ctx = ctx
        self.grid: Grid = {}
        self.merges: Merges = {}
        self.last_merge = ""
        self.truncated = False  # a filled cell was past the sheet's bounds
        self.depth = 0
        self.r, self.next_row, self.next_col, self.filled = 0, 0, 0, False
        self.free: dict[int, int] = {}  # row -> first column after every filled one
        self.cell: tuple[str | None, str | None, str | None] | None = None  # reference, type, style of the open cell
        self.cell_depth = 0
        self.v: list[str] | None = None  # text of the cell's first <v>
        self.inline: list[str] = []
        self.capture: list[str] | None = None

    # Elements are dispatched by tag: an element the reader does not use costs one failed look-up.

    def start(self, tag: str, attrs: dict[str, str]) -> None:
        self.depth += 1
        if f := self.on_start.get(tag):
            f(attrs)

    def end(self, tag: str) -> None:
        if f := self.on_end.get(tag):
            f()
        self.depth -= 1

    def text(self, data: str) -> None:
        if self.capture is not None:
            self.capture.append(data)

    def _start_row(self, attrs: dict[str, str]) -> None:
        if self.cell is None:
            given = _whole(attrs.get("r"))
            self.r = min(given, _MAX_ROWS + 1) - 1 if given else self.next_row
            self.next_row, self.next_col, self.filled = self.r + 1, 0, False

    def _end_row(self) -> None:
        if self.cell is None and not self.filled and not self.ctx.budget.take():
            raise _Stop

    def _start_cell(self, attrs: dict[str, str]) -> None:
        if self.cell is None:
            self.cell, self.cell_depth = (attrs.get("r"), attrs.get("t"), attrs.get("s")), self.depth
            self.v, self.inline = None, []

    def _start_v(self, attrs: dict[str, str]) -> None:
        if self.cell is not None and self.depth == self.cell_depth + 1 and self.v is None:
            self.v = self.capture = []

    def _start_t(self, attrs: dict[str, str]) -> None:
        if self.cell is not None:
            self.capture = self.inline

    def _end_text(self) -> None:
        self.capture = None

    def _merge(self, attrs: dict[str, str]) -> None:
        """Keep a merge whose first cell is filled (merges follow the cells in a worksheet). A cell heads at most one merge,
        as in Excel, so a flood of merges costs no more memory than the cells it names."""
        ref = attrs.get("ref") or ""
        if ref == self.last_merge or self.cell is not None:
            return
        self.last_merge = ref
        first, _, last = ref.partition(":")
        a, b = _xlsx_ref(first), _xlsx_ref(last)
        if a and b and a in self.grid and b[0] < _MAX_ROWS and b[1] < _MAX_COLS:
            self.merges.setdefault(a, b)

    def _end_cell(self) -> None:
        if self.cell is None or self.depth != self.cell_depth:
            return
        (ref, kind, style), self.cell = self.cell, None
        v = "".join(self.v) if self.v is not None else None
        value = _clean_cell(_xlsx_cell_value(kind, style, v, "".join(self.inline), self.ctx))
        pos = _xlsx_ref(ref or "")
        col = pos[1] if pos else self.next_col
        r = self.r
        if (r, col) in self.grid:
            col = self.free[r]
        self.next_col = col + 1
        if not value:
            return
        if r >= _MAX_ROWS or col >= _MAX_COLS:
            self.truncated = True
            return
        self.grid[(r, col)] = value  # read one-for-one from the file: its element ends already paid for it
        self.free[r] = max(self.free.get(r, 0), col + 1)
        self.filled = True


def _xlsx_lines(z: zipfile.ZipFile, names: set[str], budget: _Budget, notes: _Notes, lines: list[str]) -> None:
    """Add to `lines` the lines of every listed sheet whose part exists (`names`: the zip's member names), sheet by sheet,
    so a fault in a later sheet keeps the earlier ones. Each sheet entry takes a unit,
    and the list ends when the guard stops. A sheet part that is not well-formed keeps the rows read before the fault and
    gets a note; the other sheets are still read. When no sheet gave a cell, the parse error is raised."""
    work = budget.work
    shared = _SharedStrings()
    if "xl/sharedStrings.xml" in names:
        _read_part(z, "xl/sharedStrings.xml", work, shared, kept=True)
    styles = _xlsx_styles(z, work)
    rels = _Starts((2, "", ("Id", "Target")))
    _read_part(z, "xl/_rels/workbook.xml.rels", work, rels, kept=True)
    targets = {rid: target or "" for rid, target in rels.found[0]}
    m = f"{_XLSX['m']}}}"
    book = _Starts((0, m + "sheet", ("name", f"{_XLSX['r']}}}id")), (2, m + "workbookPr", ("date1904",)))
    _read_part(z, "xl/workbook.xml", work, book, kept=True)
    sheets, options = book.found
    date1904 = bool(options) and (options[0][0] or "").lower() in ("1", "true")
    ctx = _XlsxContext(shared.out, styles, date1904, budget)
    broken: ET.ParseError | None = None
    read_cells = False
    for name, rid in sheets:
        if not work.take():
            break
        target = targets.get(rid, "")
        path = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("xl", target))
        if path not in names:
            continue
        name = name or ""
        budget.hit = budget.left == 0  # nothing left: the sheet is not read at all
        sheet = _XlsxSheet(ctx)
        if not budget.hit:
            try:
                _read_part(z, path, work, sheet)
            except ET.ParseError as e:
                broken = broken or e
                notes.add(f"workbook cut short: {path} is not well-formed")
        read_cells = read_cells or bool(sheet.grid)
        lines += _sheet_lines(name, sheet.grid, sheet.merges, budget) + [""]
        if budget.hit or sheet.truncated or work.stopped:
            notes.add(f"sheet truncated: {name}")
        if work.stopped:
            break
    if broken and not read_cells:
        raise broken


# -- ods


def _ods_date(value: str) -> str:
    """`office:date-value` (`2025-03-04` or `2025-03-04T09:30:00`) as an ISO date, with the time when it has one."""
    try:
        return _clock_text(datetime.fromisoformat(value), "datetime" if "T" in value else "date")
    except ValueError:
        return value


def _ods_time(value: str) -> str:
    """`office:time-value` (`PT18H05M00S`) as `18:05`; rounded seconds carry into the minute. A part of more than 9 digits
    prints as stored: such a number cannot be converted or printed safely."""
    m = re.fullmatch(r"PT(\d{1,9})H(\d{1,9})M(\d{1,9}(?:\.\d{1,9})?)S", value)
    if not m:
        return value
    total = round(int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)))
    hours, rest = divmod(total, 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{hours:02d}:{minutes:02d}" + (f":{seconds:02d}" if seconds else "")


def _ods_value(attrs: dict[str, str], paragraphs: list[str]) -> str:
    """Numbers from their stored value (tidied), dates and times in ISO form, everything else from the shown paragraphs."""
    o = f"{_ODS_OFFICE}}}"
    kind, value = attrs.get(o + "value-type"), attrs.get(o + "value")
    if kind in ("float", "currency") and value is not None:
        return _tidy_number(value)
    if kind == "percentage" and value is not None:
        return _percent_text(value)
    if kind == "date" and attrs.get(o + "date-value"):
        return _ods_date(attrs[o + "date-value"])
    if kind == "time" and attrs.get(o + "time-value"):
        return _ods_time(attrs[o + "time-value"])
    return " ".join(paragraphs).replace("\n", " ").replace("\t", " ").strip()


@dataclass
class _OdsTable:
    """One table being read: its grid and merges, and the open row, cell and paragraph."""

    name: str
    grid: Grid = field(default_factory=dict)
    merges: Merges = field(default_factory=dict)
    truncated: bool = False  # a filled cell was past the sheet's bounds
    r: int = 0  # index of the next row
    row: dict[int, str] | None = None  # filled cells of the open row
    row_repeat: int = 1
    c: int = 0  # index of the next cell in the open row
    cell: dict[str, str] | None = None  # attributes of the open cell
    cell_depth: int = 0
    paragraphs: list[str] = field(default_factory=list)  # finished paragraphs of the open cell
    capture: list[str] | None = None  # text of the open paragraph
    capture_depth: int = 0


class _OdsReader:
    """Reads content.xml table by table. Repeated cells and rows are expanded only when they hold a value, within the
    budget; an empty row costs one unit. A table inside a cell is read as its own small sheet, and its rows are joined
    into the outer cell's text where it sits. Elements are dispatched by tag: one the reader does not use costs one
    failed look-up."""

    def __init__(self, budget: _Budget, notes: _Notes, lines: list[str]) -> None:
        t, x = f"{_ODS_TABLE}}}", f"{_ODS_TEXT}}}"
        self.t, self.x = t, x
        cell, covered = t + "table-cell", t + "covered-table-cell"
        self.on_start = {t + "table": self._start_table, t + "table-row": self._start_row, cell: self._start_cell,
                         covered: self._start_cell, x + "p": self._start_paragraph, x + "h": self._start_paragraph,
                         x + "s": self._space, x + "tab": self._as_space, x + "line-break": self._as_space}
        self.on_end = {t + "table": self._end_table, t + "table-row": self._end_row, cell: self._end_cell, covered: self._end_cell,
                       x + "p": self._end_paragraph, x + "h": self._end_paragraph}
        self.budget, self.notes = budget, notes
        self.lines = lines  # the caller's list: tables already ended stay there when a later part of the file fails
        self.tables: list[_OdsTable] = []
        self.depth = 0

    def start(self, tag: str, attrs: dict[str, str]) -> None:
        self.depth += 1
        if (f := self.on_start.get(tag)) and (self.tables or f == self._start_table):
            f(attrs)

    def end(self, tag: str) -> None:
        if (f := self.on_end.get(tag)) and self.tables:
            f()
        self.depth -= 1

    def text(self, data: str) -> None:
        if self.tables and self.tables[-1].capture is not None:
            self.tables[-1].capture.append(data)

    def _start_table(self, attrs: dict[str, str]) -> None:
        if not self.tables:
            self.budget.hit = False
        self.tables.append(_OdsTable(attrs.get(self.t + "name", "")))

    def _start_row(self, attrs: dict[str, str]) -> None:
        table = self.tables[-1]
        if table.cell is None:
            table.row, table.row_repeat, table.c = {}, _count(attrs.get(self.t + "number-rows-repeated")), 0

    def _start_cell(self, attrs: dict[str, str]) -> None:
        table = self.tables[-1]
        if table.cell is None and table.row is not None:
            table.cell, table.cell_depth, table.paragraphs = attrs, self.depth, []

    def _start_paragraph(self, attrs: dict[str, str]) -> None:
        table = self.tables[-1]
        if table.cell is not None and table.capture is None and self.depth == table.cell_depth + 1:
            table.capture, table.capture_depth = [], self.depth

    def _space(self, attrs: dict[str, str]) -> None:
        if (capture := self.tables[-1].capture) is not None:
            spaces = min(_count(attrs.get(self.x + "c")), _MAX_ODS_SPACES)
            if not self.budget.work.copy(spaces):
                raise _Stop
            capture.append(" " * spaces)

    def _as_space(self, attrs: dict[str, str]) -> None:
        if (capture := self.tables[-1].capture) is not None:
            capture.append(" ")

    def _end_paragraph(self) -> None:
        table = self.tables[-1]
        if table.capture is not None and self.depth == table.capture_depth:
            table.paragraphs.append("".join(table.capture))
            table.capture = None

    def _end_cell(self) -> None:
        table = self.tables[-1]
        if table.cell is None or self.depth != table.cell_depth:
            return
        attrs, table.cell, table.capture = table.cell, None, None
        repeat = _count(attrs.get(self.t + "number-columns-repeated"))
        value = _ods_value(attrs, table.paragraphs)
        if value:
            for col in range(table.c, table.c + repeat):
                if col >= _MAX_COLS:
                    table.truncated = True
                    break
                if col > table.c and (not self.budget.take() or not self.budget.work.copy(len(value))):  # repeats are charged
                    break
                table.row[col] = value
            span_c = _count(attrs.get(self.t + "number-columns-spanned"))
            span_r = _count(attrs.get(self.t + "number-rows-spanned"))
            if (span_c > 1 or span_r > 1) and table.r < _MAX_ROWS and table.c < _MAX_COLS:
                table.merges[(table.r, table.c)] = (min(table.r + span_r, _MAX_ROWS) - 1, min(table.c + span_c, _MAX_COLS) - 1)
        table.c += repeat

    def _end_row(self) -> None:
        table = self.tables[-1]
        if table.row is None or table.cell is not None:
            return
        cells, table.row = table.row, None
        if not cells:
            self.budget.take()
        chars = sum(map(len, cells.values()))
        for k in range(table.row_repeat if cells else 0):
            r = table.r + k
            if r >= _MAX_ROWS:
                table.truncated = True
                break
            if k and not self.budget.work.copy(chars):  # a repeated row copies its text
                break
            granted = len(cells) if k == 0 else self.budget.take(len(cells))
            table.grid.update({(r, col): v for col, v in list(cells.items())[:granted]})
            if granted < len(cells):
                break
        table.r += table.row_repeat

    def _end_table(self) -> None:
        table = self.tables.pop()
        lines = _sheet_lines(table.name, table.grid, table.merges, self.budget)
        if not self.tables:
            self.lines += lines + [""]
            if self.budget.hit or table.truncated or self.budget.work.stopped:
                self.notes.add(f"sheet truncated: {table.name}")
            return
        outer = self.tables[-1]
        outer.truncated |= table.truncated
        text = " ".join(" ".join(filter(None, line.split("\t"))) for line in lines[1:])
        if not text:
            return
        if outer.capture is not None:
            outer.capture.append(" " + text + " ")
        elif outer.cell is not None:
            outer.paragraphs.append(text)
        # a table outside any cell: its text becomes a row of its own (after a stop without a charge, so text read is kept)
        elif outer.r < _MAX_ROWS and (self.budget.work.stopped or self.budget.take()):
            outer.grid[(outer.r, 0)] = text
            outer.r += 1


def sheet_to_text(raw: bytes) -> Converted:
    """Convert an .xlsx or .ods workbook: each sheet under `== <name> ==`, rows tab-separated, numbers tidied, dates in ISO
    form, percentages with `%`. Work is bounded: an oversized workbook or part is refused, a sheet that runs past the cell
    budget is cut short, and the work guard stops the whole conversion, each with a note. A part that is not well-formed
    (a cut download) keeps the sheets and rows read before the fault, with a note; nothing read is "workbook not readable"."""
    notes = _Notes()
    lines: list[str] = []
    try:
        return _sheet_convert(raw, notes, lines)
    except Exception as e:  # last resort: "never raise" must not depend on a list of exception types
        return _salvage(lambda: "\n".join(lines).strip(), list(notes), f"workbook not readable: {_error_name(e)}")


def _sheet_convert(raw: bytes, notes: _Notes, lines: list[str]) -> Converted:
    """The work of `sheet_to_text`; sheet lines go into `lines` as they are read, so the caller can keep them on a fault."""
    try:
        z = zipfile.ZipFile(io.BytesIO(raw))
        size = sum(info.file_size for info in z.infolist())
        if size > _MAX_WORKBOOK_BYTES:
            return Converted(main="", full="", notes=[f"workbook too large: {math.ceil(size / (1024 * 1024))} MB uncompressed"])
        names = set(z.namelist())
        budget = _Budget(_MAX_CELLS, _Work())
        if "xl/workbook.xml" in names:
            _xlsx_lines(z, names, budget, notes, lines)
        elif "content.xml" in names:
            ods = _OdsReader(budget, notes, lines)
            try:
                _read_part(z, "content.xml", budget.work, ods)
            except ET.ParseError:
                if not ods.lines and not any(table.grid for table in ods.tables):
                    raise
                notes.add("workbook cut short: content.xml is not well-formed")
            while ods.tables:  # tables a stopped or broken stream left open
                ods._end_table()
        else:
            return Converted(main="", full="", notes=["not an xlsx or ods workbook"])
    except _PartTooLarge as e:
        return Converted(main="", full="", notes=[f"workbook part too large: {e.args[0]}"])
    except (zipfile.BadZipFile, KeyError, ET.ParseError, ValueError, RecursionError) as e:
        return Converted(main="", full="", notes=[f"workbook not readable: {type(e).__name__}"])
    for note in budget.work.notes():
        notes.add(note)
    main = "\n".join(lines).strip()
    return Converted(main=main, full=main, notes=list(notes))
