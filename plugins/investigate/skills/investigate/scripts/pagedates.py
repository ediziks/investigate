"""The page's own date: when a page says it was published or last changed, with the kind of date and where it came from.

A research answer cites when a page was published or last changed, and a wrong date is worse than no date. So every date
carries its source, and when in doubt the answer is "not stated on the page":

  - A crawl or fetch time is never a publication date. HTTP headers are never read (`Date` is the fetch time); a reading
    service's "Published Time" that equals the fetch day is dropped; an archive's capture time is not a page date (the
    chain labels it separately); a relative time ("3 hours ago", "gisteren", "dün") is not a date.
  - A date after the fetch day is dropped, and so is a placeholder year (before the web, or before PDF existed).
  - One source that gives an update EARLIER than its publication date has a build or deploy stamp as its publication
    date: that publication date is dropped (and the same day from any other source), the update is kept. For JSON-LD the
    pair must sit on one object. Across sources or objects an update earlier than the publication is itself dropped.
  - The day is taken as the page states it: `2026-11-30T23:30:00+01:00` is 2026-11-30, never shifted to another zone.
  - An ambiguous numeric date (`03/04/2026`) is read only when the order is known: a Dutch or Turkish label or page, or a
    British page, is day first; a US page is month first; a number over 12 settles it. Two-digit years are never read.
  - Candidates of one kind from one source that disagree give no date of that kind (a listing page with many dated items,
    a forum page whose meta tags carry the reply dates).
  - JSON-LD dates count only on objects that describe the page itself (an article or a web page), never on a review,
    comment, answer, offer, event, person or organisation.
  - Visible date lines count only when the line starts with one of the labels below and the date is followed by nothing
    but a time, a zone, punctuation, a by-line or a separator. Publication labels count only by the title (the first h1);
    update labels count near the top and at the bottom (a reply further down a thread is not the page's publication).
  - Weak hints (a bare `<time>`, the generic meta keys `date` and `release_date`) only corroborate a date
    another source gives; alone they give nothing.

Order of trust: JSON-LD, meta tags, `<time>` elements, visible date lines, a reading service's header, PDF metadata (from
`pdfinfo`), and last a date in the URL path, which is used only when nothing else gives a date.

Standard library only (plus `pagelib` for the decoded body and page class). Text from a page is data: it decides only which
dates are found; every `source` is a label written here, never text taken from the page.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import urllib.parse
from collections import deque
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Callable, Iterable

import pagelib
from pageconv import SteadyHTMLParser

__all__ = ["PageDate", "page_dates", "published_line"]

Runner = Callable[..., subprocess.CompletedProcess]  # subprocess.run, or a fake in tests
Found = tuple[str, str, str]  # (day, kind, source)

NOT_STATED = "not stated on the page"
_ISO_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
# The kind of a date a reading service states in its own header (`Published Time:`, Exa's `Published:`): never the
# page's publication date, because a service may give its crawl or cache date there.
SERVICE_KIND = "service's date, may be a crawl date"
_KINDS = ("published", "updated", "revision", SERVICE_KIND)


@dataclass(frozen=True)
class PageDate:
    """One date the page states: `day` is ISO (`""` when none), `kind` is `published`, `updated`, `revision` or `""`, and
    `source` says where it came from (`meta article:published_time`, `JSON-LD dateModified`, `visible line "Last updated"`,
    `PDF metadata (creation date)`, `URL`, ...)."""

    day: str
    kind: str
    source: str


# ---- Reading one date from text

# MEASURED: the largest saved page is 1,925,481 bytes (wetten_btw.html); meta tags sit in the head. The bound keeps a
# pathological page (8 MB of "<") from holding the parser for seconds.
_SCAN_CHARS = 3_000_000
_DATE_SPAN = 80  # characters after a label (or of a value) in which the date must start and end
_WEB_FIRST_YEAR = 1991  # the first web page went up in 1991: an earlier web date is a placeholder (1970-01-01, 1900-01-01)
_PDF_FIRST_YEAR = 1993  # PDF 1.0 came out in 1993: an earlier PDF metadata date is a placeholder or a wrong clock

# Month names in English, Dutch and Turkish, full and the common short forms, folded by `_fold` (no two languages disagree).
_MONTH_NAMES = {
    1: "january jan januari ocak oca", 2: "february feb februari şubat şub", 3: "march mar maart mrt mart",
    4: "april apr nisan nis", 5: "may mei mayıs", 6: "june jun juni haziran haz", 7: "july jul juli temmuz tem",
    8: "august aug augustus ağustos ağu", 9: "september sep sept eylül eyl", 10: "october oct oktober okt ekim eki",
    11: "november nov kasım kas", 12: "december dec aralık ara",
}


def _fold(text: str) -> str:
    """Lower case that also folds the Turkish dotted and dotless i, so `MAYIS`, `Mayıs` and `mayis` compare equal. Keeps
    the length of text without `İ` or `ß` unchanged, which is all the callers need (they only read a folded copy)."""
    return text.casefold().replace("\u0307", "").replace("ı", "i")


_MONTHS = {_fold(name): month for month, names in _MONTH_NAMES.items() for name in names.split()}

# Each pattern is anchored (used with .match on at most `_DATE_SPAN` characters) and has only bounded repeats.
_ISO = re.compile(r"((?:19|20)\d\d)([-/.])(\d{1,2})\2(\d{1,2})(?!\d)")
_DAY_NAME_YEAR = re.compile(r"(\d{1,2})(?:st|nd|rd|th)?\.?[ \t\-/]{0,3}([^\W\d_]{3,10})\.?[ \t\-/,]{0,3}((?:19|20)\d\d)(?!\d)")
_NAME_DAY_YEAR = re.compile(r"([^\W\d_]{3,10})\.?[ \t]{1,3}(\d{1,2})(?:st|nd|rd|th)?,?[ \t]{1,3}((?:19|20)\d\d)(?!\d)")
_NUMERIC = re.compile(r"(\d{1,2})([./-])(\d{1,2})\2((?:19|20)\d\d)(?!\d)")


def _day(year: int, month: int, day: int, floor: int = _WEB_FIRST_YEAR) -> str:
    """The ISO day, or "" for an impossible one (30 February, month 13) or one before the year `floor` (a placeholder)."""
    if year < floor:
        return ""
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return ""


def _match_date(text: str, order: str = "") -> tuple[str, int]:
    """(ISO day, end) of a date that starts `text`, or ("", 0). `order` is `dmy` or `mdy` when the order of an all-numeric
    date is known, else "" and an ambiguous numeric date (both numbers 12 or under, and different) is not read. `end` is
    the position after the date in the folded copy of `text`."""
    s = _fold(text[:_DATE_SPAN])
    if m := _ISO.match(s):
        return _day(int(m.group(1)), int(m.group(3)), int(m.group(4))), m.end()
    if (m := _DAY_NAME_YEAR.match(s)) and m.group(2) in _MONTHS:
        return _day(int(m.group(3)), _MONTHS[m.group(2)], int(m.group(1))), m.end()
    if (m := _NAME_DAY_YEAR.match(s)) and m.group(1) in _MONTHS:
        return _day(int(m.group(3)), _MONTHS[m.group(1)], int(m.group(2))), m.end()
    if m := _NUMERIC.match(s):
        a, b, year = int(m.group(1)), int(m.group(3)), int(m.group(4))
        if a > 12 or (b <= 12 and (order == "dmy" or a == b)):
            return _day(year, b, a), m.end()
        if b > 12 or order == "mdy":
            return _day(year, a, b), m.end()
    return "", 0


def _read_date(text: str, order: str = "") -> str:
    """The ISO day of a date that starts `text`, or "" (see `_match_date`)."""
    return _match_date(text, order)[0]


def _value_day(value: object, order: str = "") -> str:
    """The day of a structured value (meta content, JSON-LD, `<time datetime>`): a string that starts with a date."""
    return _read_date(value.strip(), order) if isinstance(value, str) else ""


def _order_of(lang: str) -> str:
    """The order of numeric dates for a page language: day first for Dutch, Turkish and British English, month first for
    US English, unknown otherwise."""
    lang = lang.strip().lower().replace("_", "-")
    if lang.split("-")[0] in ("nl", "tr") or lang in ("en-gb", "en-ie", "en-au", "en-nz"):
        return "dmy"
    return "mdy" if lang == "en-us" else ""


def _agreed(candidates: Iterable[str]) -> str:
    """The one day all candidates share, or "" when there are none or they disagree."""
    days = set(candidates)
    return days.pop() if len(days) == 1 else ""


# ---- The raw HTML: language, meta tags, <time> elements and JSON-LD blocks

# `datepublished` (schema.org's own property, usually itemprop) comes first: it beats the OpenGraph article keys.
_META_PUBLISHED = ("datepublished", "article:published_time", "og:article:published_time", "og:published_time", "published_time",
                   "publishdate", "publish-date", "publish_date", "pubdate", "dc.date.issued", "dcterms.issued", "dcterms.created",
                   "citation_publication_date", "citation_online_date", "citation_date", "parsely-pub-date", "sailthru.date",
                   "article.published", "dc.date")
_META_BEATEN = ("article:published_time", "og:article:published_time")  # set aside when `datepublished` gives a day
_META_UPDATED = ("article:modified_time", "og:article:modified_time", "og:updated_time", "datemodified", "modified_time",
                 "dcterms.modified", "dc.date.modified")
# Often a render time or a product's release date: these only corroborate a day another source gives.
_META_GENERIC = ("date", "release_date")
_META_KEYS = frozenset(_META_PUBLISHED + _META_UPDATED + _META_GENERIC)
_META_VALUES = 100  # values kept per meta key (a forum page repeats dateModified once per post)
_TIMES = 1000  # <time> elements kept


class _Scan(SteadyHTMLParser):
    """Collects what dates are read from: the `<html lang>`, the values of each known meta key, each `<time datetime>`
    with its role (`published`, `updated` or "" for a bare one), and the text of each JSON-LD block."""

    def __init__(self) -> None:
        """An empty scan."""
        super().__init__(convert_charrefs=True)
        self.lang = ""
        self.meta: dict[str, list[str]] = {}
        self.times: list[tuple[str, str]] = []  # (datetime, kind)
        self.ld: list[list[str]] = []
        self._in_ld = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Read the attributes of html, meta, time and script start tags."""
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html" and not self.lang:
            self.lang = a.get("lang", "")[:20]
        elif tag == "meta":
            for attr in ("property", "name", "itemprop"):
                key = a.get(attr, "").strip().lower()
                if key in _META_KEYS and a.get("content"):
                    values = self.meta.setdefault(key, [])
                    if len(values) < _META_VALUES:
                        values.append(a["content"])
        elif tag == "time" and a.get("datetime") and len(self.times) < _TIMES:
            role = a.get("itemprop", "").strip().lower()
            kind = "published" if role == "datepublished" or "pubdate" in a else "updated" if role == "datemodified" else ""
            self.times.append((a["datetime"], kind))
        elif tag == "script":
            self._in_ld = "ld+json" in a.get("type", "").lower()
            if self._in_ld:
                self.ld.append([])

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """A self-closed tag: read like a start tag (a script tag is ignored)."""
        if tag != "script":
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        """Close a JSON-LD block."""
        if tag == "script":
            self._in_ld = False

    def handle_data(self, data: str) -> None:
        """Keep the text of a JSON-LD block."""
        if self._in_ld:
            self.ld[-1].append(data)


def _scan(page: str) -> _Scan:
    """The scan of `page` (its first `_SCAN_CHARS` characters); what was read before broken markup stops the parser is
    kept."""
    scan = _Scan()
    try:
        scan.feed(page[:_SCAN_CHARS])
        scan.close()
    except Exception:  # HTMLParser can trip on broken markup; keep what was read
        pass
    return scan


# JSON-LD: only objects that describe the page itself carry its date.
_ARTICLE_TYPES = frozenset({"Report"})
_NOT_PAGE_TYPES = frozenset({"Review", "Comment", "Answer", "Offer", "Event", "Person", "Organization"})
_PAGE_LINKS = ("@graph", "mainEntity", "mainEntityOfPage")  # where a page object may sit besides the top level
_LD_OBJECTS = 10_000  # objects visited per block (a page with thousands of items says nothing more about itself)


def _type_names(types: object) -> list[str]:
    """The `@type` of a JSON-LD object as a list of names."""
    return [t for t in (types if isinstance(types, list) else [types]) if isinstance(t, str)]


def _page_rank(names: list[str]) -> int | None:
    """0 for an article-like type (any type ending in "Article" or "Posting", such as `BlogPosting` and `LiveBlogPosting`,
    or one of `_ARTICLE_TYPES`), 1 for the web page family (`WebPage` and any type ending in "Page"), None for a type that
    does not describe the page itself."""
    if any(t.endswith(("Article", "Posting")) or t in _ARTICLE_TYPES for t in names):
        return 0
    if any(t == "WebPage" or t.endswith("Page") for t in names):
        return 1
    return None


def _page_objects(blocks: Iterable[str]) -> list[tuple[int, dict]]:
    """(rank, object) for each JSON-LD object that describes the page: found at the top level of a block, in `@graph`, or
    as `mainEntity`/`mainEntityOfPage` of such an object, in page order. A review, comment, answer, offer, event, person or
    organisation and everything under it is never read. A block that is not valid JSON is skipped."""
    found: list[tuple[int, dict]] = []
    for block in blocks:
        try:
            data = json.loads(block)
        except (ValueError, RecursionError):
            continue
        queue, seen = deque([data]), 0
        while queue and seen < _LD_OBJECTS:
            x = queue.popleft()
            seen += 1
            if isinstance(x, list):
                queue.extend(x)
                continue
            if not isinstance(x, dict):
                continue
            names = _type_names(x.get("@type"))
            if any(t in _NOT_PAGE_TYPES for t in names):
                continue
            if (rank := _page_rank(names)) is not None:
                found.append((rank, x))
            for key in _PAGE_LINKS:
                if isinstance(x.get(key), (dict, list)):
                    queue.append(x[key])
    return found


def _json_ld_dates(blocks: list[str], order: str, stamps: set[str]) -> list[Found]:
    """`datePublished` and `dateModified` from the JSON-LD objects that describe the page. Several values of one kind:
    those on the best-ranked type win (article-like, then the web page family); if those still disagree, that kind gives
    no date. An object whose own dateModified came before its own datePublished has a build stamp as datePublished: that
    day goes into `stamps` (the caller drops it as a publication date). Dates from two different objects are never such a
    pair: there the caller's cross-source rule applies (an earlier update is dropped)."""
    out = []
    objects = _page_objects(blocks)
    for _, o in objects:
        published, updated = _value_day(o.get("datePublished"), order), _value_day(o.get("dateModified"), order)
        if published and updated and updated < published:
            stamps.add(published)
    for key, kind in (("datePublished", "published"), ("dateModified", "updated")):
        ranked = [(rank, day) for rank, o in objects if (day := _value_day(o.get(key), order))]
        if ranked:
            best = min(rank for rank, _ in ranked)
            if day := _agreed(d for rank, d in ranked if rank == best):
                out.append((day, kind, f"JSON-LD {key}"))
    return out


def _meta_dates(meta: dict[str, list[str]], order: str) -> tuple[list[Found], list[Found]]:
    """(dates, hints) from meta tags. Every readable value of every key of a kind is collected; when they disagree, meta
    gives no date of that kind, except that `datepublished` beats the OpenGraph article keys when both give a day. The
    source names the first key in list order that gave the day. The generic keys are only hints (see `_corroborated`)."""
    def days_of(keys: Iterable[str]) -> list[tuple[str, str]]:
        """(key, day) for every readable value of `keys`, in key order."""
        return [(key, day) for key in keys for value in meta.get(key, []) if (day := _value_day(value, order))]

    out = []
    published = days_of(_META_PUBLISHED)
    if any(key == "datepublished" for key, _ in published):
        published = [p for p in published if p[0] not in _META_BEATEN]
    for found, kind in ((published, "published"), (days_of(_META_UPDATED), "updated")):
        if day := _agreed(d for _, d in found):
            out.append((day, kind, f"meta {found[0][0]}"))
    hints = [(day, "published", f"meta {key}") for key, day in days_of(_META_GENERIC)]
    return out, hints


def _time_dates(times: list[tuple[str, str]], order: str) -> tuple[list[Found], list[Found]]:
    """(dates, hints) from `<time datetime>` elements. Marked ones (itemprop or pubdate) count by their role, when the
    marked ones of a kind agree. When none is marked, the bare ones are only hints that may corroborate another source."""
    marked = [(day, kind) for value, kind in times if kind and (day := _value_day(value, order))]
    if marked:
        return [(day, kind, "<time datetime>") for kind in ("published", "updated")
                if (day := _agreed(d for d, k in marked if k == kind))], []
    return [], [(day, "published", "<time datetime>") for value, _ in times if (day := _value_day(value, order))]


# ---- Visible date lines near the top or the bottom of the main text

# (label as shown in the source, kind, language). Longer labels come first so "Last updated on" wins over "Last updated".
_LABELS = sorted([
    ("This page was last edited on", "revision", "en"), ("Page Last Reviewed or Updated", "updated", "en"),
    ("Last updated on", "updated", "en"), ("Last updated", "updated", "en"), ("Last modified on", "updated", "en"),
    ("Last modified date", "updated", "en"), ("Last modified", "updated", "en"), ("Updated on", "updated", "en"),
    ("Updated", "updated", "en"),
    ("First published", "published", "en"), ("Published on", "published", "en"), ("Published", "published", "en"),
    ("Posted on", "published", "en"),
    ("Laatste update", "updated", "nl"), ("Laatst bijgewerkt op", "updated", "nl"), ("Laatst bijgewerkt", "updated", "nl"),
    ("Bijgewerkt op", "updated", "nl"), ("Laatst gewijzigd op", "updated", "nl"), ("Laatst gewijzigd", "updated", "nl"),
    ("Gepubliceerd op", "published", "nl"), ("Gepubliceerd", "published", "nl"), ("Publicatiedatum", "published", "nl"),
    ("Son güncelleme tarihi", "updated", "tr"), ("Son güncelleme", "updated", "tr"), ("Güncelleme tarihi", "updated", "tr"),
    ("Güncelleme", "updated", "tr"), ("Yayınlanma Tarihi", "published", "tr"), ("Yayımlanma Tarihi", "published", "tr"),
    ("Yayın Tarihi", "published", "tr"),
], key=lambda label: -len(label[0]))
_FOLDED_LABELS = [(_fold(text), text, kind, lang) for text, kind, lang in _LABELS]

_TOP_LINES = 40  # GUESS: non-list lines from the top that count as the top for update labels
_TOP_AFTER_H1 = 1500  # GUESS: characters after the end of the first h1 that still count as the top for update labels
_TOP_MAX = 8000  # GUESS: no line further down than this counts as the top, however many list lines came before
# Publication labels count only by the title: up to this many characters after the end of the first h1. MEASURED:
# publication lines start 176 to 222 characters after the h1's end on douane_nl and govuk_rates (direct and archive). A
# reply on a short thread sits further down (a first post is rarely under 500).
_PUBLISHED_AFTER_TITLE = 500
_TITLE_LINES = 5  # GUESS: with no h1, the first non-list lines that count as by the title (a PDF's head)
_BOTTOM_CHARS = 2000  # GUESS: characters from the end that count as the bottom (measured: date lines 82 to 842 from the end)
_LINE_MAX = 200  # a longer line is prose, not a date line
_LEAD = re.compile(r"[\s>*_#•·|\-]{0,10}")  # bullets and markdown marks before a label
_AFTER_LABEL = re.compile(r"[\s:*_\-–—|,.]{0,10}")  # separators between a label and its date
_LIST_LINE = re.compile(r"\s{0,10}(?:[-*+•]|\d{1,3}\.)\s")
_SERVICE_HEADER_LINE = re.compile(r"(?:Title|URL Source|URL|Published Time|Published|Author|Number of Pages|Warning|Markdown Content):")
_SERVICE_HEAD_LINES = 15  # a service's header block sits in its first lines
_BETWEEN_LABELS = " \t,;"  # what may stand between a date and the next label on the same line
# What may follow a date on a date line (folded text): a time with a zone, punctuation, then the end, a new sentence after
# a full stop, a by-line, or a separator. Other words mean the date belongs to prose ("Updated 3 November 2026 vote ...").
_TAIL = re.compile(
    r"[ \t,]{0,5}(?:\(?[ \t]{0,3}(?:(?:at|om|saat|um)[ \t]{1,3})?\d{1,2}[:.]\d{2}(?:[:.]\d{2})?(?:[ \t]{0,3}[ap]\.?m\.?)?"
    r"(?:[ \t]{0,3}[a-z]{2,5}(?:[+-]\d{1,2}(?::?\d{2})?)?)?[ \t]{0,3}\)?)?[ \t]{0,3}(?:\([a-z]{2,5}\))?[.,;:!]{0,3}"
    r"(?:$|(?<=\.)[ \t]|[ \t]{1,3}(?:by|door|tarafından)\b|[ \t]{0,3}[-–—|·•])")


def _window(main: str, h1_end: int) -> dict[int, str]:
    """For the lines of `main` near its top or its bottom: line index -> "title" (by the title: where a publication label
    counts), "top" or "bottom" (top wins on a short page). By the title means up to `_PUBLISHED_AFTER_TITLE` characters
    past the end of the first h1; with no h1, the first `_TITLE_LINES` non-list lines."""
    lines = main.split("\n")
    anchor = h1_end if h1_end > 0 else -1
    picked: dict[int, str] = {}
    offset, plain = 0, 0
    for i, line in enumerate(lines):
        if offset < _TOP_MAX and (offset < anchor + _PUBLISHED_AFTER_TITLE if anchor >= 0 else plain < _TITLE_LINES):
            picked[i] = "title"
        elif offset < _TOP_MAX and (plain < _TOP_LINES or offset < h1_end + _TOP_AFTER_H1):
            picked[i] = "top"
        elif offset >= len(main) - _BOTTOM_CHARS:
            picked[i] = "bottom"
        if line.strip() and not _LIST_LINE.match(line):
            plain += 1
        offset += len(line) + 1
    return picked


def _label_at(text: str) -> tuple[tuple[str, str, str, str], str] | None:
    """(label, the text after it and its separators) when `text` starts (after bullets) with a label as a whole word."""
    start = _LEAD.match(text).end()
    for label in _FOLDED_LABELS:
        if text.startswith(label[0], start):
            rest = text[start + len(label[0]):]
            if rest[:1].isalpha():
                return None  # "Updatedness", "Published Time": a longer word, not this label
            return label, rest[_AFTER_LABEL.match(rest).end():]
    return None


def _date_line(lines: list[str], i: int, page_order: str) -> list[Found]:
    """(day, kind, label) for each label on line `i` that is followed by a date. The line is split at "|" (a table row, a
    "Published ... | Updated ..." line); in one part a second label may follow the first date ("Published 4 May 2026,
    updated 6 May 2026"). A label alone takes the date that starts the next part, or for the last part the next non-empty
    line. After the date only `_TAIL` may follow. Dutch and Turkish labels read numeric dates day first."""
    if len(lines[i]) > _LINE_MAX:
        return []
    parts = _fold(lines[i]).split("|")
    hits = []
    for n, part in enumerate(parts):
        text = part
        while text and (at := _label_at(text)):
            (_, shown, kind, lang), rest = at
            if not rest.strip():
                following = parts[n + 1:n + 2] or [_fold(x) for x in lines[i + 1:i + 3] if x.strip()][:1]
                rest = following[0].strip() if following else ""
            day, end = _match_date(rest, "dmy" if lang in ("nl", "tr") else page_order)
            if not day:
                break
            tail = rest[end:]
            after = tail.lstrip(_BETWEEN_LABELS)
            if after and _label_at(after):
                hits.append((day, kind, shown))
                text = after
                continue
            if _TAIL.match(tail):
                hits.append((day, kind, shown))
            break
    return hits


def _visible_dates(main: str, h1_end: int, order: str, service: bool) -> list[Found]:
    """Labelled date lines near the top or the bottom of the main text: publication labels only by the title (a reply
    further down a thread has its own "Posted on"), update and revision labels anywhere near the top or at the bottom. Per
    kind, lines that disagree give no date. A service's own header lines are not page text."""
    lines = main.split("\n")
    if service:
        lines = ["" if n < _SERVICE_HEAD_LINES and _SERVICE_HEADER_LINE.match(line) else line for n, line in enumerate(lines)]
    found: dict[str, dict[str, str]] = {}  # kind -> day -> first label
    for i, where in _window("\n".join(lines), h1_end).items():
        for day, kind, shown in _date_line(lines, i, order):
            if where == "title" or kind != "published":
                found.setdefault(kind, {}).setdefault(day, shown)
    return [(next(iter(days)), kind, f'visible line "{next(iter(days.values()))}"') for kind, days in found.items() if len(days) == 1]


# ---- A reading service's header, PDF metadata and the URL path

_SERVICE_DATE = re.compile(r"(Published Time|Published):[ \t]{0,10}(.{1,80})")


def _service_dates(text: str) -> list[Found]:
    """The date in a reading service's header block: the service's own date (`SERVICE_KIND`), never printed as the
    publication date: a service may give its crawl or cache date there (Exa's `Published:` line as well as Jina's
    `Published Time:`)."""
    head = text.split("\n", _SERVICE_HEAD_LINES)[:_SERVICE_HEAD_LINES]
    for line in head:
        if m := _SERVICE_DATE.match(line):
            label, value = m.group(1), m.group(2).strip()
            day = _read_date(value)
            return [(day, SERVICE_KIND, f'service header "{label}"')] if day else []
    return []


_PDFINFO_TIMEOUT = 30  # seconds; pdfinfo reads only the document information, so this is generous
_PDF_DATE = re.compile(r"(CreationDate|ModDate):[ \t]{0,40}(?:D:)?((?:19|20)\d\d)(\d\d)(\d\d)", re.M)


def _pdf_dates(raw: bytes, run: Runner, notes: list[str]) -> list[Found]:
    """CreationDate (as the weakest kind of publication date) and ModDate from `pdfinfo -rawdates`, read as written (the
    raw form is never shifted to the local zone). A missing or failing program gives no date; a missing or stuck one adds
    a note to `notes` (the caller's own list)."""
    path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(raw)
            path = Path(tmp.name)
        result = run(["pdfinfo", "-rawdates", str(path)], capture_output=True, timeout=_PDFINFO_TIMEOUT)
        out = result.stdout.decode("utf-8", "replace") if isinstance(result.stdout, bytes) else str(result.stdout or "")
    except FileNotFoundError:
        notes.append("pdfinfo not installed: no PDF metadata dates")
        return []
    except subprocess.TimeoutExpired:
        notes.append("pdfinfo timed out: no PDF metadata dates")
        return []
    except Exception:
        return []
    finally:
        if path:
            path.unlink(missing_ok=True)
    found = {}
    for m in _PDF_DATE.finditer(out):
        if day := _day(int(m.group(2)), int(m.group(3)), int(m.group(4)), floor=_PDF_FIRST_YEAR):
            found.setdefault(m.group(1), day)
    out_dates = []
    if "CreationDate" in found:
        out_dates.append((found["CreationDate"], "published", "PDF metadata (creation date)"))
    if "ModDate" in found:
        out_dates.append((found["ModDate"], "updated", "PDF metadata (modification date)"))
    return out_dates


# The date must be followed by more of the path (a slug or a segment): a path that ends in a date names a version or a
# day's listing (`/BWBR0002629/2026-01-01` is the law as in force from that day), not the page's publication.
_URL_DATE = re.compile(r"/((?:19|20)\d\d)[/-]([A-Za-z]{3}|\d{1,2})[/-](\d{1,2})(?=[/-][^/?#])")


def _url_dates(url: str) -> list[Found]:
    """A date in the URL path (`/2026/11/30/slug`, `/2024/Dec/31/slug`) with a plausible year (from `_WEB_FIRST_YEAR`),
    month and day."""
    m = _URL_DATE.search(urllib.parse.urlsplit(url).path)
    if not m:
        return []
    month = _MONTHS.get(_fold(m.group(2)), 0) if m.group(2).isalpha() else int(m.group(2))
    day = _day(int(m.group(1)), month, int(m.group(3)))
    return [(day, "published", "URL")] if day else []


# ---- The dates of a page


def _fetch_day(fetched_day: object) -> str:
    """The fetch day as ISO; today when it is missing or not a day."""
    try:
        return date.fromisoformat(str(fetched_day)[:10]).isoformat()
    except ValueError:
        return date.today().isoformat()


def _stage(collect: Callable[[], object], empty: object = ()) -> object:
    """One source class's result; a fault in one class loses only that class (page_dates never raises)."""
    try:
        return collect()
    except Exception:
        return empty


def _consistent(dates: list[Found], stamps: set[str]) -> list[Found]:
    """One source's dates with an inverted pair resolved: an update earlier than the publication date from the SAME source
    means the publication date is a build or deploy stamp, so it is dropped (and its day added to `stamps`)."""
    published = [d for d in dates if d[1] == "published"]
    updates = [d for d in dates if d[1] != "published"]
    if published and any(d[0] < published[0][0] for d in updates):
        stamps.add(published[0][0])
        return updates
    return dates


def _corroborated(hints: list[Found], found: list[Found]) -> list[Found]:
    """The hints whose day and kind another source already gives (a hint alone is never a date)."""
    given = {(day, kind) for day, kind, _ in found}
    return [h for h in hints if (h[0], h[1]) in given]


def page_dates(f: pagelib.Fetched, converted: object, fetched_day: str, run: Runner = subprocess.run,
               notes: list[str] | None = None) -> list[PageDate]:
    """The dates the page states, in order of trust: JSON-LD, meta tags, `<time>` elements, visible date lines near the top
    or the bottom of the main text, a reading service's header (dropped when it equals the fetch day: a crawl time), PDF
    metadata (`pdfinfo`, run by `run`), corroborating hints, and a date in the URL path only when nothing else gave one.
    Dates after `fetched_day` and placeholder years are dropped; a source whose update is earlier than its publication date
    loses that publication date; an update earlier than the first remaining publication date is dropped. Inputs are never
    changed: when `notes` is a list, a missing or stuck `pdfinfo` is reported there. Never raises."""
    try:
        return _page_dates(f, converted, fetched_day, run, notes if isinstance(notes, list) else [])
    except Exception:  # last resort: "never raise" must not depend on a list of exception types
        return []


def _page_dates(f: pagelib.Fetched, converted: object, fetched_day: str, run: Runner, notes: list[str]) -> list[PageDate]:
    """The work of `page_dates`."""
    if not isinstance(f, pagelib.Fetched):
        return []
    today = _fetch_day(fetched_day)
    kind = pagelib.page_class(f)
    service = f.route not in ("direct", "archive")
    url = f.url if isinstance(f.url, str) else ""
    main = getattr(converted, "main", "")
    main = main if isinstance(main, str) else ""
    facts = getattr(converted, "facts", {})
    h1_end = facts.get("first_h1_end", 0) if isinstance(facts, dict) else 0
    h1_end = h1_end if isinstance(h1_end, int) and not isinstance(h1_end, bool) and h1_end >= 0 else 0
    # One (dates, resolved) pair per source class, in order of trust; resolved means the source already resolved its own
    # inverted pairs (JSON-LD does so per object).
    sources: list[tuple[list[Found], bool]] = []
    hints: list[Found] = []
    stamps: set[str] = set()
    order = ""
    if kind == "html":
        scan = _scan(pagelib.body_text(f))
        order = _order_of(scan.lang)
        sources.append((list(_stage(lambda: _json_ld_dates(["".join(parts) for parts in scan.ld], order, stamps))), True))
        meta, meta_hints = _stage(lambda: _meta_dates(scan.meta, order), ([], []))
        times, time_hints = _stage(lambda: _time_dates(scan.times, order), ([], []))
        sources += [(list(meta), False), (list(times), False)]
        hints += list(meta_hints) + list(time_hints)
    sources.append((list(_stage(lambda: _visible_dates(main, h1_end, order, service))), False))
    if service and kind in ("text", "html"):
        sources.append(([d for d in _stage(lambda: _service_dates(pagelib.body_text(f))) if d[0] < today], False))
    if kind == "pdf":
        sources.append((list(_stage(lambda: _pdf_dates(f.raw, run, notes))), False))
    found = []
    for dates, resolved in sources:
        dates = [d for d in dates if d[0] <= today]
        found += dates if resolved else _consistent(dates, stamps)
    found = [d for d in found if not (d[1] == "published" and d[0] in stamps)]
    found += _corroborated([h for h in hints if h[0] <= today and h[0] not in stamps], found)
    if not found:
        found = [d for d in _stage(lambda: _url_dates(url)) if d[0] <= today]
    published = next((day for day, k, _ in found if k == "published"), "")
    found = [d for d in found if not (published and d[1] != "published" and d[0] < published)]
    return [PageDate(*d) for d in dict.fromkeys(found)]


def published_line(dates: object) -> str:
    """The text after `published: `: `"<day> (<kind>; from <source>)"` for the best date (the first publication date, else
    the first date), plus `"; updated <day> (from <source>)"` for the first later update or revision; `"not stated on the
    page"` when there is no usable date. Never invents and never raises."""
    try:
        usable = [d for d in dates if isinstance(d, PageDate) and d.kind in _KINDS and _ISO_DAY.fullmatch(str(d.day))] \
            if isinstance(dates, list) else []
    except Exception:
        usable = []
    if not usable:
        return NOT_STATED
    best = next((d for d in usable if d.kind == "published"), usable[0])
    line = f"{best.day} ({best.kind}; from {best.source})"
    later = next((d for d in usable if d.kind in ("updated", "revision") and d.day > best.day), None)
    return line + (f"; updated {later.day} (from {later.source})" if later else "")
