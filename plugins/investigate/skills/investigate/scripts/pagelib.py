"""Page reader library: the converters (re-exported from `pageconv`) and the logic around a fetched page.

Standard library only. Text from a page is data: nothing in it is executed or followed. The failure rule only detects a
bot check, consent wall, login or paywall; nothing here tries to get past one.

Sections:
  - Converters       `Converted`, `html_to_text`, `pdf_to_text`, `sheet_to_text`, kept in `pageconv.py` and re-exported
                     here so every caller uses `pagelib.<name>`
  - Fetched result   `Fetched` (one route's raw reply), `page_class` (html, pdf, spreadsheet, text or binary) and
                     `body_text` (the body decoded by its byte order mark or declared charset)
  - Failure rule     `Verdict`, `judge_result` (does the result hold the page, or an error, wall, shell, service message,
                     junk or scan?) and `refuses_scripts` (may a live service route still be tried?)
  - Routes           `Route`, `ROUTES`: how one URL is fetched (`direct`, `jina`, `parallel`, `exa`, `archive`)
                     and `archive_state` (what the archive's capture list says: a dated copy, a move or a removal)
  - Chain            `load_routes` (the route order per page class, read from the data file `routes.tsv`), `Read` and
                     `read` (direct first; fallbacks when it failed; labelled copies last, and copies only for a refusal)

Network and proxies: a direct read (and first_reply.py) never reaches a private or local address and uses no proxy: no
`http_proxy`/`HTTPS_PROXY` variable and no system proxy setting (`_opener`), because a proxy resolves names out of reach
of the address check. On a network where only a proxy reaches the internet, direct reads therefore fail; the fixed-host
services, the reading service (r.jina.ai) and the archive (web.archive.org), use the environment's and the system's proxy
(`_service_opener`) and still work there, so the chain falls back to them.
"""

from __future__ import annotations

import codecs
import http.client
import io
import ipaddress
import itertools
import json
import re
import socket
import subprocess
import tempfile
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Callable, Optional, Tuple

from pageconv import NEXT_PAGE_NOTE, Converted, html_to_text, pdf_to_text, sheet_to_text

__all__ = ["Converted", "html_to_text", "pdf_to_text", "sheet_to_text", "Fetched", "page_class", "body_text", "Verdict", "judge_result",
           "refuses_scripts", "refusal", "refusing_status", "REDIRECT_LOOP", "REDIRECT_CHECK", "Route", "ROUTES", "direct", "jina", "parallel", "exa", "archive", "BUILTIN_ROUTES",
           "ArchiveState", "archive_state", "RouteTable", "load_routes", "Read", "read", "ConversionStopped", "Converter",
           "SKIPPED", "ROUTE_SECONDS"]


# ---- Fetched result


@dataclass
class Fetched:
    """One route's reply as it came: `status` is the HTTP status (0 = no reply), `headers` have lower-case keys, `raw` is
    the body, `route` names the route (direct, archive, jina, ...) and `error` what went wrong before a reply came."""

    url: str
    status: int
    headers: dict[str, str]
    raw: bytes
    route: str
    error: str = ""


_MAX_GUNZIP_BYTES = 64 * 1024 * 1024  # GUESS: a gzip reply is unpacked up to this size; a larger one is refused, not cut
_ODS_MIMETYPE = b"application/vnd.oasis.opendocument.spreadsheet"
# A comment's body cannot hold "-->", so a run of comments has one parse only (a lazy `.*?` there backtracks exponentially).
_HTML_START = re.compile(rb"^\s*(?:<\?xml[^>]*>\s*)?(?:<!--(?:[^-]|-(?!->))*-->\s*)*<(?:!doctype\s+html|html|head|body)\b", re.I)
_BINARY_TYPES = ("image/", "audio/", "video/", "font/", "application/octet-stream", "application/zip", "application/gzip")
_UTF16_BOMS = (b"\xff\xfe", b"\xfe\xff")
_BINARY_CONTROLS = 0.1  # GUESS: share of control bytes in the first 4 KB above which a reply is binary
_UTF16_HEAD = 8192  # bytes of a UTF-16 body decoded for the class checks (they look at the first 4 KB of text)
# Decoding a body: a byte order mark, else the declared charset (header, then an HTML page's own <meta>), else strict UTF-8,
# else a <meta> later in the head, else windows-1252 (what browsers use for an undeclared Western page).
_BOMS = ((b"\xef\xbb\xbf", "utf-8-sig"), (b"\xff\xfe", "utf-16"), (b"\xfe\xff", "utf-16"))
_META_HEAD = 4096  # GUESS: bytes of an HTML page searched for a <meta> charset (browsers look at 1,024; some pages put it later)
# MEASURED: a saved real page declares its charset at byte 73,371. When the bytes are not UTF-8, the head is searched up to
# `</head>` but never past this many bytes (a GUESS well above that page).
_META_LATE = 200_000
_HEAD_END = re.compile(rb"</head\b", re.I)
# The quote is optional and the spaces around it may not overlap (`\s*["']?\s*` backtracks quadratically on a run of spaces).
_HEADER_CHARSET = re.compile(r"charset\s*=\s*(?:[\"']\s*)?([\w.:-]+)", re.I)
_META_CHARSET = re.compile(rb"<meta\b[^<>]*?charset\s*=\s*(?:[\"']\s*)?([\w.:-]+)", re.I)  # <meta charset> and http-equiv
# Labels browsers read as a wider code page (the WHATWG encoding standard): same characters, plus more byte values.
_WIDER = {"iso8859-1": "cp1252", "iso8859-9": "cp1254", "ascii": "cp1252", "gb2312": "gbk"}
# Web labels Python does not know under that name (the WHATWG encoding standard).
_WEB_ALIASES = {"x-sjis": "shift_jis", "x-mac-roman": "mac-roman", "iso-8859-8-i": "iso8859-8", "unicode-1-1-utf-8": "utf-8"}
# The Python codecs that web encoding labels name: a label for any other codec (unicode_escape, idna, rot13, base64, cp037,
# utf-32, ...) is an unknown label, never a way to make the decoder run a Python-only transformation.
_WEB_CODECS = frozenset({"utf-8", "utf-16", "utf-16-le", "utf-16-be", "ascii", "shift_jis", "cp932", "euc_jp", "gbk", "gb2312",
                         "gb18030", "big5", "big5hkscs", "euc_kr", "cp949", "koi8-r", "koi8-u", "mac-roman"}
                        | {f"cp{n}" for n in range(1250, 1259)} | {f"iso8859-{n}" for n in (*range(1, 12), 13, 14, 15, 16)})


def _headers(f: Fetched) -> dict[str, str]:
    """The reply's headers with lower-case names and string values (a missing value is empty), whatever the caller passed."""
    return {str(k).lower(): "" if v is None else str(v) for k, v in (f.headers or {}).items()}


def _gunzip(f: Fetched) -> bool:
    """Replace a gzip body (`1f 8b`) by its unpacked bytes. A body that unpacks past `_MAX_GUNZIP_BYTES` is left packed
    and gets an error, so it fails as a whole instead of being read cut; so does a body packed twice (a second call would
    unpack it again and see other bytes than the converter did). A broken stream keeps what unpacked. False when the body
    stays unreadable."""
    if f.raw[:2] != b"\x1f\x8b":
        return True
    unpack = zlib.decompressobj(wbits=31)
    try:
        out = unpack.decompress(f.raw, _MAX_GUNZIP_BYTES + 1)
    except zlib.error:
        out = b""
    if len(out) > _MAX_GUNZIP_BYTES:
        f.error = f.error or f"gzip reply over {_MAX_GUNZIP_BYTES} bytes unpacked"
        return False
    if not out:
        return False
    if out[:2] == b"\x1f\x8b":
        f.error = f.error or "gzip reply packed twice"
        return False
    f.raw = out
    return True


def _is_workbook(raw: bytes) -> bool:
    """True when the zip's member names are those of an .xlsx (`xl/workbook.xml`) or an .ods (`content.xml` and the
    spreadsheet `mimetype`); a zip that only mentions those names in a file's content is not a workbook."""
    try:
        z = zipfile.ZipFile(io.BytesIO(raw))
        names = set(z.namelist())
        if "xl/workbook.xml" in names:
            return True
        return "content.xml" in names and "mimetype" in names and z.getinfo("mimetype").file_size <= 100 \
            and z.read("mimetype").strip() == _ODS_MIMETYPE
    except Exception:  # a broken zip of any kind is not a readable workbook
        return False


def _looks_binary(head: bytes) -> bool:
    """True when the first bytes hold a NUL or many other control characters: not text in any charset a page uses."""
    if not head:
        return False
    controls = sum(1 for b in head if b < 9 or 13 < b < 32)
    return b"\x00" in head or controls > _BINARY_CONTROLS * len(head)


def page_class(f: Fetched) -> str:
    """The class of a reply: `html`, `pdf`, `spreadsheet`, `text` or `binary`, from the first bytes and the content type,
    never from the URL. The first bytes win over the content type (a PDF sent as text/html is a PDF; an HTML error page
    sent as application/pdf is HTML). A gzip body is unpacked first and `f.raw` replaced by the unpacked bytes, so a caller
    converts what was classed. UTF-16 text with a byte order mark is classed by its decoded first part; `f.raw` stays."""
    if not _gunzip(f):
        return "binary"
    raw, ctype = f.raw, _headers(f).get("content-type", "").lower()
    if raw[:2] in _UTF16_BOMS:
        raw = raw[:_UTF16_HEAD].decode("utf-16", "replace").encode("utf-8")
    if raw[:1024].lstrip()[:5] == b"%PDF-":
        return "pdf"
    if raw[:4] == b"PK\x03\x04":
        return "spreadsheet" if _is_workbook(raw) else "binary"
    if _looks_binary(raw[:4096]):
        return "binary"
    if "html" in ctype or _HTML_START.match(raw[:3000].lstrip(b"\xef\xbb\xbf")):
        return "html"
    if ctype.startswith(_BINARY_TYPES):
        return "binary"
    return "text"


def _codec(label: str, in_page: bool) -> str | None:
    """The Python codec for a web charset label, or None for an unknown one (a name Python knows but the web does not
    counts as unknown, see `_WEB_CODECS`). A page cannot declare UTF-16 from inside (its bytes are then ASCII-compatible),
    so such a <meta> label means UTF-8, as in browsers."""
    label = label.strip().lower()
    try:
        name = codecs.lookup(_WEB_ALIASES.get(label, label)).name
    except LookupError:
        return None
    if name not in _WEB_CODECS:
        return None
    if in_page and name.startswith("utf-16"):
        return "utf-8"
    return _WIDER.get(name, name)


def _strict(raw: bytes, codec: str | None) -> str | None:
    """`raw` decoded by `codec`, or None when the codec is missing, not a text codec, or does not fit the bytes."""
    if not codec:
        return None
    try:
        return raw.decode(codec)
    except (LookupError, ValueError):  # UnicodeError is a ValueError; a bytes-to-bytes codec is a LookupError here
        return None


def _meta_text(raw: bytes, head: bytes) -> str | None:
    """`raw` decoded by the first `<meta>` charset declaration in `head`, or None (no declaration, an unknown label, or
    bytes that do not fit it)."""
    if m := _META_CHARSET.search(head):
        return _strict(raw, _codec(m.group(1).decode("ascii", "replace"), in_page=True))
    return None


def body_text(f: Fetched) -> str:
    """The body as text, decoded by (1) a byte order mark (UTF-8, UTF-16 LE or BE), else (2) the charset of the
    content-type header, else (3) for HTML a `<meta charset>` or `http-equiv` declaration in the first `_META_HEAD` bytes,
    else (4) UTF-8 when the bytes decode strictly, else (5) for HTML such a declaration later in the head (up to `</head>`,
    at most `_META_LATE` bytes; a real page put it at byte 73,371), else (6) windows-1252. An unknown charset, or one the
    bytes do not fit, falls through to the next step; so does a UTF-16 header over bytes without a NUL (ASCII-compatible
    text is not UTF-16). Only the last step replaces what it cannot decode, so this never raises. A gzip body is unpacked
    first (by `page_class`)."""
    kind = page_class(f)
    raw = f.raw
    for bom, codec in _BOMS:
        if raw.startswith(bom) and (text := _strict(raw, codec)) is not None:
            return text
    if m := _HEADER_CHARSET.search(_headers(f).get("content-type", "")):
        codec = _codec(m.group(1), in_page=False)
        if codec and not (codec.startswith("utf-16") and b"\x00" not in raw):
            if (text := _strict(raw, codec)) is not None:
                return text
    if kind == "html" and (text := _meta_text(raw, raw[:_META_HEAD])) is not None:
        return text
    if (text := _strict(raw, "utf-8")) is not None:
        return text
    if kind == "html":
        end = m.start() if (m := _HEAD_END.search(raw, 0, _META_LATE)) else _META_LATE
        if (text := _meta_text(raw, raw[:end])) is not None:
            return text
    return raw.decode("cp1252", "replace")


# Left out of both sides when text is compared folded (never of a printed line): bidi controls and zero-width characters.
_FOLD_INVISIBLE = re.compile(r"[\u061c\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]")


def fold_text(text: str) -> str:
    """`text` folded for searching (`read_url.py --find`, `thread.py --find`): Unicode NFKD with the combining marks
    removed, bidi and zero-width marks removed, case-folded, and the dotless `ı` read as `i`, so `İ`, `I`, `i` and `ı`
    meet, `ë` meets `e`, `ĳ` meets `ij` and `ß` meets `ss`. Only for comparing; the printed line is the original."""
    if text.isascii():
        return text.casefold()
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    return _FOLD_INVISIBLE.sub("", text).casefold().replace("ı", "i")


# ---- Failure rule
#
# The rule of the J3 reader benchmark (233 route results: 39 failures caught, 0 false alarms), with the short-page limits
# made strict after a review found false walls on realistic pages of 3,350 to 25,662 characters. Order: route error, no
# reply; challenge headers and challenge markers (before the HTTP status: a wall verdict wins, so a challenge served with
# 503 still refuses scripts); HTTP error; binary; service message; converter notes (scan, stop without text); wall text
# on a nearly empty page, then a visible password field on a short page; empty body
# or empty shell; a page that asks for JavaScript (nearly empty); not-found title or heading (nearly empty); junk. Wall text is checked before the empty-body test so a two-line challenge page is named a
# wall, not an empty body. A phrase in prose is never a wall on a long page.
#
# Two kinds of result for a doubtful page (round 3 ruling). Evidence that does not depend on reading prose is a HARD
# failure (`ok=False`). A structure signal on a page with substantial visible text is a SOFT suspicion: `ok=True` with a
# `warning`, so the text is kept and shown with the warning, and the agent that reads it decides. No set of text and
# structure rules has separated every real page from every wall; a soft result loses no honest page and hides no wall.
#
# Every limit says whether it is MEASURED (on which fixtures) or a GUESS. "Reviewer pages" are the hand-made realistic
# pages in tests/judge_pages.py.

# The site's statuses that say the page exists but is not for this reader are refusals: every 4xx but these two (which
# say the page does not exist), and any status outside HTTP's own range (LinkedIn's 999). See `refusing_status`.
_GONE = frozenset({404, 410})
# A redirect back to a URL already visited in the same fetch (with or without a cookie): the shape of a cookie or bot check,
# which a reader without a cookie store never passes. The direct route sets it as the error; it refuses scripts.
REDIRECT_LOOP = "redirect loop (a cookie or bot check)"
# A redirect chain that reaches the hop limit while a hop sets a cookie, or whose hops differ from the starting URL only in
# their query (a cache-buster loop): the same shape. The direct route sets it as the error; it refuses scripts too.
REDIRECT_CHECK = "redirect chain (a cookie or bot check)"
# The reader's own fetch never reaches an address outside the public internet (`private_url`): not the start URL, not a
# redirect hop, not the address a name resolves to at the connect. The direct route sets it as the error, and the read
# ends there: no service or archive is asked to fetch such an address from outside (`read`).
PRIVATE_ADDRESS = "refused: private or local address"
# MEASURED: the raw-marker walls have 0 visible characters (eurlex_etias, tweakers_pw, ziggo_thread); a real page with the
# Cloudflare beacon or a DataDome tag has 2,592 (reviewer pages). 500 between them is a GUESS.
_RAW_SHORT = 500
_RAW_HEAD = 60_000  # J3 prototype value (raw bytes searched for markers); not separately measured
# J3 MEASURED: caught Jina's empty PDF bodies (jina_tcmb_pdf 0 characters, jina_vt_pdf 63) with no false alarm in 233.
_EMPTY_CHARS, _EMPTY_WORDS = 200, 30
# GUESS (2026-12-13): a short HTML page under those limits may still be the page when its text holds a sentence of at
# least this many words (ending in `.`, `!` or `?`) and it carries no more inline script than text (example.org: 128
# visible characters, one sentence of 11 words, an external script), while an empty or script-only page, a "Loading..."
# shell and a page of labels and links have no such sentence. No word list can tell a small real page from a short error,
# block, consent or maintenance page in every language, so such a page is only a soft `short page` result: `read` tries
# the live fallbacks first and keeps the direct text, with its warning, only when none of them gives the page. The checks
# after the empty-body test (a page asking for JavaScript, an error page, junk) still apply to it.
_SENTENCE_WORDS = 8
# A first filter: a short page whose title, first h1 or text holds any of these words gets no exemption at all (an error
# box or HTTP status page, maintenance, a parked domain, a security or region block, a cookie banner, a wait). A wide net
# on purpose: a page it catches only goes on to the fallbacks, as every short page did before the exemption.
_SHORT_STOP = re.compile(
    r"\b(?:error|errors|went wrong|oops|sorry|maintenance|unavailable|temporar\w*|try again|bad gateway|gateway|"
    r"service unavailable|be right back|5\d\d|blocked|block|denied|forbidden|"
    r"security|attack|captcha|robot|human|verify|verification|just a moment|please wait|checking|cookies?|consent|privacy|"
    r"parked|for sale|offers?|buy this|not available|your (?:country|region|location)|restricted|restrictions|"
    r"sign in|log ?in|subscribe|account|loading|redirect\w*)\b", re.I)
# A sentence starts at the text's start or after a sentence end or line break, so a match is tried from those places only:
# linear in the text's length (a long text without punctuation, the shape of a page bomb, is one scan).
_SENTENCE = re.compile(r"(?:^|(?<=[.!?\n]))[^.!?\n]+[.!?](?=\s|$)")
# MEASURED: the text walls have 648 (funda_home) and 538 (jina_wetten_btw, after its header block) visible characters; the
# smallest realistic page that quotes a wall phrase is 3,350 (reviewer page "nl news inloggen"). 2,000 between is a GUESS.
_WALL_BODY = 2000
# J3 values: the shells crates (0 characters of text, 826 of script) and openvsx (0, 362); not tuned beyond J3.
_SHELL_TEXT, _SHELL_SCRIPT = 1500, 5
# GUESS: a page that asks for JavaScript is a shell only under this; a real blog post quoting the phrase had 2,757.
_ASKS_SCRIPT_BODY = 1000
# GUESS: a not-found heading makes an error page only under this; real pages wrongly caught had 1,656 to 2,109.
_NOT_FOUND_BODY = 1000
# MEASURED: the usage-cap replies are 562 (firecrawl_daily_cap.json) and 918 (parallel_429.json) characters; a docs page
# about limits read through a service had 2,142 (reviewer page). 1,200 is a GUESS just above the replies.
_SERVICE_MAX = 1200
# MEASURED: the shop soft-404s have 0.93 to 0.96 of their visible text in links (round 2 review pages); 0.8 is a GUESS.
# Real saved pages reach 0.95 (a shop product page), so a mostly-links page is only a soft sign (`_navigation_only`).
_LINK_SHARE = 0.8
_ODD_SHARE, _CONTROL_SHARE = 0.12, 0.02  # J3 prototype values (junk); not separately measured
_SAMPLE = 20_000  # characters sampled for the junk shares (J3 prototype)
# The site's own 403 and 429 replies fail closed (`_refusal_wall`): a plain refusal by status only with an empty or blank
# body; any body is a wall. MEASURED: every saved direct 403 with a body is a block page (bls_cpi, shop_bol, ziggo_thread,
# and shop_coolblue's 34 characters), and no size or phrase rule separated a short block from a server's own refusal page.
_REFUSAL_WALL_STATUSES = frozenset({403, 429})  # DOCUMENTED: the statuses bot managers and CDN firewalls answer a block with

# Raw-page markers that only a challenge or consent gate carries (not the beacons and tags real pages load).
# The path between `h/` and `chl_page` is bounded (GUESS: real paths have about 14 characters): unbounded, every repeat of the
# prefix scans to the end of the run, which is quadratic. `[^<>]` keeps the iframe tag within one tag.
_RAW_BOT = (r"_cf_chl_opt|/cdn-cgi/challenge-platform/h/[^\"'\s>]{0,200}chl_page|captcha-delivery\.com"
            r"|<iframe[^<>]+_Incapsula_Resource|awsWafCookieDomainList|gokuProps|id=[\"']px-captcha")
_RAW_CONSENT = r"myprivacy\.dpgmedia|privacygate"
_RAW_WALL = re.compile(f"(?P<bot>{_RAW_BOT})|(?P<consent>{_RAW_CONSENT})", re.I)
# Markup of a page (tags with their attributes, and script bodies), where the raw markers are searched: a page whose
# visible text names a marker is not a challenge. `[^<>]` keeps the scan linear on a page of `<` without `>`.
_MARKUP = re.compile(r"<script\b[^<>]*>.*?(?:</script\s*>|\Z)|<[^<>]*>", re.I | re.S)

# Wall phrases. "J3" lists come from the benchmark's rule; "ADDED" ones are unmeasured additions (no saved page has them).
_BOT = (r"just a moment|attention required|checking (?:if the site connection|your browser)|enable javascript and cookies to continue"
        r"|verify(?:ing)? (?:that )?you are (?:a )?human|are you a robot|press (?:&|and) hold|g-recaptcha|h-captcha|hcaptcha\.com"
        r"|captcha-delivery|px-captcha|access to this page has been denied|request unsuccessful\. incapsula"
        r"|please complete the security check|unusual traffic"
        r"|verifi[eë]ren dat onze bezoekers echte mensen|ben je een robot|bevestig dat je geen robot"
        r"|wij controleren uw browser|we controleren automatisch of uw browser"
        r"|robot olmadığınızı|güvenlik doğrulaması")  # J3 (English, Dutch, Turkish)
_CONSENT = (r"privacy ?gate|myprivacy\.dpgmedia|cookiewall|toestemming voor cookies"  # J3
            r"|cookie wall|accept (?:all )?cookies to continue|devam etmek için çerezleri kabul")  # ADDED
_LOGIN = (r"sign in to (?:continue|view|read)|log ?in to (?:continue|view|read)"  # J3
          r"|you must be (?:logged|signed) in|log in om (?:verder te (?:gaan|lezen)|door te gaan)"  # ADDED
          r"|inloggen om verder te (?:gaan|lezen)|devam etmek için giriş yap|görüntülemek için giriş yap")  # ADDED
_PAYWALL = (r"subscribe to (?:continue|keep) reading"  # J3
            r"|(?:this|the) (?:article|story) is (?:only )?(?:for|available to) subscribers"  # ADDED
            r"|word abonnee om (?:verder te lezen|dit artikel te lezen)|alleen voor abonnees|okumaya devam etmek için abone ol")
_WALL_TEXT = re.compile(f"(?P<bot>{_BOT})|(?P<consent>{_CONSENT})|(?P<login>{_LOGIN})|(?P<paywall>{_PAYWALL})", re.I)
_WALL_STATUS = {"bot": "wall: bot check", "consent": "wall: consent", "login": "wall: login", "paywall": "wall: login"}
# The fixed warning of each kind of soft suspicion; the rule adds a reason it writes itself, never text from the page.
_WARNINGS = {"login": "login wall suspected", "consent": "consent wall suspected", "bot": "bot check suspected",
             "paywall": "partial page suspected (paywall)",
             "elsewhere": "another site's page suspected", "links": "mostly links", "home": "redirected to the home page",
             "short": "short page"}

_ASKS_FOR_SCRIPT = re.compile(
    r"(?:you need to|please) enable javascript|requires javascript|javascript is (?:disabled|required)|<noscript>"
    r"|doesn't work properly without javascript"  # J3
    r"|schakel javascript in|javascript (?:is )?(?:nodig|vereist)|javascript'?i etkinleştir", re.I)  # ADDED (Dutch, Turkish)
# A not-found first line: the page's first line of text starts with it.
_NOT_FOUND_HEAD = re.compile(r"^\s*(?:title:\s*)?(?:#+\s*)?(?:404\b|(?:page )?not found\b|pagina niet gevonden|sayfa bulunamadı)",
                             re.I)
# A not-found title or heading (the title, a reader's "Title:" line, the first h1 or markdown heading) starts with it; any one
# word may stand before "not found" ("Product not found", "Artikel niet gevonden", "Ürün bulunamadı").
_NOT_FOUND_TITLE = re.compile(r"^\s*(?:(?:error\s*)?404\b|(?:\w+ )?not found\b|(?:\w+ )?niet gevonden\b|(?:\w+ )?bulunamad[ıi])",
                              re.I)
# A markdown heading line; its closing `#` marks and spaces are cut in code (a lazy `.+?` before `\s*#*\s*$` backtracks
# cubically on a run of spaces).
_MD_HEADING = re.compile(r"^(#{1,3})[ \t]+(.*)$", re.M)
# A markdown link (an image link too) as a reading service writes it; bounded parts keep the scan linear. GUESS: the bounds
# (500 characters of link text, 2,000 of address) are not measured; a longer link counts as text.
_MD_LINK = re.compile(r"!?\[([^\[\]\n]{0,500})\]\([^()\s]{0,2000}\)")
_SERVICE_HEADER = re.compile(r"^(?:Title|URL Source|URL|Published Time|Published|Author|Markdown Content|Warning|title):.*$", re.M)
_TITLE_LINE = re.compile(r"^Title:\s*(.*)$", re.M)
_BINARY_TEXT = re.compile(r"PK\S{0,3}!|PK\x03\x04|%PDF-")  # matched at the start of the stripped text
_ODD_OK = set(".,;:!?'\"()[]{}<>-_/\\|*#@&%$€£+=~^`’‘“”–—…·•°²³½§")
_WORD = re.compile(r"\w{2,}")
_HIDDEN_HEAD = "hidden text not shown"  # the converter's hidden-text note (a row of `NOTE_KINDS`), with its count
_HIDDEN_NOTE = re.compile(re.escape(_HIDDEN_HEAD) + r": (\d+) characters")
_SCAN_NOTE = "no text layer"  # the PDF converter's note for a scanned PDF (a row of `NOTE_KINDS`)
BROKEN_NOTE = "routes.tsv unreadable: built-in order used"  # the chain's note when the route file is broken

# A service's own message to its caller about a usage limit: the limit is reached and the reply tells the caller what to
# do (an API key, a sign-in, a new session). Both are needed, on a short reply from a service route that has no page shape
# (no reader header block, no headings), or that is a JSON error envelope.
_SERVICE_LIMIT = re.compile(r"(?:limit|quota)\b[^.\n]{0,40}\b(?:was|has been|is) (?:reached|exceeded)"
                            r"|you(?:'ve| have) (?:hit|reached|exceeded) (?:the|your|a)\b[^.\n]{0,40}\b(?:limit|quota)"
                            r"|out of credits|insufficient credits", re.I)
_SERVICE_ASKS = re.compile(r"api[ _-]?key|sign in by connecting|start a new session|stop here|(?:do not|don't) (?:finish|continue)",
                           re.I)
_PAGE_SHAPE = re.compile(r"^(?:Title|URL Source):", re.M)  # a reader's header block; a heading alone is not page shape
_JSON_ENVELOPE = re.compile(r"\A\s*\{.*\"(?:error|message)\"\s*:", re.S)
_PAGE_ROUTES = frozenset({"direct", "archive"})  # routes that return the site's own bytes, never a service's message

# The notes the converters, the dates step and the routes write are a protocol between modules: this table is the one
# place that says what each means, as (head, kinds, short form). A note is matched by its head (the text it starts with);
# a "timed out" row by the end of a route's status instead. The kinds:
#   info        describes a usable read: on a result without text, only another note names why the read failed
#   incomplete  the copy is not the whole page (a converter stopped, cut or salvaged it): `--find` says so on a miss
#   hidden      printed on a line of its own (the warning line, the route line), not in `notes:`
#   timed out   the ending of the status of a route stopped by time (the command then names the time budget)
#   named       its tail is a name from the file or a program's message: only the short form is printed
#   (no kind)   names why the read failed (a converter that stopped without text)
NOTE_KINDS: tuple[tuple[str, frozenset[str], str], ...] = tuple((head, frozenset(kinds), short) for head, kinds, short in (
    (_HIDDEN_HEAD, {"info"}, ""),
    ("page body is marked hidden", {"info", "incomplete"}, ""),  # amendment 5: the page hides its body from a browser
    ("little text", {"info"}, ""),
    ("page data:", {"info"}, ""),
    (_SCAN_NOTE, {"info"}, ""),  # judged by itself (`judge_result`): a scanned PDF is a failed read
    ("text taken from ", {"info"}, ""),
    (NEXT_PAGE_NOTE, {"info"}, ""),
    ("pdfinfo not installed", {"info"}, ""),
    ("pdfinfo timed out", {"info"}, ""),
    ("conversion stopped early:", {"incomplete"}, ""),
    ("html parse stopped early:", {"incomplete"}, ""),
    ("html not readable:", {"incomplete"}, ""),  # the converters' salvage: the text read before the fault
    ("pdf not readable:", {"incomplete"}, ""),
    ("workbook not readable:", {"incomplete"}, ""),
    ("table spans truncated", {"incomplete"}, ""),
    ("text cut short:", {"incomplete"}, ""),  # `bounded`: the text past the output bound of the body's size
    ("sheet truncated: ", {"incomplete", "named"}, "sheet truncated (name not shown)"),
    ("workbook cut short: ", {"incomplete", "named"}, "workbook cut short (name not shown)"),
    ("workbook part too large: ", {"named"}, "workbook part too large (name not shown)"),  # comes with no text: a failed read
    ("pdftotext failed: ", {"named"}, "pdftotext failed (message not shown)"),
    ("pdftotext not installed", set(), ""),  # these four come with no text: they name why the read failed
    ("pdftotext timed out", set(), ""),
    ("not an xlsx or ods workbook", set(), ""),
    ("workbook too large: ", set(), ""),
    # the chain's own notes on a reading (`read`, and the command's final address)
    ("read through ", {"info"}, ""),
    ("text recognised by ", {"info"}, ""),
    ("archive copy captured ", {"info"}, ""),
    ("moved from ", {"info"}, ""),
    ("new address not readable: ", {"info"}, ""),
    ("final address after redirects: ", {"info"}, ""),
    (BROKEN_NOTE, {"info"}, ""),
    ("warning: ", {"hidden"}, ""),
    ("archive address: ", {"hidden"}, ""),
    ("timeout", {"timed out"}, ""),
    ("(time limit)", {"timed out"}, ""),
    ("time budget used", {"timed out"}, ""),
    ("mcporter timed out", {"timed out"}, ""),
))


def notes_of(kind: str) -> tuple[str, ...]:
    """The heads (or, for `timed out`, the endings) of the notes of one kind of `NOTE_KINDS`."""
    return tuple(head for head, kinds, _ in NOTE_KINDS if kind in kinds)


_INFO_NOTES = notes_of("info")


@dataclass
class Verdict:
    """The judgement of one route result: `ok` only for status `ok`; `status` is one of `ok`, `error page`,
    `wall: consent`, `wall: bot check`, `wall: login`, `empty shell`, `not fetched: <reason>`, `no text layer`;
    `reason` says what was seen (written by the rule, never text from the page or a service message). `warning` is set on
    a soft result (`ok` with a suspicion, see `judge_result`): one of the fixed texts in `_WARNINGS` with the reason in
    brackets."""

    ok: bool
    status: str
    reason: str = ""
    warning: str = ""


def _failed(status: str, reason: str = "") -> Verdict:
    return Verdict(False, status, reason or status)


def _suspected(kind: str, reason: str) -> Verdict:
    """A soft result: the page is kept, with the warning of `kind` and the rule's own `reason`."""
    return Verdict(True, "ok", reason, f"{_WARNINGS[kind]} ({reason})")


def _script_chars(page: str) -> int:
    """Characters inside <script> elements of the decoded HTML, JSON-LD page data excluded. A linear scan: an unclosed
    script runs to the end of the page."""
    low = page.lower()
    total, at = 0, 0
    while (start := low.find("<script", at)) >= 0:
        open_end = low.find(">", start)
        if open_end < 0:
            break
        close = low.find("</script", open_end)
        end = close if close >= 0 else len(low)
        if "ld+json" not in low[start:open_end]:
            total += end - open_end - 1
        if close < 0:
            break
        at = close + 8
    return total


def _hidden_numbers(notes: list[str]) -> str:
    """`, hidden text <n> characters` from the converter's hidden-text note, or empty."""
    for note in notes:
        if m := _HIDDEN_NOTE.match(note):
            return f", hidden text {m.group(1)} characters"
    return ""


def _markup(page: str) -> str:
    """The tags (with their attributes) and script bodies of the first `_RAW_HEAD` characters of a page, without its text."""
    return "\n".join(_MARKUP.findall(page[:_RAW_HEAD]))


def _challenge_header(headers: dict[str, str]) -> str:
    """The name of the challenge header a reply carries (`x-amzn-waf-action`, or `cf-mitigated: challenge`), or empty."""
    if headers.get("x-amzn-waf-action"):
        return "x-amzn-waf-action"
    return "cf-mitigated" if headers.get("cf-mitigated", "").lower() == "challenge" else ""


def _challenge(headers: dict[str, str], kind: str, body: str, markup: str) -> Verdict | None:
    """A bot check or consent gate seen in the headers, or in the page's markup when almost no text is visible."""
    if name := _challenge_header(headers):
        return _failed("wall: bot check", f"challenge header {name}")
    if kind in ("html", "text") and len(body) < _RAW_SHORT:
        if m := _RAW_WALL.search(markup):
            status = "wall: consent" if m.lastgroup == "consent" else "wall: bot check"
            return _failed(status, f"a {m.lastgroup} marker in the raw page, {len(body)} visible characters")
    return None


def _refusal_wall(f: Fetched, kind: str, body: str, page: str) -> Verdict | None:
    """A wall behind the site's own 403 or 429 (the direct route's reply), or None for a plain refusal by status. Fail
    closed: only an empty or blank body (after decoding) is plain; any other body, whatever its class, size or conversion,
    is a wall: the one a wall phrase in its text names (under `_WALL_BODY` visible characters), else a bot check. A body
    that could not be read (it broke off or ran past the deadline: `BODY_CUT`) may have been a block page: a bot check."""
    if f.route != "direct" or f.status not in _REFUSAL_WALL_STATUSES:
        return None
    if _headers(f).get(BODY_CUT):
        return _failed("wall: bot check", f"an HTTP {f.status} reply whose body could not be read: fail closed")
    raw = f.raw if isinstance(f.raw, bytes) else b""
    decoded = page if kind in ("html", "text") else raw.decode("utf-8", "replace")
    if not decoded.strip():
        return None
    if len(body) < _WALL_BODY and (m := _WALL_TEXT.search(body)):
        return _failed(_WALL_STATUS[m.lastgroup], f"wall text ({m.lastgroup}) on an HTTP {f.status} reply")
    return _failed("wall: bot check", f"an HTTP {f.status} reply with a body: fail closed")


def _service_message(f: Fetched, text: str, body: str) -> bool:
    """A reader service's own usage-limit message to its caller (see `_SERVICE_LIMIT`), never a page about limits."""
    if f.route in _PAGE_ROUTES or len(text.strip()) > _SERVICE_MAX:
        return False
    if _PAGE_SHAPE.search(text) and not _JSON_ENVELOPE.match(text):
        return False
    return bool(_SERVICE_LIMIT.search(body) and _SERVICE_ASKS.search(body))


def _md_headings(text: str) -> list[tuple[int, str]]:
    """The first ten markdown headings (levels 1 to 3) of a text reply, closing `#` marks and spaces cut."""
    heads = ((len(m.group(1)), m.group(2).rstrip().rstrip("#").rstrip()) for m in _MD_HEADING.finditer(text))
    return list(itertools.islice(((level, h) for level, h in heads if h), 10))


def _page_facts(kind: str, converted: Converted | None, text: str) -> dict[str, object]:
    """The structure facts of a result: the HTML converter's (none when they are not a dict), or for a text reply (markdown
    from a service) only its headings, from the lines that start with `#` (levels 1 to 3, the first ten)."""
    if kind == "html":
        facts = converted.facts if converted else {}
        return facts if isinstance(facts, dict) else {}
    return {"headings": _md_headings(text)}


def _fact(facts: dict[str, object], name: str, kind: type | tuple[type, ...], default: object) -> object:
    """The fact `name` when it has the type `kind`, else `default`: a missing fact and a fact of the wrong type (a broken
    converter) count the same, so a wrong shape never raises and the verdict is the one the other evidence gives."""
    value = facts.get(name) if isinstance(facts, dict) else None
    return value if isinstance(value, kind) else default


def _headings(facts: dict[str, object]) -> list[tuple[int, str]]:
    """The `headings` fact: its (level, text) pairs whose text is a string; any other item is dropped."""
    return [(h[0], h[1]) for h in _fact(facts, "headings", list, []) if isinstance(h, (tuple, list)) and len(h) == 2 and isinstance(h[1], str)]


def _first_h1(facts: dict[str, object]) -> str:
    """The page's first h1 (wherever it is, after any number of other headings), or for a text reply its first markdown
    heading (whose level a reader may have shifted)."""
    if "chars" not in facts:
        heads = _headings(facts)
        return heads[0][1] if heads else ""
    return _fact(facts, "first_h1", str, "")


def _not_found(text: str, body: str, title: str, facts: dict[str, object]) -> Verdict | None:
    """An error page: a nearly empty page whose title, reader `Title:` line, first h1 or first line says not found."""
    reader_title = m.group(1) if (m := _TITLE_LINE.search(text)) else ""
    named = any(_NOT_FOUND_TITLE.match(h) for h in (title, reader_title, _first_h1(facts)) if h)
    first = next((line for line in body.splitlines() if line.strip()), "")
    if len(body) < _NOT_FOUND_BODY and (named or _NOT_FOUND_HEAD.match(first)):
        return _failed("error page", "a nearly empty page whose heading says it was not found")
    return None


def _navigation_only(kind: str, facts: dict[str, object], body: str) -> Verdict | None:
    """A reading that is navigation only (soft): more than `_LINK_SHARE` of its visible text is link text, and it has no
    heading with prose, that is no heading, or less text outside links than an empty body has (`_EMPTY_CHARS`). Measured
    on the HTML converter's facts; for a text reply (a service's markdown) on its markdown links, the link text counted
    as visible text, and only word characters (letters and digits) counted, so the same page gets the same verdict. A shop's product page is mostly links too, but it has its own heading and description; an index or
    menu page keeps its text, with the warning."""
    if kind == "html":
        chars, links, heads = _fact(facts, "chars", int, 0), _fact(facts, "link_chars", int, 0), _headings(facts)
    else:  # word characters only: a list's bullets, spaces and newlines are no prose (the HTML facts squeeze them)
        links = sum(map(str.isalnum, "".join(_MD_LINK.findall(body))))
        chars, heads = sum(map(str.isalnum, _MD_LINK.sub(lambda m: m.group(1), body))), _headings(facts)
    if not chars or links <= _LINK_SHARE * chars or (heads and chars - links >= _EMPTY_CHARS):
        return None
    return _suspected("links", f"{links} of {chars} visible characters are link text, with no heading and prose")


def _junk(body: str) -> Verdict | None:
    """Text that is not language: control or undecodable characters (a binary file decoded as text), or a large share of
    unusual characters (mojibake, a font map)."""
    sample = body[:_SAMPLE]
    controls = sum(1 for ch in sample if ord(ch) < 9 or 13 < ord(ch) < 32 or ch == "�")
    if controls > _CONTROL_SHARE * len(sample):
        return _failed("not fetched: binary reply", f"{controls} control or undecodable characters in the first {len(sample)}")
    odd = sum(1 for ch in sample if not (ch.isalnum() or ch.isspace() or ch in _ODD_OK))
    if odd > _ODD_SHARE * len(sample):
        return _failed("not fetched: unreadable text", f"{odd} unusual characters in the first {len(sample)}")
    return None


def judge_result(f: Fetched, converted: Converted | None) -> Verdict:
    """Decide whether one route result holds the page. A failed result sends the chain to its next route; the status says
    why. `converted` is the converter's result for `f` (None when nothing was converted, as for a binary reply or an error
    body). Works for every page class: the class decides which checks apply (wall, shell and not-found shapes only to HTML
    and text). A wall phrase in prose is a wall only on a nearly empty page: a real page that quotes wall words stays a page.

    Hard and soft evidence (a soft result is `ok` with a `warning`; the text is kept and the agent decides):

        evidence                                                              result
        route error, no reply, HTTP 4xx/5xx or outside 100-599               hard  not fetched / refusal
          (every 4xx but 404/410, and every status outside 100-599, refuses: `refusing_status`)
        challenge header (x-amzn-waf-action, cf-mitigated: challenge)        hard  wall: bot check
        challenge or consent marker in the raw page, under 500 visible        hard  wall: bot check / consent
        the site's own 403 or 429 with any body that is not blank           hard  wall: <kind> / bot check
          (`_refusal_wall`, fail closed); a blank body is a plain refusal
        binary reply, binary bytes in a text reply, junk text                hard  not fetched
        a service's usage-limit message                                      hard  not fetched: service message
        a service's header states the target's 404 or 410 (`target_error`)  hard  not fetched: HTTP <code>
          another target status: any check below that fires                 hard  not fetched: HTTP <code>
          another target status, a page that passes every check              soft  the service reported HTTP <code>
        no text layer; a converter stop that left no text                    hard  no text layer / not fetched
        wall phrase on a page under 2,000 visible characters                 hard  wall: <kind>
        a visible password field on a page under 2,000 visible characters,   hard  wall: login
          under 200 of them outside the form that holds it                   (soft above: login wall suspected)
        empty body (under 200 characters or 30 words, unless an HTML page    hard  not fetched: empty body / empty shell
          holds a sentence of 8 words and no more script than text); a script shell
        asks for JavaScript in its text, under 1,000 visible characters      hard  empty shell
        not-found title, h1 or first line, under 1,000 characters            hard  error page
        mostly links (over 0.8), no heading with prose                       soft  mostly links
        wall phrase in the title or first heading, under 2,000 characters    soft  login / consent / bot check suspected,
                                                                                    partial page (paywall)

    A soft suspicion waits until every hard check has passed, so a hard failure further down still wins."""
    kind = page_class(f)
    headers = _headers(f)
    if f.error == PRIVATE_ADDRESS:
        return _failed(PRIVATE_ADDRESS, "the address is private or local: the reader does not fetch it")
    if f.error:
        return _failed(f"not fetched: {f.error}")
    if f.status == 0:
        return _failed("not fetched: no reply")
    # A converter's fields of the wrong type (a broken contract) count as empty, never as an exception.
    text = converted.main if converted and isinstance(converted.main, str) else ""
    notes = [n for n in converted.notes if isinstance(n, str)] if converted and isinstance(converted.notes, list) else []
    title = converted.title if converted and isinstance(converted.title, str) else ""
    body = _SERVICE_HEADER.sub("", text).strip() if kind == "text" else text.strip()
    page = body_text(f) if kind in ("html", "text") else ""
    markup = _markup(page)
    if wall := _challenge(headers, kind, body, markup):
        return wall
    if wall := _refusal_wall(f, kind, body, page):
        return wall
    if f.status >= 400 or not 100 <= f.status <= 599:
        return _failed(f"not fetched: HTTP {f.status}", f"the server answered HTTP {f.status}")
    code = target_error(f)
    if code is not None and code in _GONE:  # the service read the target's not-found page: its status, not the page
        return _failed(f"not fetched: HTTP {code}", f"the service says the target answered HTTP {code}")
    verdict = _judge_body(f, converted, kind, text, notes, title, body, page)
    if code is None:
        return verdict
    # The service read a page although the target answered another error status: the reply's own text decides. Any
    # check that fires (hard or soft) keeps the refusal of the status; a page that passes every check is kept, with the
    # warning.
    if not verdict.ok or verdict.warning:
        return _failed(f"not fetched: HTTP {code}", f"the service says the target answered HTTP {code}")
    return Verdict(True, "ok", f"the service says the target answered HTTP {code}",
                   f"the service reported HTTP {code} from the site")


def _sentence(body: str) -> bool:
    """True when `body` holds a sentence of at least `_SENTENCE_WORDS` words: the mark of a small real page."""
    return any(len(_WORD.findall(m.group(0))) >= _SENTENCE_WORDS for m in _SENTENCE.finditer(body))


def _judge_body(f: Fetched, converted: Converted | None, kind: str, text: str, notes: list[str], title: str, body: str,
                page: str) -> Verdict:
    """The checks of `judge_result` on the reply's own text and class, after the route, status and challenge checks."""
    if kind == "binary":
        return _failed("not fetched: binary reply", "the reply is neither a page, a PDF nor a workbook")
    if kind in ("html", "text") and _service_message(f, text, body):
        return _failed("not fetched: service message", "a short reply from the service about its own usage limit, addressed to the caller")

    stop = next((n for n in notes if not n.startswith(_INFO_NOTES)), "")
    if _SCAN_NOTE in notes:
        return _failed("no text layer", "a scanned PDF: the pages are images without a text layer")
    if not body and stop:
        return _failed(f"not fetched: {stop}")
    if kind in ("pdf", "spreadsheet"):
        return Verdict(True, "ok") if body else _failed("not fetched: empty body", "the converter gave no text")

    if _BINARY_TEXT.match(body):
        return _failed("not fetched: binary reply", "the text is a binary file (zip or PDF bytes)")
    if len(body) < _WALL_BODY and (m := _WALL_TEXT.search(body)):
        return _failed(_WALL_STATUS[m.lastgroup], f"wall text ({m.lastgroup}) on a nearly empty page, {len(body)} visible characters")
    facts = _page_facts(kind, converted, text)
    suspect: Verdict | None = None
    if len(body) < _WALL_BODY and any(isinstance(at, int) for at in _fact(facts, "password_at", list, [])):
        # GUESS: to be judged on real pages. The page's own text is what lies outside the form that holds the password
        # field; under `_EMPTY_CHARS` of it the form is the page (hard), above it a login box sits on a page (soft).
        outside = _fact(facts, "chars", int, 0) - _fact(facts, "password_form_chars", int, 0)
        reason = f"a visible password field on a short page, {len(body)} visible characters, {outside} outside its form"
        if outside < _EMPTY_CHARS:
            return _failed("wall: login", reason)
        suspect = _suspected("login", reason)
    script = _script_chars(page) if kind == "html" else 0
    hidden = _hidden_numbers(notes)
    sizes = f"visible text {len(body)} characters{hidden}, script {script} characters"
    short = len(body) < _EMPTY_CHARS or len(_WORD.findall(body)) < _EMPTY_WORDS
    small_page = short and kind == "html" and script <= len(body) and _sentence(body) \
        and not any(_SHORT_STOP.search(part) for part in (title, _first_h1(facts), body))
    if short and not small_page:
        if kind == "html" and script > len(body):
            return _failed("empty shell", sizes)
        return _failed("not fetched: empty body", f"{len(body)} characters of text")
    if kind == "html" and len(body) < _SHELL_TEXT and script >= _SHELL_SCRIPT * len(body):
        return _failed("empty shell", sizes)
    if len(body) < _ASKS_SCRIPT_BODY and _ASKS_FOR_SCRIPT.search(body):
        return _failed("empty shell", f"a nearly empty page that asks for JavaScript, {len(body)} visible characters")
    if error := _not_found(text, body, title, facts):
        if not error.ok:
            return error
        suspect = suspect or error
    if nav := _navigation_only(kind, facts, body):
        suspect = suspect or nav
    if len(body) < _WALL_BODY:  # the page's title is not in its visible text: a wall phrase there is a soft sign
        reader_title = m.group(1) if (m := _TITLE_LINE.search(text)) else ""
        if wall := next((w for head in (title, reader_title, _first_h1(facts)) if head and (w := _WALL_TEXT.search(head))), None):
            suspect = suspect or _suspected(wall.lastgroup, f"a wall phrase in the title or first heading of a short page, {len(body)} visible characters")
    if junk := _junk(body):
        return junk
    if small_page:  # any other doubt about a page this short: it fails as it did before the exemption
        if suspect is not None:
            return _failed("not fetched: empty body", f"{len(body)} characters of text, and {suspect.warning}")
        return _suspected("short", f"{len(body)} characters of text; the live fallbacks are tried first")
    return suspect or Verdict(True, "ok")


def refusing_status(status: object) -> bool:
    """True for a reply status that refuses this reader: every 4xx but 404 and 410 (the page does not exist), and every
    status outside 100-599 (LinkedIn's 999). 0 is no reply, not a status. A status that is not a number refuses (fail
    closed)."""
    if not isinstance(status, int) or isinstance(status, bool):
        return True
    return (400 <= status < 500 and status not in _GONE) or (status != 0 and not 100 <= status <= 599)


def refusal(f: Fetched, v: Verdict | None = None) -> bool:
    """The one test of a refusal: True when the site refused this reader (`refusing_status`), sent a challenge header,
    redirected in a loop or a cookie-check chain (`REDIRECT_LOOP`, `REDIRECT_CHECK`), or, with a verdict `v`, showed a wall.
    Then no live service route (a renderer or proxy) may be tried for the page, only labelled copies, because that would
    be getting past the refusal: the reader never tries a live service after a refusal by itself. Only an explicit
    service read (`read_service`, the command `read_service.py`, run on the user's yes) reads such a page through a
    service, and then through that one alone,
    with the same checks. Without `v` the reply alone decides, apart from conversion and the text checks, so a page
    whose conversion fails still refuses. A reply or verdict this cannot read counts as refusing (fail closed). A soft
    result (`ok` with a warning) is no refusal: the chain accepts it, so no further route is called."""
    try:
        return (refusing_status(f.status) or bool(_challenge_header(_headers(f))) or f.error in (REDIRECT_LOOP, REDIRECT_CHECK)
                or (v is not None and v.status.startswith("wall: ")))
    except Exception:
        return True


def refuses_scripts(v: Verdict, f: Fetched) -> bool:
    """`refusal` of a reply with its verdict."""
    return refusal(f, v)


# ---- Routes
#
# A route fetches one URL and returns a `Fetched`; it never raises. A network error, a timeout or a missing program is a
# `Fetched` with status 0 and a short reason written here (never text from the reply). The direct route sends a generic
# client name and no cookie, referer or personal data. The service routes build the same requests as the J3 benchmark
# (`dev/v11/bench/adapters.py`). A service reply is data: it is classed and judged like any page, never followed.

Route = Callable[[str], Fetched]
Opener = Callable[..., object]  # (request, timeout=...) -> a response with status, headers, read(n), geturl(); a fake in tests
Runner = Callable[..., subprocess.CompletedProcess]  # subprocess.run, or a fake in tests

USER_AGENT = "investigate-skill/1.1"
_ACCEPT = "text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.8"  # the J3 benchmark's Accept header
_MAX_BODY = 15 * 1024 * 1024  # bytes kept from one reply; a longer body keeps these and fails with "body over 15 MB"
_MAX_SERVICE_JSON = 32 * 1024 * 1024  # bytes of mcporter output parsed; JSON escapes make it larger than the text it holds
_CHUNK = 64 * 1024  # bytes asked for per read, so the deadline is checked while a slow body arrives
_DIRECT_TIMEOUT, _JINA_TIMEOUT = 60, 90  # seconds for the whole fetch (the J3 benchmark's values)
_MCP_TIMEOUT = 150  # seconds mcporter waits for the service (J3); the process itself gets 30 more
_SERVICE_TIMEOUT = _MCP_TIMEOUT + 30  # seconds a service route takes at most, by default
_ARCHIVE_TIMEOUT = 3 * _DIRECT_TIMEOUT  # seconds the archive route takes at most for all of its (up to six) requests
_PARALLEL_CONFIG = "~/.mcporter/mcporter-parallel.json"  # mcporter's config for the keyless Parallel server: passed, never opened
COPY_DATE = "x-copy-date"  # header a route sets from its own reply: the date of the copy it read, YYYY-MM-DD
REPLY_URL = "x-reply-url"  # header a service route sets from its own reply: the URL the service says it read
COPY_AGE = "x-copy-age"  # header the archive route sets: the copy's age in days on the day it was read
COPY_ADDRESS = "x-copy-address"  # header the archive route sets: the copy's archive address, to cite
MOVED_SINCE = "x-moved-since"  # header the archive route sets on a move: the date of the first redirect capture
FINAL_URL = "x-final-url"  # header a service route sets from its own reply: the address the service ended on after redirects
BODY_CUT = "x-body-cut"  # header the fetch sets on an HTTP error reply whose body could not be read in time (`_fetch`)
_ROUTE_HEADERS = (COPY_DATE, REPLY_URL, COPY_AGE, COPY_ADDRESS, MOVED_SINCE, FINAL_URL, BODY_CUT)  # set only by route code; a server sending them has them dropped
_TEXT_REPLY = {"content-type": "text/plain; charset=utf-8"}
_URL_LINE = re.compile(r"^URL: (\S+)\s*$", re.M)  # Exa's line naming the URL it read
_URL_SOURCE_LINE = re.compile(r"^URL Source: (\S+)\s*$", re.M)  # Jina's line naming the URL it read
_FINAL_URL_LINE = re.compile(r"^Final URL: (\S+)\s*$", re.M)  # Jina's line naming the address it ended on after redirects
# Jina's line stating that the target answered with an error status. GUESS: no saved reply has one (the one saved
# `Warning:` line is about iframes); the form is the one the review reproduced. Read only in a Jina-form header block, the
# lines before `Markdown Content:`; a reply without that block (Exa, Parallel) gives the page's own text from its first
# line, so a line there may be the page quoting it and never fails the reply.
_TARGET_ERROR_LINE = re.compile(r"^Warning: Target URL returned error (\d{1,3})(?!\d)", re.M)


def _reply_head(f: Fetched) -> str:
    """A service reply's header block: its first `_REPLY_HEAD` characters, up to `Markdown Content:` (where the page's own
    text begins)."""
    return f.raw[:_REPLY_HEAD].decode("utf-8", "replace").split("\nMarkdown Content:", 1)[0]


def target_error(f: Fetched) -> int | None:
    """The target's own error status that a service reply states in its Jina-form header block (the lines before
    `Markdown Content:`; a reply without one states none) (`_TARGET_ERROR_LINE`), read from
    the raw reply before any header line is stripped; None for the site's own bytes (`direct`, `archive`) or when there
    is none. `judge_result` fails such a reply with that status, and in `read` a refusing one ends the live routes as a
    direct refusal does."""
    if f.route in _PAGE_ROUTES or not isinstance(f.raw, bytes):
        return None
    head = f.raw[:_REPLY_HEAD].decode("utf-8", "replace")
    if "\nMarkdown Content:" not in head:  # no Jina-form header block: the reply is page text from its first line
        return None
    m = _TARGET_ERROR_LINE.search(_reply_head(f))
    return int(m.group(1)) if m else None
_REPLY_HEAD = 2000  # characters of a service reply searched for its date and URL lines
_LONE_PERCENT = re.compile(r"%(?![0-9A-Fa-f]{2})")
_PATH_SAFE = "/:@!$&'()*+,;=%"
_QUERY_SAFE = _PATH_SAFE + "?"


class _BadRedirect(Exception):
    """A redirect the reader does not follow; `reason` is the route error it becomes."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


# ---- Private addresses (shared by first_reply.py's redirect guard and read_browser.py's browser guard)

_NAT64 = ipaddress.ip_network("64:ff9b::/96")
_SIIT = ipaddress.ip_network("::ffff:0:0:0/96")  # IPv4-translated (SIIT): `::ffff:0:a.b.c.d`


def internal_address(address: str) -> bool:
    """True for an address outside the public internet (not `is_global`, or multicast). An IPv6 address that carries an
    IPv4 one (IPv4-mapped, IPv4-translated `::ffff:0:0:0/96`, IPv4-compatible, NAT64 `64:ff9b::/96`, 6to4) is judged by
    that IPv4 address."""
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return False
    if ip.version == 6:
        embedded = ip.ipv4_mapped or ip.sixtofour
        if embedded is None and (ip in _NAT64 or ip in _SIIT or int(ip) >> 32 == 0) and int(ip) > 1:  # :: and ::1 stay IPv6
            embedded = ipaddress.IPv4Address(int(ip) & 0xFFFFFFFF)
        if embedded is not None:
            return internal_address(str(embedded))
    return not ip.is_global or ip.is_multicast


def resolve_host(host: str) -> list[str]:
    """The addresses `host` resolves to (none when it does not resolve)."""
    try:
        return [info[4][0] for info in socket.getaddrinfo(host, None)]
    except Exception:  # noqa: BLE001 - OSError, UnicodeError, ValueError (a null byte): it does not resolve
        return []


def url_host(url: str) -> str:
    """The host of `url` (no brackets around an IPv6 address), or empty."""
    try:
        return urllib.parse.urlsplit(url).hostname or ""
    except ValueError:
        return ""


def private_url(url: str, resolve: Callable[[str], list[str]] = resolve_host) -> bool:
    """True when `url`'s host is, or resolves to (`resolve`), an address outside the public internet: loopback, private,
    link-local, shared, reserved or multicast (any one of its addresses is enough). A name that does not resolve is not
    private. `localhost` and any name under it (RFC 6761) are local whatever the resolver says."""
    host = url_host(url)
    name = host.rstrip(".").lower()
    if name == "localhost" or name.endswith(".localhost"):
        return True
    try:
        return internal_address(str(ipaddress.ip_address(host)))
    except ValueError:
        return any(internal_address(a) for a in resolve(host))


def _plain_url(url: str) -> bool:
    """True for an http or https URL with a host and no user name or password in it: the only URLs any route sends."""
    try:
        parts = urllib.parse.urlsplit(url)
        parts.port  # noqa: B018 - raises ValueError on a malformed port
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.hostname) and "@" not in parts.netloc


def _quote(part: str, safe: str) -> str:
    """Percent-encode what an HTTP request line cannot carry (non-ASCII, spaces); an existing `%XX` stays as it is."""
    return urllib.parse.quote(_LONE_PERCENT.sub("%25", part), safe=safe)


def _idna_host(host: str) -> str | None:
    """`host` IDNA-encoded for the request, or None when it cannot be, or when the encoding would change its letters (the
    IDNA2003 mapping turns `ß` into `ss` and folds some other characters): then the request would go to another host than
    the one the URL names."""
    try:
        if any(not label.isascii() and label.encode("idna").decode("idna") != label for label in host.split(".")):
            return None
        return host.encode("idna").decode("ascii")
    except UnicodeError:
        return None


def _request_url(url: str) -> str | None:
    """`url` as it goes on the wire: IDNA host, percent-encoded path and query, no fragment. None when it is not a plain
    http(s) URL or its host cannot be IDNA-encoded as it is spelled (`_idna_host`)."""
    if not _plain_url(url):
        return None
    parts = urllib.parse.urlsplit(url)
    host = _idna_host(parts.hostname)
    if host is None:
        return None
    host = f"[{host}]" if ":" in host else host
    netloc = host if parts.port is None else f"{host}:{parts.port}"
    return urllib.parse.urlunsplit((parts.scheme, netloc, _quote(parts.path, _PATH_SAFE), _quote(parts.query, _QUERY_SAFE), ""))


def _url_key(url: str) -> tuple[str, ...]:
    """A URL reduced for comparison as (host, port, path, query). The same page: http and https of the same host and path
    (the scheme counts only to know its default port), a host with and without a leading `www.`, host case and IDNA
    spelling, the default port, a trailing slash, the fragment and percent-encoding. Another page: another path case,
    another port, another query. The host is encoded as the fetch encodes it (`_idna_host`): `faß.example` and
    `fass.example` are two pages, and a host that cannot be encoded safely keeps the whole URL as its key. A value that is
    not a string (a broken route) gets a key no URL has, and never raises."""
    if not isinstance(url, str):
        return ("",)
    try:
        parts = urllib.parse.urlsplit(url)
        host = _idna_host(parts.hostname or "")
        port = parts.port
    except ValueError:
        return (url,)
    if host is None:
        return (url,)
    port_text = "" if port is None or port == {"http": 80, "https": 443}.get(parts.scheme.lower()) else str(port)
    path = urllib.parse.unquote(parts.path).rstrip("/") or "/"
    return host.removeprefix("www."), port_text, path, urllib.parse.unquote(parts.query)


def _only_query_differs(url: str, start: str) -> bool:
    """True when `url` is `start` (as `_url_key` compares them) up to its query."""
    key, start_key = _url_key(url), _url_key(start)
    return len(key) > 1 and key[:-1] == start_key[:-1]


def _no_reply(url: str, route: str, reason: str) -> Fetched:
    return Fetched(url, 0, {}, b"", route, reason)


class _SafeRedirect(urllib.request.HTTPRedirectHandler):
    """Follows redirects like urllib does (at most `max_redirections` hops), with four stops. A target that is not a plain
    http(s) URL stops the fetch (urllib alone would follow a redirect to ftp); a target whose host is or resolves to a
    private or local address is `PRIVATE_ADDRESS`. A target equal to the URL being left, or to
    a URL an earlier hop already went to, is `REDIRECT_LOOP`; the starting URL is not in that record, so the first return
    to it is followed and the next repeat ends the fetch. At the hop limit, a chain in which any hop set a cookie, or whose
    hops differ from the starting URL only in their query (a cache-buster loop), is `REDIRECT_CHECK`; any other chain ends
    as urllib ends it (`redirect not followed`). Without a cookie store such a loop or chain is a cookie or bot check that
    never ends. One handler serves one fetch (`_open` builds a new one each time): it keeps the start and the cookie seen."""

    def __init__(self) -> None:
        super().__init__()
        self.start = ""
        self.cookie = False

    def http_error_302(self, req, fp, code, msg, headers):  # noqa: D102 - urllib's hook
        if _cancelled():  # the caller gave up on this fetch: no next hop
            fp.close()
            raise _Cancelled()
        self.start = self.start or req.full_url
        self.cookie = self.cookie or bool(headers.get("set-cookie"))
        target = headers.get("location") or headers.get("uri")
        if target:
            new = urllib.parse.urldefrag(urllib.parse.urljoin(req.full_url, target))[0]
            visited = getattr(req, "redirect_dict", {})
            reason = "" if _plain_url(new) else "redirect to a non-http URL"
            if not reason and private_url(new, resolve_host):  # looked up at call time (tests replace it)
                reason = PRIVATE_ADDRESS
            if not reason and new in {req.full_url, *visited}:
                reason = REDIRECT_LOOP
            if not reason and len(visited) >= self.max_redirections \
                    and (self.cookie or all(_only_query_differs(u, self.start) for u in (*visited, new))):
                reason = REDIRECT_CHECK
            if reason:
                fp.close()
                raise _BadRedirect(reason)
        return super().http_error_302(req, fp, code, msg, headers)

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302


# In a fetch's worker thread: `socks`, the sockets it opened, so an overrun can shut them down, and `cancelled`, the event its
# caller sets when it gives up, so the worker stops at its next step instead of going on alone.
_FETCH = threading.local()


class _Cancelled(Exception):
    """The caller of this fetch gave up (its deadline passed): the worker stops. Its result is never read."""


def _cancelled() -> bool:
    """True in a fetch's worker thread whose caller has given up."""
    flag = getattr(_FETCH, "cancelled", None)
    return flag is not None and flag.is_set()


class _Tracked:
    """Connection mixin: once connected, the socket is added to the worker thread's list (`_FETCH.socks`). A worker whose
    caller gave up connects no more: before connecting it stops, and a connection that was made while the caller gave up
    (a slow resolve, connect or TLS handshake) is closed at once, before a request goes out."""

    def connect(self) -> None:
        if _cancelled():
            raise _Cancelled()
        super().connect()
        socks = getattr(_FETCH, "socks", None)
        if socks is not None:
            socks.append(self.sock)
        # The caller sets the flag before it reads this list: a socket added after that read is seen as cancelled here.
        if _cancelled():
            self.close()
            raise _Cancelled()


class _HTTPConnection(_Tracked, http.client.HTTPConnection):
    pass


class _HTTPSConnection(_Tracked, http.client.HTTPSConnection):
    pass


def _pinned_connection(address: tuple[str, int], timeout: object = socket._GLOBAL_DEFAULT_TIMEOUT,
                       source_address: tuple[str, int] | None = None, *args: object, **kwargs: object) -> socket.socket:
    """`socket.create_connection` that resolves the host once (`resolve_host`), refuses with `PRIVATE_ADDRESS` when any of
    its addresses is private or local, and connects to those checked addresses only, so a name cannot resolve to a public
    address for the check and to a private one for the connect (DNS rebinding). The connection keeps the name as its host:
    the Host header, TLS SNI and certificate check are the name's, as without pinning."""
    host, port = address[0], address[1]
    addresses = list(dict.fromkeys(resolve_host(host)))
    if not addresses:
        raise socket.gaierror(socket.EAI_NONAME, "the name does not resolve")
    if any(internal_address(a) for a in addresses):
        raise _BadRedirect(PRIVATE_ADDRESS)
    error: OSError | None = None
    for a in addresses:
        try:
            return socket.create_connection((a, port), timeout, source_address)
        except OSError as e:
            error = e
    raise error


class _Pinned:
    """Connection mixin: connects through `_pinned_connection` (a connection straight to the page's host, no proxy)."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        super().__init__(*args, **kwargs)
        self._create_connection = _pinned_connection


class _PinnedHTTPConnection(_Pinned, _HTTPConnection):
    pass


class _PinnedHTTPSConnection(_Pinned, _HTTPSConnection):
    pass


class _TrackedOpen:
    """Handler mixin: opens with the tracked connection classes, pinned to the checked addresses of the host it connects to
    (`_pinned_connection`), everything else as urllib does. The reader's openers use no proxy (`_opener`), so that host is
    the page's own."""

    _CLASSES = {http.client.HTTPConnection: _PinnedHTTPConnection, http.client.HTTPSConnection: _PinnedHTTPSConnection}

    def do_open(self, http_class, req, **kw):  # noqa: D102 - urllib's hook
        return super().do_open(self._CLASSES.get(http_class, http_class), req, **kw)


class _HTTPHandler(_TrackedOpen, urllib.request.HTTPHandler):
    pass


class _HTTPSHandler(_TrackedOpen, urllib.request.HTTPSHandler):
    pass


class _ServiceOpen(_TrackedOpen):
    """Handler mixin for the fixed-host services (`_service_open`): tracked connections, not pinned, so a proxy (which
    may itself be a local address) can carry them."""

    _CLASSES = {http.client.HTTPConnection: _HTTPConnection, http.client.HTTPSConnection: _HTTPSConnection}


class _ServiceHTTPHandler(_ServiceOpen, urllib.request.HTTPHandler):
    pass


class _ServiceHTTPSHandler(_ServiceOpen, urllib.request.HTTPSHandler):
    pass


def _opener(redirects: type) -> urllib.request.OpenerDirector:
    """urllib's opener with the redirect handler `redirects`, the tracked and pinned connections, no cookie store and no
    proxy: an empty proxy table, so neither the environment (`http_proxy`, `HTTPS_PROXY`, ...) nor the system settings
    (which urllib reads on macOS and Windows) send a request through a proxy. A proxy would resolve the name itself,
    out of reach of the private-address check and the pinning; without one, a name the local resolver does not know (a
    split-DNS intranet name) is never fetched at all (fail closed). Also used by first_reply.py."""
    return urllib.request.build_opener(urllib.request.ProxyHandler({}), redirects, _HTTPHandler, _HTTPSHandler)


def _service_opener(redirects: type) -> urllib.request.OpenerDirector:
    """The opener of the fixed-host services (the reading service `r.jina.ai` and the archive `web.archive.org`): urllib's
    default proxy handling (the environment's `http_proxy`, `HTTPS_PROXY`, `no_proxy`, ... and the system's settings),
    tracked but unpinned connections, no cookie store. Their hosts are fixed in this file, never taken from a page or a
    user, so a proxy that resolves them is no way to a private address."""
    return urllib.request.build_opener(redirects, _ServiceHTTPHandler, _ServiceHTTPSHandler)


def _service_open(req: urllib.request.Request, timeout: float) -> object:
    """Open a request to a fixed-host service (`_service_opener`), following redirects safely (`_SafeRedirect`)."""
    return _service_opener(_SafeRedirect).open(req, timeout=timeout)


def _open(req: urllib.request.Request, timeout: float) -> object:
    """Open `req` with `_opener`: no proxy, no cookie store, safe redirects, and connections whose sockets the fetch's
    deadline can shut down. A URL whose host is or resolves to a private or local address (`private_url`) is refused with
    `PRIVATE_ADDRESS` before any connection, at the start and at every redirect hop (`_SafeRedirect`), and the connection
    goes only to the addresses checked at the connect (`_pinned_connection`), so DNS rebinding between the check and the
    connect gains nothing."""
    if private_url(req.full_url, resolve_host):  # looked up at call time (tests replace it)
        raise _BadRedirect(PRIVATE_ADDRESS)
    return _opener(_SafeRedirect).open(req, timeout=timeout)


def _read_body(stream: object, deadline: float) -> bytes | None:
    """Up to `_MAX_BODY + 1` bytes of `stream`, read in chunks; None when the deadline passes first or the caller gave up.
    urllib's timeout bounds each socket read only, so a server that sends one byte at a time would otherwise hold the fetch
    for ever."""
    read = getattr(stream, "read1", None) or stream.read
    parts: list[bytes] = []
    size = 0
    while size <= _MAX_BODY:
        if time.monotonic() > deadline or _cancelled():
            return None
        chunk = read(min(_CHUNK, _MAX_BODY + 1 - size))
        if not chunk:
            break
        parts.append(chunk)
        size += len(chunk)
    return None if time.monotonic() > deadline else b"".join(parts)


def _bounded(url: str, status: int, headers: dict[str, str], raw: bytes, route: str) -> Fetched:
    """A `Fetched` whose body past `_MAX_BODY` is cut there and marked."""
    if len(raw) > _MAX_BODY:
        return Fetched(url, status, headers, raw[:_MAX_BODY], route, "body over 15 MB")
    return Fetched(url, status, headers, raw, route)


def _reply(url: str, status: int, headers: object, raw: bytes, route: str) -> Fetched:
    """A `Fetched` from an HTTP reply: header names lower-cased, the headers only a route sets dropped, the body bounded."""
    heads = {str(k).lower(): str(v) for k, v in headers.items()}
    for name in _ROUTE_HEADERS:
        heads.pop(name, None)
    return _bounded(url, status, heads, raw, route)


def _cut_reply(url: str, status: int, headers: object, route: str) -> Fetched:
    """A reply's status and headers without its body, marked `BODY_CUT`: what `_fetch` returns when the body breaks off
    or runs past the deadline. Recorded for `_get` at once (the status is known before the body), so `_get` keeps it if
    it gives up on the worker while the body is read. `_fetch` makes one only for a reply that must keep its status."""
    marked = _reply(url, status, headers, b"", route)
    marked.headers[BODY_CUT] = "1"
    cut = getattr(_FETCH, "cut", None)
    if isinstance(cut, list):
        cut.append(marked)
    return marked


def _get(target: str, accept: str, route: str, timeout: float, opener: Opener, page_url: str = "") -> Fetched:
    """GET `target` with the generic headers within `timeout` seconds in all (`_fetch`). One wall-clock deadline covers the
    whole fetch: connecting, the headers, every redirect hop and the body run in a daemon worker thread that the caller
    waits for at most `timeout` seconds. urllib's own timeout bounds each socket read only, so a server that drips its
    headers or stalls each hop would otherwise hold the fetch for as long as it likes. On overrun the result is `timeout`
    without a body, unless the status and headers already came and must be kept (an HTTP error, or a reply with a
    challenge header: `_fetch` marks it `BODY_CUT`), and the worker is cancelled: the flag it shares is set and
    the sockets it opened are shut down, so its blocked read ends at once and it closes them itself. A worker still resolving, connecting or in a TLS handshake finishes
    that step (bounded by the socket timeout), then closes the new connection without sending a request; it follows no
    further redirect and reads no further body. Being a daemon thread it never keeps the process from exiting.

    Known gap: a reply whose headers themselves drip past the deadline (a 403 among them) ends as `timeout`, because its
    status line is read with the headers and is not seen before they end; the chain then treats it as a failed direct
    read, not as a refusal."""
    socks: list[socket.socket] = []
    done: list[Fetched] = []
    cut: list[Fetched] = []  # a reply whose status and headers came before its body and must be kept (`_fetch`)
    cancelled = threading.Event()

    def work() -> None:
        _FETCH.socks, _FETCH.cancelled, _FETCH.cut = socks, cancelled, cut
        try:
            done.append(_fetch(target, accept, route, timeout, opener, page_url))
        except BaseException:  # a worker never dies with a traceback; _fetch already turns every Exception into a reason
            done.append(_no_reply(page_url or target, route, "network error"))

    worker = threading.Thread(target=work, name="pagelib-fetch", daemon=True)
    worker.start()
    worker.join(timeout)
    if worker.is_alive() or not done:
        cancelled.set()  # before the list is read: see `_Tracked.connect`
        for sock in list(socks):
            try:
                socket.socket.shutdown(sock, socket.SHUT_RDWR)  # the plain socket's call, also for a TLS socket
            except OSError:  # already closed
                pass
        return cut[0] if cut else _no_reply(page_url or target, route, "timeout")
    return done[0]


def _fetch(target: str, accept: str, route: str, timeout: float, opener: Opener, page_url: str = "") -> Fetched:
    """The fetch `_get` runs in its worker. An HTTP error status comes back with its body and headers (the failure rule
    needs them); every other failure is status 0 with a short reason, and a body cut by the deadline is dropped, not
    judged. An HTTP error reply, or another reply with a challenge header (`_challenge_header`), keeps its status and
    headers even when its body breaks off or runs past the deadline: then it comes back without a body and marked
    `BODY_CUT`, so a 403 or 429 stays a refusal (a wall, fail closed: `_refusal_wall`) and a challenge stays a bot
    check, and neither becomes a timeout that the chain would hand to a reading service. A cut 404 or 410 keeps its status too
    (gone). `page_url` names the page for a service route (the result's URL); without it the URL after redirects is
    recorded."""
    deadline = time.monotonic() + timeout
    req = urllib.request.Request(target, headers={"User-Agent": USER_AGENT, "Accept": accept, "Accept-Encoding": "identity"})
    try:
        with opener(req, timeout=timeout) as r:
            heads = {str(k).lower(): str(v) for k, v in r.headers.items()}
            marked = None
            if _challenge_header(heads):
                marked = _cut_reply(page_url or r.geturl(), r.status, r.headers, route)
            try:
                raw = _read_body(r, deadline)
            except Exception:
                if marked is None:
                    raise
                raw = None
            if raw is None:
                return marked or _no_reply(page_url or target, route, "timeout")
            return _reply(page_url or r.geturl(), r.status, r.headers, raw, route)
    except _BadRedirect as e:
        return _no_reply(page_url or target, route, e.reason)
    except urllib.error.HTTPError as e:
        if 300 <= e.code < 400:
            return _no_reply(page_url or target, route, "redirect not followed")
        url = page_url or e.filename or target
        marked = _cut_reply(url, e.code, e.headers or {}, route)
        try:
            raw = _read_body(e, deadline)
        except Exception:  # a broken error body is still an HTTP error reply, marked as cut
            raw = None
        if raw is None:
            return marked
        return _reply(url, e.code, e.headers or {}, raw, route)
    except (TimeoutError, socket.timeout):  # two types until Python 3.10
        return _no_reply(page_url or target, route, "timeout")
    except urllib.error.URLError as e:
        if isinstance(e.reason, (TimeoutError, socket.timeout)):
            return _no_reply(page_url or target, route, "timeout")
        return _no_reply(page_url or target, route, f"network error: {type(e.reason).__name__}")
    except Exception as e:  # any other fault of the connection: a failed route, never an exception
        return _no_reply(page_url or target, route, f"network error: {type(e).__name__}")


def direct(url: str, opener: Opener = _open, timeout: float = _DIRECT_TIMEOUT) -> Fetched:
    """The site's own reply, fetched with urllib: generic client name, `Accept-Encoding: identity`, no cookies, at most
    15 MB within `timeout` seconds in all, redirects followed and the final URL recorded. A non-ASCII URL is encoded for
    the request (IDNA host, percent-encoded path and query)."""
    target = _request_url(url)
    if target is None:
        return _no_reply(url, "direct", "unsupported URL")
    return _get(target, _ACCEPT, "direct", timeout, opener)


def jina(url: str, opener: Opener = _service_open, timeout: float = _JINA_TIMEOUT) -> Fetched:
    """Jina's keyless reader: `https://r.jina.ai/<url>` with `Accept: text/plain` (the J3 request), as plain text. Its
    `URL Source:` line, when the reply's head has one, becomes the reply URL, and its `Final URL:` line the final address
    (`FINAL_URL`). A `Warning: Target URL returned error <code>` line there is read by `target_error`."""
    target = _request_url(url)
    if target is None:
        return _no_reply(url, "jina", "unsupported URL")
    got = _get("https://r.jina.ai/" + target, "text/plain", "jina", timeout, opener, page_url=url)
    head = _reply_head(got) if "\nMarkdown Content:" in got.raw[:_REPLY_HEAD].decode("utf-8", "replace") else ""
    if m := _URL_SOURCE_LINE.search(_reply_head(got)):
        got.headers[REPLY_URL] = m.group(1)
    if m := _FINAL_URL_LINE.search(head):
        got.headers[FINAL_URL] = m.group(1)
    return got


def _mcporter(args: list[str], url: str, route: str, run: Runner, timeout: float) -> tuple[dict, None] | tuple[None, Fetched]:
    """Call an MCP tool through `mcporter call ... --output json` (a list, no shell, a timeout). The process gets `timeout`
    seconds in all and mcporter waits for the service a little less (150 of the default 180 s), so it can still answer.
    Returns the reply object, or a failed `Fetched` whose reason holds no text of the reply."""
    wait = max(1.0, timeout - min(30.0, timeout / 6))
    cmd = ["mcporter", "call", *args, "--output", "json", "--timeout", str(int(wait * 1000))]
    try:
        r = run(cmd, capture_output=True, timeout=timeout)
    except FileNotFoundError:
        return None, _no_reply(url, route, "mcporter not installed")
    except subprocess.TimeoutExpired:
        return None, _no_reply(url, route, "mcporter timed out")
    except OSError:
        return None, _no_reply(url, route, "mcporter could not start")
    if len(r.stdout or b"") > _MAX_SERVICE_JSON:
        return None, _no_reply(url, route, "service reply over 32 MB")
    try:
        reply = json.loads(r.stdout or b"")
    except (ValueError, RecursionError):
        return None, _no_reply(url, route, f"mcporter exit {r.returncode}" if r.returncode else "service reply is not JSON")
    if not isinstance(reply, dict):
        return None, _no_reply(url, route, "service error")
    if reply.get("error") or reply.get("issue"):
        issue = reply.get("issue")
        code = issue.get("statusCode") if isinstance(issue, dict) else None
        if isinstance(code, int) and 100 <= code <= 599:
            return None, Fetched(url, code, {}, b"", route, f"service error (HTTP {code})")
        return None, _no_reply(url, route, "service error")
    if r.returncode:
        return None, _no_reply(url, route, f"mcporter exit {r.returncode}")
    return reply, None


def parallel(url: str, run: Runner = subprocess.run, timeout: float = _SERVICE_TIMEOUT) -> Fetched:
    """Parallel's keyless fetch (`parallel.web_fetch`, full content, live fetch allowed), the J3 call, within `timeout`
    seconds. A live service route: never called for a page that refuses scripts."""
    if not _plain_url(url):
        return _no_reply(url, "parallel", "unsupported URL")
    config = str(Path(_PARALLEL_CONFIG).expanduser())
    payload = json.dumps({"urls": [url], "full_content": True, "allow_live_fetch": True})
    reply, failed = _mcporter(["--config", config, "parallel.web_fetch", "--args", payload], url, "parallel", run, timeout)
    if failed:
        return failed
    results = reply.get("results")
    if reply.get("errors") or not isinstance(results, list) or not results or not isinstance(results[0], dict):
        return _no_reply(url, "parallel", "service error")
    first = results[0]
    text = first.get("full_content")
    if not isinstance(text, str) or not text.strip():  # excerpts are parts of the page out of their context, never the page
        excerpts = first.get("excerpts")
        held = isinstance(excerpts, list) and any(isinstance(e, str) and e.strip() for e in excerpts)
        return _no_reply(url, "parallel", "excerpts only" if held else "empty body")
    headers = dict(_TEXT_REPLY)
    if isinstance(first.get("url"), str):
        headers[REPLY_URL] = first["url"]
    return _bounded(url, 200, headers, text.encode("utf-8"), "parallel")


def exa(url: str, run: Runner = subprocess.run, timeout: float = _SERVICE_TIMEOUT) -> Fetched:
    """Exa's page fetch (`exa.web_fetch_exa`, one URL, up to 400,000 characters), the J3 call, within `timeout` seconds.
    A service route, not a copy:
    with no maximum age sent, Exa serves its cached copy or fetches the page live. Its `URL:` line, when the reply's head
    has one, becomes the reply URL. Its `Published:` line is the service's own date (`pagedates.SERVICE_KIND`), no copy
    date: Exa sets no `COPY_DATE`."""
    if not _plain_url(url):
        return _no_reply(url, "exa", "unsupported URL")
    payload = json.dumps({"urls": [url], "maxCharacters": 400000})
    reply, failed = _mcporter(["exa.web_fetch_exa", "--args", payload], url, "exa", run, timeout)
    if failed:
        return failed
    content = reply.get("content")
    if not isinstance(content, list):
        return _no_reply(url, "exa", "service error")
    text = "\n".join(c["text"] for c in content if isinstance(c, dict) and c.get("type") == "text" and isinstance(c.get("text"), str))
    if reply.get("isError") or re.match(r"\s*(?:Error|Failed)", text[:200]):
        return _no_reply(url, "exa", "service error")
    headers = dict(_TEXT_REPLY)
    if m := _URL_LINE.search(text[:_REPLY_HEAD]):
        headers[REPLY_URL] = m.group(1)
    return _bounded(url, 200, headers, text.encode("utf-8"), "exa")


# ---- The archive route
#
# The Internet Archive's capture list (CDX, the newest thirty captures, every status and every spelling of the page) decides
# what the archive holds for a page: a copy (the newest good capture), a move (a run of permanent redirects at the end) or a
# removal (a 404 or 410 after the last good capture); H1 section 5.2, with the rule of fix rounds 1 and 2 (`archive_state`).
# The route only ever contacts the archive's own address, never the site: after a refusal it is the one route `read` may
# still call. Six requests at most (the list, up to four redirect captures, then the copy, as `archive` says); no
# redirect followed, no retry. Every address it sends or reports is built from the asked page's own encoded form, never from the list's text.

ARCHIVE = "https://web.archive.org"  # the archive's own address: the only host the archive route contacts
_CDX_FIELDS = ("timestamp", "original", "statuscode", "digest", "mimetype")
# The newest thirty rows: one request (1 to 3 s live). A busy page fills them in about a day, a quiet one in months; the
# rows mix the page's spellings. `collapse=digest` is not used: with a negative limit it does not collapse reliably.
_CDX_LIMIT = -30
# Worst case of one archive read: up to six requests (the list, `_REDIRECT_READS` redirect captures, the copy), and
# `timeout` (default `_ARCHIVE_TIMEOUT`, 180 s) covers all of them together; each request also has the direct route's
# whole-fetch deadline (60 s). A request is not sent once the time is used, so six requests never take longer than 180 s.
_CAPTURE_TIME = re.compile(r"\d{14}")
_CAPTURE_STATUS = re.compile(r"\d{3}|-")  # `-` marks a revisit record: the same content as an earlier capture with its digest
_REVISIT = "-"
_PERMANENT = frozenset({"301", "308"})  # the only redirects that are evidence of a move
_REMOVALS = frozenset({"404", "410"})
_ANSWERS = frozenset({"200"}) | _REMOVALS  # the page answered under that spelling: it did not redirect
# Rank of a status among captures with the same timestamp (higher is newer), so the order of the list never changes the
# state; a good capture ranks newest.
_TIE_RANK = {"301": 0, "308": 0, "404": 1, "410": 1, _REVISIT: 2, "200": 3}
_ARCHIVE_PATH = re.compile(r"/web/\d{1,14}(?:[a-z]{2}_)?/(.+)", re.S)  # an archive address: /web/<timestamp>[id_]/<original>
UNREADABLE_LIST = "archive: capture list not readable"
SAME_PAGE = "archive: newest capture redirects to the same page"
SAME_PAGES = "archive: newest captures redirect to the same page"  # several spellings in turn, and nothing else to read
UNREADABLE_REDIRECT = "archive: redirect capture not readable"  # the capture listed as a redirect answered with no redirect
# Redirect captures one read may read, one per spelling: a page's spellings are http or https, with or without `www.`
# (other spellings, such as a trailing slash, count toward the same bound).
_REDIRECT_READS = 4
_UNSEEN_START = "at least "  # a run that begins at its spelling's first listed row may have begun before the list's window


@dataclass
class ArchiveState:
    """What the capture list says about a page. `kind` is `copy` (the newest good capture, or a revisit whose original is
    not in the list: `timestamp`, `age_days`), `moved` (`since` is the date of the first capture of the final run of
    permanent redirects of the newest capture's spelling, `at least <date>` when that run begins at the spelling's first
    listed row, and `timestamp` the run's newest capture, whose `Location` names the current target; `last_seen` the
    newest good capture before the run; `before` the state of the captures without that run, used when the redirect leads to the same page),
    `removed` (`last_seen` is the date of the newest good capture, empty when none is listed; `since` the date of the first
    404 or 410 after it) or `none`. Dates are UTC, YYYY-MM-DD. No field holds text of the list: the route builds every
    address from the asked page."""

    kind: str
    timestamp: str = ""
    age_days: int = 0
    since: str = ""
    last_seen: str = ""
    before: ArchiveState | None = None


@dataclass(frozen=True)
class _Capture:
    """One well-formed row of the capture list. `status` is a revisit's resolved status, or `-` when unresolved."""

    timestamp: str
    original: str
    status: str
    digest: str

    def order(self) -> tuple[str, int, str, str]:
        """The merge order: by time, then by `_TIE_RANK`, then by spelling and digest, so equal rows sort the same anyway."""
        return self.timestamp, _TIE_RANK.get(self.status, -1), self.original, self.digest


def _capture_day(timestamp: str) -> date | None:
    """The UTC date of a 14-digit capture timestamp; None when it is not a real date and time."""
    try:
        return datetime.strptime(timestamp, "%Y%m%d%H%M%S").date()
    except ValueError:
        return None


def _day(timestamp: str) -> str:
    return _capture_day(timestamp).isoformat()


def _well_formed(captures: object) -> list[_Capture]:
    """The rows with a real 14-digit timestamp, a non-empty `original` and a status of three digits or `-`; others skipped."""
    rows = []
    for c in captures if isinstance(captures, list) else []:
        if not isinstance(c, dict):
            continue
        ts, original, status, digest = (c.get(k) for k in ("timestamp", "original", "statuscode", "digest"))
        if isinstance(ts, str) and _CAPTURE_TIME.fullmatch(ts) and _capture_day(ts) and isinstance(original, str) and original \
                and isinstance(status, str) and _CAPTURE_STATUS.fullmatch(status):
            rows.append(_Capture(ts, original, status, digest if isinstance(digest, str) else ""))
    return rows


def _resolved(rows: list[_Capture]) -> list[_Capture]:
    """Step 1: each revisit takes the status of the newest capture at or before it with its digest, in any spelling; one
    without such a capture keeps `-`."""
    latest: dict[str, str] = {}  # digest -> status of the newest capture with it so far
    out = []
    for r in sorted(rows, key=lambda r: (r.timestamp, r.status == _REVISIT, r.order())):  # a base before its revisit
        if r.status != _REVISIT and r.digest:
            latest[r.digest] = r.status
        elif r.status == _REVISIT and r.digest in latest:
            r = replace(r, status=latest[r.digest])
        out.append(r)
    return out


def _newest(rows: list[_Capture], today: date) -> ArchiveState:
    """Step 4 on rows merged oldest first: the newest capture decides. For a move, `before` is the same rule on the rows
    left without the final redirect run of the newest capture's spelling (the route's step 5)."""
    if not rows:
        return ArchiveState("none")
    newest = rows[-1]
    good = [i for i, r in enumerate(rows) if r.status == "200"]
    if newest.status in _PERMANENT:
        own = [r for r in rows if r.original == newest.original]
        start = len(own) - 1
        while start and own[start - 1].status in _PERMANENT:
            start -= 1
        first, run = own[start], set(own[start:])
        seen = [rows[i] for i in good if rows[i].order() < first.order()]
        return ArchiveState("moved", newest.timestamp, since=(_UNSEEN_START if start == 0 else "") + _day(first.timestamp),
                            last_seen=_day(seen[-1].timestamp) if seen else "",
                            before=_newest([r for r in rows if r not in run], today))
    if newest.status in _REMOVALS:
        last = good[-1] if good else -1
        gone = next(r for r in rows[last + 1:] if r.status in _REMOVALS)  # the newest row is one, so there is a first
        return ArchiveState("removed", gone.timestamp, since=_day(gone.timestamp),
                            last_seen=_day(rows[last].timestamp) if good else "")
    return ArchiveState("copy", newest.timestamp, age_days=max(0, (today - _capture_day(newest.timestamp)).days))


def archive_state(captures: list[dict], today: date) -> ArchiveState:
    """What the archive holds for a page, from its capture list (dicts with `timestamp`, `original`, `statuscode`,
    `digest`, `mimetype`; every row a spelling of the one page). A pure rule: `today` gives a copy's age (0 for a capture
    dated after it); the clock is never read here, and nothing raises (malformed rows are skipped, any order and any
    duplicate timestamps give one answer).

    1. Revisits (`-`) are resolved by digest over all rows, whatever their spelling; one whose original is not in the list
       stays a copy candidate. Why: a busy page's thirty rows are mostly repeats, and the stored bytes can still be read.
    2. No spelling's rows are dropped because another spelling answered: the merged newest capture decides (step 4). Why:
       an answer of one spelling while another redirects says nothing about which came last; dropping the run hid moves.
    3. Only permanent redirects (301, 308) count as moves; temporary ones (302, 303, 307), 403 (the archive's crawler was
       refused), server errors and other statuses are dropped before runs are looked for. Why: they say nothing lasting
       about the page, so they neither start nor lengthen a run.
    4. All spellings are merged by time (ties by `_TIE_RANK`, a good capture newest) and the newest capture decides: a 200
       or an unresolved revisit is a copy; a permanent redirect is a move since the first capture of its spelling's final
       run of permanent redirects (`at least` that date when the run begins at the spelling's first listed row: the list's
       window may hide its start), with `before` the same rule on the rows left without that run; a 404 or 410 is a
       removal, last seen at the newest 200 before it and since the first 404 or 410 after that. Why: only the newest state
       of the page is its state; an older good copy is never offered over a later move or removal.
    5. and 6. are the route's (`archive`): it reads the newest redirect capture of the run (the current target; the run's
       first capture only dates it); when that leads to the same page it takes `before` (only that spelling's run
       removed), and calls a redirect to a home page a removal. Why: only the stored redirect names its target, and the
       everyday http to https redirect of one spelling hides nothing of another.
    7. Never raises. Why: a list the rule cannot read is the route's failure, never the reader's crash."""
    rows = [r for r in _resolved(_well_formed(captures)) if r.status in _PERMANENT | _ANSWERS or r.status == _REVISIT]
    return _newest(sorted(rows, key=_Capture.order), today)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Returns a redirect reply as it is, never following it: the archive route reads a captured redirect's `Location`
    itself, and a copy the archive redirects elsewhere is not the capture the list named."""

    def http_error_302(self, req, fp, code, msg, headers):  # noqa: D102 - urllib's hook
        return fp

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302


def _archive_open(req: urllib.request.Request, timeout: float) -> object:
    """Open a request to the archive (`_service_opener`: the environment's or system's proxy, no cookie store) and follow
    no redirect."""
    return _service_opener(_NoRedirect).open(req, timeout=timeout)


def _today() -> date:
    return datetime.now(timezone.utc).date()


def _page_key(url: str) -> tuple[str, ...]:
    """`_url_key` of an http(s) URL with a `user@` part and a trailing dot of the host dropped: the archive lists these
    spellings under the same page, so the route counts them as the page (they are never sent: every address the route
    sends is the asked page's own). Another scheme gets a key no URL has."""
    try:
        parts = urllib.parse.urlsplit(url)
        host, port = (parts.hostname or "").rstrip("."), parts.port
    except ValueError:
        return ("",)
    if parts.scheme.lower() not in ("http", "https"):
        return ("",)
    netloc = (f"[{host}]" if ":" in host else host) + ("" if port is None else f":{port}")
    return _url_key(urllib.parse.urlunsplit((parts.scheme, netloc, parts.path, parts.query, "")))


def _capture_list(reply: object, url: str) -> list[dict] | None:
    """The captures of `url` in the archive's JSON reply (a header row, then one row per capture), as dicts. Rows of
    another page (as `_page_key` compares them) are dropped; a row of another length is skipped. None when the reply is
    not such a list."""
    if not isinstance(reply, list):
        return None
    if not reply:
        return []
    header = reply[0]
    if not isinstance(header, list) or not {"timestamp", "original", "statuscode"} <= {h for h in header if isinstance(h, str)}:
        return None
    rows = [dict(zip(header, row)) for row in reply[1:] if isinstance(row, list) and len(row) == len(header)]
    key = _page_key(url)
    return [r for r in rows if isinstance(r.get("original"), str) and _page_key(r["original"]) == key]


def _archive_json(target: str, opener: Opener, timeout: float) -> object:
    """The archive's JSON reply at `target`, fetched like any page; None when the fetch failed or the body is not JSON."""
    got = _get(target, "application/json", "archive", timeout, opener)
    if got.error or got.status != 200:
        return None
    try:
        return json.loads(got.raw)
    except (ValueError, RecursionError):
        return None


def _moved_to(location: str, request: str, page: str) -> str:
    """The new address a captured redirect names, in the route's own encoded form (`_request_url`: IDNA host, encoded
    path and query, no fragment): from an archive address (`/web/<timestamp>[id_]/<url>`) its embedded URL, else the
    `Location` itself resolved against `page` (the asked page's encoded form). Empty when there is none or it is not a
    plain http(s) URL."""
    if not location:
        return ""
    try:
        if urllib.parse.urlsplit(location).scheme or location.startswith(("//", "/web/")):
            # joined by hand for a path: urljoin would fold the `//` of the URL embedded in an archive address
            absolute = ARCHIVE + location if location.startswith("/web/") else urllib.parse.urljoin(request, location)
            parts = urllib.parse.urlsplit(absolute)
            if parts.hostname == urllib.parse.urlsplit(ARCHIVE).hostname:  # an archive address names the URL it holds, or nothing
                m = _ARCHIVE_PATH.fullmatch(absolute.split(parts.netloc, 1)[1])
                new = m.group(1) if m else ""
            else:
                new = absolute
        else:
            new = urllib.parse.urljoin(page, location)
        return _request_url(urllib.parse.urldefrag(new)[0]) or ""
    except ValueError:
        return ""


def _home_page(url: str) -> bool:
    """True when `url` is a site's home page: its path is empty or `/` and its query is empty (`/?p=42` is another page)."""
    key = _url_key(url)
    return len(key) == 4 and key[2] == "/" and not key[3]


# GUESS: to be judged on real pages. On the asked side a home page is also asked with a query (a tracking or referrer tag)
# or by its index file (`index.html`, `default.aspx`): a last path segment `index.*` or `default.*`.
_INDEX_FILE = re.compile(r"(?:index|default)\.[^/]+", re.I)


def _asked_home(url: str) -> bool:
    """True when the asked `url` is a home page: its path is empty or `/` (with any query), or it ends in an index file."""
    key = _url_key(url)
    return len(key) == 4 and (key[2] == "/" or bool(_INDEX_FILE.fullmatch(key[2].rsplit("/", 1)[-1])))


def _sent_home(url: str, target: str) -> bool:
    """The one home-page rule: True when a page of a site that is not a home page (`url`, `_asked_home`) leads to the same
    site's home page (`target`, `_same_site`). A site sends the visitors of a deleted page home; the home page is not the
    page's content. A shortener or another site that lands on a home page is not sent home. Used by `read` (the direct
    fetch's final address) and by the archive route (a captured redirect). GUESS: to be judged on real pages."""
    return _home_page(target) and not _asked_home(url) and _same_site(url, target)


def _removed(last_seen: str, why: str = "") -> str:
    """The reason of a removal: fixed text and dates only."""
    seen = f"last seen {last_seen}" if last_seen else "no good capture listed"
    return f"removed ({why}, {seen})" if why else f"removed ({seen})"


def archive(url: str, opener: Opener = _archive_open, timeout: float = _ARCHIVE_TIMEOUT,
            get_json: Callable[[str], object] | None = None, clock: Callable[[], date] = _today) -> Fetched:
    """The Internet Archive's view of `url`, from its capture list (`get_json`, by default fetched with `opener`) and its
    captures, fetched with `opener` like the direct route (generic client name, `Accept-Encoding: identity`, no cookies,
    15 MB, a whole-fetch deadline per request) but following no redirect. `timeout` covers all of its requests together: a
    request gets the smaller of `_DIRECT_TIMEOUT` and the time left, and none is sent once the time is used (`timeout`).
    Only the archive's own host is ever contacted, and every address is built from the asked page's encoded form, never from the list's text.

    A copy is the stored bytes (`id_`, without the archive's toolbar) under the asked URL, with the headers `COPY_DATE`,
    `COPY_AGE` (days, by `clock`) and `COPY_ADDRESS` (the archive address to cite). For a move (`archive_state`) the second
    request reads the run's newest redirect capture (where the page redirects now; an older one of the run may name a
    target the page has since left). A capture address already read (two spellings captured in the same second share it)
    is not asked again: its reply is used. A read with no reply fails the route with the fetch's own reason (`timeout`,
    `network error: ...`), and a reply that is not a redirect with `UNREADABLE_REDIRECT`: neither is evidence of a move.
    5. when its `Location` leads to the same page (`_page_key`), that spelling did not move: `before` stands (the list
       without that spelling's run). A copy there is fetched next, a removal needs no request, and a move of another
       spelling has its redirect capture read next, with the same step again; each spelling's redirect is read once, at
       most `_REDIRECT_READS` in all. Nothing left after the first is `SAME_PAGE`; nothing left after several, or the bound
       reached, is `SAME_PAGES`. Why: a spelling that redirected to the page itself says nothing about it or the others,
       and a page often has two or three such canonicalising spellings.
    6. when it leads to a home page while the asked page is not one, the page was removed (last seen at its newest good
       capture) and nothing is followed. Why: a site sends a deleted page's visitors home; the home page is not its content.
    Otherwise it is `error="moved"` with the new address in `location` when the redirect names one, and its date in
    `MOVED_SINCE`; the new address is not fetched here. A removal or no capture is a failed route. Never raises."""
    wire = _request_url(url)
    if wire is None:
        return _no_reply(url, "archive", "unsupported URL")
    deadline = time.monotonic() + timeout

    def left() -> float:
        """Seconds the next request may take: its own limit or the time left of the whole read, whichever is smaller."""
        return min(_DIRECT_TIMEOUT, deadline - time.monotonic())

    listing = f"{ARCHIVE}/cdx/search/cdx?url={urllib.parse.quote(wire, safe='')}&output=json&fl={','.join(_CDX_FIELDS)}&limit={_CDX_LIMIT}"
    try:
        captures = _capture_list((get_json or (lambda target: _archive_json(target, opener, left())))(listing), url)
        state = archive_state(captures, clock()) if captures is not None else None
    except Exception:  # a broken list, fetcher or clock is an unreadable list, never an exception
        state = None
    if state is None:
        return _no_reply(url, "archive", UNREADABLE_LIST)
    same_page = 0  # spellings whose redirect leads to the asked page itself
    answers: dict[str, Fetched] = {}  # capture timestamp -> its reply: one capture address is never asked twice
    while state.kind == "moved":
        target = f"{ARCHIVE}/web/{state.timestamp}id_/{wire}"
        if state.timestamp not in answers:
            if len(answers) == _REDIRECT_READS:  # only reached when every read so far led to the page itself
                return _no_reply(url, "archive", SAME_PAGES)
            if left() <= 0:
                return _no_reply(url, "archive", "timeout")
            answers[state.timestamp] = _get(target, _ACCEPT, "archive", left(), opener)
        got = answers[state.timestamp]
        if got.status == 0:
            return _no_reply(url, "archive", got.error or "no reply")
        if not 300 <= got.status < 400:
            return _no_reply(url, "archive", UNREADABLE_REDIRECT)
        new = _moved_to(_headers(got).get("location", ""), target, wire)
        if new and _page_key(new) == _page_key(url):
            same_page += 1
            state = state.before or ArchiveState("none")
            if state.kind == "none":
                return _no_reply(url, "archive", SAME_PAGE if same_page == 1 else SAME_PAGES)
        elif new and _sent_home(url, new):
            return _no_reply(url, "archive", _removed(state.last_seen, "now redirects to the home page"))
        else:
            headers = {MOVED_SINCE: state.since, **({"location": new} if new else {})}
            return Fetched(url, 0, headers, b"", "archive", "moved")
    if state.kind == "copy" and left() <= 0:
        return _no_reply(url, "archive", "timeout")
    if state.kind == "none":
        return _no_reply(url, "archive", "no capture")
    if state.kind == "removed":
        return _no_reply(url, "archive", _removed(state.last_seen))
    got = _get(f"{ARCHIVE}/web/{state.timestamp}id_/{wire}", _ACCEPT, "archive", left(), opener)
    if got.status == 0:
        return _no_reply(url, "archive", got.error or "no reply")
    if 300 <= got.status < 400:
        return _no_reply(url, "archive", "archive: copy not served at its capture address")
    got.url = url
    got.headers.update({COPY_DATE: _day(state.timestamp), COPY_AGE: str(state.age_days),
                        COPY_ADDRESS: f"{ARCHIVE}/web/{state.timestamp}/{wire}"})
    return got


ROUTES: dict[str, Route] = {"direct": direct, "jina": jina, "parallel": parallel, "exa": exa, "archive": archive}


# ---- Chain
#
# Which route is tried when is data: `routes.tsv` next to this file, one row per page class (`first`, `fallbacks` tried in
# order while the previous route failed, `copies` tried last and labelled). The class comes from the direct reply; a reply
# that is neither a PDF nor a workbook uses the `html` row. A reply that refuses scripts uses the `refused` row, and `read`
# calls only copy routes for it whatever table it is given. A page the site says does not exist (404, 410) skips the live
# fallbacks and goes to its copies. The code holds no site names, hosts or per-site rules.

Row = tuple[str, list[str], list[str]]
ROUTES_FILE = Path(__file__).with_name("routes.tsv")
_TABLE_HEADER = ["class", "first", "fallbacks", "copies"]
_TABLE_CLASSES = ("html", "pdf", "spreadsheet", "refused")
# Routes that serve a stored copy, never a live fetch: the only ones a `copies` column may name and the only ones `read`
# calls after a refusal. Exa is not one: without a maximum age it fetches live when it has no copy.
_COPY_ROUTES = frozenset({"archive"})
SENT_HOME = "not fetched: " + _WARNINGS["home"]  # the direct fetch of a page that is not a home page ended on one
_READ_NOTES = {"exa": "read through exa (a cached copy or its own fetch)"}  # default: "read through <route>"
# The time budget (`read`'s `time_left`): each route's own limit in seconds (the default of its `timeout` parameter), the
# status of a route not called because the budget was used, and the time a route needs at least to be worth calling.
ROUTE_SECONDS = {"direct": _DIRECT_TIMEOUT, "jina": _JINA_TIMEOUT, "parallel": _SERVICE_TIMEOUT, "exa": _SERVICE_TIMEOUT,
                 "archive": _ARCHIVE_TIMEOUT}
SKIPPED = "skipped: time budget used"
_MIN_ROUTE_SECONDS = 5.0  # GUESS: a fetch with less time than this rarely finishes (the J3 direct fetches took 0.3 to 4 s)
# The file's content today (J3 section 4, with Exa as a service), used when the file or a table argument is broken.
BUILTIN_ROUTES: dict[str, Row] = {
    "html": ("direct", ["parallel", "jina", "exa"], ["archive"]),
    "pdf": ("direct", ["parallel"], ["archive"]),
    "spreadsheet": ("direct", ["jina"], ["archive"]),
    "refused": ("direct", [], ["archive"]),
}


class RouteTable(dict):
    """The route order per page class; `broken` is True when the file was missing or broken and the built-in order stands in."""

    def __init__(self, rows: dict[str, Row], broken: bool = False) -> None:
        super().__init__(rows)
        self.broken = broken


def _builtin() -> dict[str, Row]:
    return {k: (first, list(fallbacks), list(copies)) for k, (first, fallbacks, copies) in BUILTIN_ROUTES.items()}


def _names(cell: str) -> list[str]:
    return [n.strip() for n in cell.split(",") if n.strip()]


def _row_ok(klass: object, first: object, fallbacks: list, copies: list) -> bool:
    """One row's checks: a known class; `direct` first (the class and a refusal are known only after the direct fetch);
    every other name a known route other than `direct`, none twice; copies only copy routes; no fallbacks for a refusal."""
    names = fallbacks + copies
    known = all(isinstance(n, str) and n in ROUTES and n != "direct" for n in names)
    return klass in _TABLE_CLASSES and first == "direct" and known and len(set(names)) == len(names) \
        and set(copies) <= _COPY_ROUTES and not (klass == "refused" and fallbacks)


def _parse_routes(lines: list[str]) -> dict[str, Row]:
    """The rows of a route file; ValueError when the file is broken: no header, a row with more than four columns, a
    duplicate class, or a row that fails `_row_ok`. Blank lines and `#` comment lines (indented or not) are skipped."""
    lines = [line for line in lines if line.strip() and not line.lstrip().startswith("#")]
    if not lines or lines[0].split("\t") != _TABLE_HEADER:
        raise ValueError("no header")
    rows: dict[str, Row] = {}
    for line in lines[1:]:
        cells = line.split("\t")
        if len(cells) > len(_TABLE_HEADER):
            raise ValueError("too many columns")
        klass, first, fallbacks, copies = (cells + [""] * len(_TABLE_HEADER))[:len(_TABLE_HEADER)]
        klass, first, fallbacks, copies = klass.strip(), first.strip(), _names(fallbacks), _names(copies)
        if klass in rows or not _row_ok(klass, first, fallbacks, copies):
            raise ValueError("bad row")
        rows[klass] = (first, fallbacks, copies)
    if not rows:
        raise ValueError("no rows")
    return rows


def load_routes(path: Path | None = None) -> RouteTable:
    """The route order per page class from `routes.tsv` (tab-separated, header `class first fallbacks copies`, routes
    comma-separated, UTF-8 with or without a byte order mark). A class the file leaves out keeps its built-in row; a
    missing or broken file gives the built-in order, marked `broken` so `read` can say so."""
    try:
        rows = _parse_routes((path or ROUTES_FILE).read_text(encoding="utf-8-sig").splitlines())
    except (OSError, ValueError):
        return RouteTable(_builtin(), broken=True)
    return RouteTable({**_builtin(), **rows})


def _checked_table(table: dict) -> RouteTable:
    """A table passed to `read`, held to the same row checks as the file: a bad one, or one that raises anything while it
    is read, gives the built-in order, marked broken."""
    rows: dict[str, Row] = {}
    try:
        for klass, row in table.items():
            first, fallbacks, copies = row
            fallbacks, copies = list(fallbacks), list(copies)
            if not _row_ok(klass, first, fallbacks, copies):
                raise ValueError("bad row")
            rows[klass] = (first, fallbacks, copies)
        broken = bool(getattr(table, "broken", False))
    except Exception:  # any fault of the object passed (its iteration, a row, its `broken` flag) makes it a broken table
        return RouteTable(_builtin(), broken=True)
    return RouteTable({**_builtin(), **rows}, broken=broken)


@dataclass
class Read:
    """The outcome of reading one URL. `route` is the route whose result was accepted (`none` when no route gave the page;
    then `verdict` is the direct fetch's and `converted` is None). `tried` lists each route not used, in order, with its
    status (never text from the page or a reply); `notes` say how the text was got (a service's reading, a broken route
    file), led by `warning: <text>` when the accepted result is a soft one (see `judge_result`). `fetched` is the accepted
    reply as the route gave it (the command reads the page's dates from it); when no route gave the page, the direct reply,
    or None when there was none."""

    url: str
    final_url: str
    route: str
    klass: str
    verdict: Verdict
    converted: Converted | None
    is_copy: bool = False
    copy_date: str = ""
    tried: list[tuple[str, str]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    fetched: Fetched | None = None
    moved_to: str = ""  # when a copy route reported a move and the new address was read: that reading's address
    moved_since: str = ""  # and the date of the move as the route gave it (YYYY-MM-DD, or empty)
    copy_age: str = ""  # for a copy: its age in days on the day it was read, as the route gave it
    copy_address: str = ""  # for a copy: its archive address, to cite


_PAGE_CLASSES = frozenset({"html", "pdf", "spreadsheet", "text", "binary"})  # what `page_class` returns


def _convertible(f: Fetched, klass: str) -> bool:
    """True when a reply has a body to convert: a reply without a route error, and not binary."""
    return not (f.error or f.status == 0 or klass == "binary")


class ConversionStopped(Exception):
    """Raised by a converter that was stopped before it gave a result: `why` is `time limit`, `memory limit`, `output limit`
    or `crash` (a fixed text, never text of the page). The chain judges the reply as a failed conversion."""

    def __init__(self, why: str) -> None:
        super().__init__(why)
        self.why = why


_STOP_REASONS = frozenset({"time limit", "memory limit", "output limit", "crash"})
# MEASURED: the largest converted text per body byte over the 300 saved files (pages, archive copies, service replies,
# benchmark texts) is 1.00 (a text reply is its own text); HTML pages reach 0.65, PDFs 0.40, workbooks 0.30. 10 is a GUESS
# with a wide margin (a workbook's zip packs its XML about tenfold). A 91 KB table of wide colspans made 79 million.
_EXPANSION = 10
# GUESS: no text under this many characters is ever cut, whatever the body's size; the largest saved page gives 801,557.
_OUTPUT_FLOOR = 2_000_000


def output_bound(size: int) -> int:
    """The most characters the main text or the full copy of a body of `size` bytes may hold: `_EXPANSION` times its
    size, and never less than `_OUTPUT_FLOOR`."""
    return max(_OUTPUT_FLOOR, _EXPANSION * size)


def bounded(c: Converted, size: int) -> Converted:
    """`c` with its main text and full copy cut at `output_bound(size)` characters, and the note `text cut short: <bound>
    characters kept of <n>` (an incomplete-copy note) when either was longer; `c` itself otherwise. The child process
    applies it to every conversion, so a small page that expands (spans, repeats) cannot fill the parent's memory or disk."""
    bound = output_bound(size)
    longest = max(len(c.main), len(c.full))
    if longest <= bound:
        return c
    return replace(c, main=c.main[:bound], full=c.full[:bound],
                   notes=[*c.notes, f"text cut short: {bound} characters kept of {longest}"])
Converter = Callable[[Fetched, str], "Converted | None"]  # `_convert`, or the command's child-process converter


def _convert(f: Fetched, klass: str) -> Converted | None:
    """Convert a fetched body by its class (an HTML or text body decoded by `body_text`). None when there is nothing to
    convert: no reply, a route error, or a binary reply. The in-process converter; the command runs the same function in a
    child process (`read_url.ChildConverter`) and passes that to `read`."""
    if not _convertible(f, klass):
        return None
    if klass == "pdf":
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "page.pdf"
            path.write_bytes(f.raw)
            return pdf_to_text(path)
    if klass == "spreadsheet":
        return sheet_to_text(f.raw)
    text = body_text(f)
    return html_to_text(text, f.url) if klass == "html" else Converted(text, text)


Attempt = Tuple[Optional[Fetched], str, Optional[Converted], Verdict]  # typing names: this line runs on Python 3.9
_UNCHECKED = "not fetched: reply could not be checked"  # the class or the check raised: `read` treats it as a refusal


def _unconverted(f: Fetched, stopped: str = "") -> Verdict:
    """The verdict on a reply whose conversion raised, gave nothing, or was stopped (`stopped` is then the
    `ConversionStopped` reason, and the failed status says so). The rule looks at the reply without its text (a
    refusing status, a challenge header, a wall marker in the raw page). A wall or refusal found is the verdict; a reply
    found free of both is `conversion failed` and may go on to the fallbacks. When the rule cannot look at
    the reply, or gives no verdict, `_UNCHECKED` (copies only)."""
    try:
        verdict = judge_result(f, None)
        if not isinstance(verdict, Verdict):
            return Verdict(False, _UNCHECKED)
        refused = refusal(f, verdict)
    except Exception:
        return Verdict(False, _UNCHECKED)
    return verdict if refused else Verdict(False, f"not fetched: conversion stopped ({stopped})" if stopped else "not fetched: conversion failed")


def _attempt(name: str, url: str, routes: dict[str, Route], same_page: tuple[str, ...] = (), convert: Converter | None = None,
             timeout: float | None = None) -> Attempt:
    """Fetch `url` by the route `name`, class, convert and judge the result. A route that raises or gives no `Fetched` is a
    failed attempt without a reply (`route error`, without the exception's text). When a later step raises or breaks its
    contract, the reply is kept: a conversion that raised or gave nothing is `_unconverted`; a class outside the five, a
    check that raised or gave no `Verdict`, is `_UNCHECKED`. A reply that names another URL than `url` or the URLs in
    `same_page` (the redirect target the direct fetch saw) is not the asked page. `convert` converts the body (`_convert`,
    looked up when called, when None); a `ConversionStopped` from it is a failed conversion with its reason. With a `timeout`
    the route is called as `route(url, timeout=timeout)`, else as `route(url)`."""
    route = routes.get(name)
    if route is None:
        return None, "", None, Verdict(False, "route not available")
    try:
        f = route(url) if timeout is None else route(url, timeout=timeout)
    except Exception:  # a broken route fails its attempt, never the whole read
        f = None
    if not isinstance(f, Fetched):
        return None, "", None, Verdict(False, "not fetched: route error")
    try:
        klass = page_class(f)
    except Exception:
        return f, "", None, Verdict(False, _UNCHECKED)
    if not isinstance(klass, str) or klass not in _PAGE_CLASSES:
        return f, "", None, Verdict(False, _UNCHECKED)
    try:
        converted = (convert or _convert)(f, klass)
    except ConversionStopped as e:  # the child process was stopped: a failed conversion with its reason
        return f, klass, None, _unconverted(f, e.why if e.why in _STOP_REASONS else "crash")
    except Exception:  # a failed conversion is an ordinary event
        return f, klass, None, _unconverted(f)
    if not isinstance(converted, Converted) and _convertible(f, klass):  # a body to convert, and nothing came back
        return f, klass, None, _unconverted(f)
    try:
        verdict = judge_result(f, converted)
        named = _headers(f).get(REPLY_URL, "")
    except Exception:
        return f, klass, None, Verdict(False, _UNCHECKED)
    if not isinstance(verdict, Verdict):
        return f, klass, None, Verdict(False, _UNCHECKED)
    if verdict.ok and named and _url_key(named) not in {_url_key(u) for u in (url, *same_page)}:
        verdict = Verdict(False, "not fetched: reply is for another URL")
    final = _final_address(name, f)
    if final and _url_key(final) != _url_key(url) and _error_path(final) and not _error_path(url) and f.status not in _GONE \
            and not refusal(f, verdict):
        verdict = Verdict(False, ERROR_REDIRECT, "the reading ended on an error page's address after redirects")
    return f, klass, converted, verdict


def _row_key(klass: str, refused: bool) -> str:
    """The table row for a failed direct read: `refused`, else the page's class when the table has a row for it, else `html`."""
    if refused:
        return "refused"
    return klass if klass in ("pdf", "spreadsheet") else "html"


def _move_target(url: str, got: Fetched | None) -> str:
    """The new address a copy route's `moved` result names, when `read` may follow it: a plain http(s) URL (any host)
    that is not the asked page itself. Empty otherwise."""
    if got is None or got.error != "moved":
        return ""
    target = _headers(got).get("location", "")
    return target if _plain_url(target) and _url_key(target) != _url_key(url) else ""


def _same_site(url: str, target: str) -> bool:
    """True when `target`'s host is `url`'s (ignoring a leading `www.` and a trailing dot), a subdomain of it, its parent or
    a subdomain of that parent, or when either host cannot be compared (then the safer answer). The parent is a site of two
    labels or more (`news.example.org` and `blog.example.org` share `example.org`), never a bare top-level domain."""
    hosts = [key[0].rstrip(".") if len(key) == 4 else "" for key in (_url_key(url), _url_key(target))]
    a, b = hosts
    if not a or not b or a == b or a.endswith("." + b) or b.endswith("." + a):
        return True
    if ":" in a + b or all(label.isdigit() for label in (a + "." + b).split(".")):  # IP addresses: only the same one
        return False
    return len(a.split(".")) >= 2 and len(b.split(".")) >= 2 and a.split(".")[-2:] == b.split(".")[-2:]


# After a refusal a move, to any site, is read by the direct route alone: no live fallbacks, no copies.
_DIRECT_ONLY = RouteTable({klass: ("direct", [], []) for klass in _TABLE_CLASSES})


def _elsewhere(url: str, f: Fetched, converted: Converted | None, verdict: Verdict) -> Verdict:
    """`verdict` of an accepted direct result, made soft when the page is short (under `_WALL_BODY` visible characters)
    and its final address is on another site than `url` (`_same_site`): the shape of a consent, login or bot-check page
    on a vendor's host, whatever its words. A long page after a move to another site is the page; a soft verdict keeps
    its own warning."""
    if not verdict.ok or verdict.warning or _same_site(url, f.url):
        return verdict
    main = converted.main if converted is not None and isinstance(converted.main, str) else ""
    if len(main.strip()) >= _WALL_BODY:
        return verdict
    return _suspected("elsewhere", f"a short page on another site after redirects, {len(main.strip())} visible characters")


REDIRECTED = "redirected to another address"  # the warning's head when a reading ended on another address (`_redirected`)


ERROR_REDIRECT = "not fetched: redirected to an error page"  # a reading that ended on an error path (`_error_path`)
_ERROR_FILE = re.compile(r"404\.\w+")  # an error page's file name (`404.html`); the segment `404` alone is matched as it is


def _error_path(url: str) -> bool:
    """True when the path of `url` has a segment that is exactly `404`, or ends in a file named `404.<ext>`: the address
    a site sends the visitors of a missing page to. `404-error-codes` or `a404` is no such path."""
    key = _url_key(url)
    if len(key) != 4:
        return False
    segments = key[2].split("/")
    return "404" in segments or bool(_ERROR_FILE.fullmatch(segments[-1]))


def _final_address(name: str, f: Fetched) -> str:
    """The address a reading ended on: the direct fetch's after redirects, a service's own report (`FINAL_URL`), or empty
    (a copy is always of the asked page)."""
    if name == "direct":
        return f.url if isinstance(f.url, str) else ""
    return "" if name in _COPY_ROUTES else _headers(f).get(FINAL_URL, "")


def _redirected(url: str, final: str, verdict: Verdict) -> Verdict:
    """`verdict` of an accepted reading, with the warning `redirected to another address: <final>` when the reading's
    final address (`final`: the direct fetch's after redirects, or the one a service reports) is another address than
    `url` beyond a respelling (`_url_key`: scheme, `www.`, host case, a trailing slash, a fragment). The text is kept and
    no other route is tried: a page that moved to its canonical address gets the warning too. A soft verdict keeps its
    own warning."""
    if not verdict.ok or verdict.warning or not isinstance(final, str) or not final or _url_key(final) == _url_key(url):
        return verdict
    return Verdict(True, "ok", "the reading ended on another address than the one asked", f"{REDIRECTED}: {final}")


def _warned(verdict: Verdict, notes: list[str]) -> list[str]:
    """`notes` led by the warning of a soft result, as `warning: <text>`."""
    return [f"warning: {verdict.warning}", *notes] if verdict.warning else notes


def read(url: str, routes: dict[str, Route] = ROUTES, table: dict[str, Row] | None = None, use_copies: bool = True,
         convert: Converter | None = None, time_left: Callable[[], float] | None = None) -> Read:
    """Read `url`: the direct fetch first; when its result is the page, done. When the site refused this reader, showed a
    wall or redirected in a loop (`refuses_scripts`), only copy routes of the `refused` row are called, whatever the table
    says. The same holds when the direct route gave no usable reply or one the rule could not check (fail closed); a
    reply that refuses by its status, a challenge header or a redirect mark refuses even when its conversion failed. A
    service reply that states the target's refusing status (`target_error`) ends the live routes the same way: only copies
    are tried after it; when its text passed every check, it is held with its warning and returned when no copy is
    accepted. When the site says the page does not exist (404, 410), or the direct fetch of a page that is not a home page ends on the
    site's home page (`_sent_home`: the status `SENT_HOME`), or a reading ends on an error page's address
    (`_error_path`: the status `ERROR_REDIRECT`, after a service's reading too), the live fallbacks are skipped and the
    copies are next; when no copy is accepted after a home-page redirect, the direct reading is returned with the warning
    "redirected to the home page". Otherwise the fallbacks of
    the page's class are tried in order, then its copies. `use_copies=False` stops before the copies. `table` is
    `load_routes()` when not given, and held to the file's row checks when given. Never raises.

    A direct reading that ends on another address than `url`, or a service reading whose service reports such a final
    address (`FINAL_URL`), is accepted with the warning `redirected to another address: <final URL>` (`_redirected`).

    A soft result (`ok` with a warning) is accepted like any ok result, its warning first in the notes, so no further route
    is called after it. The exception is a service route (not `direct`, not a copy): its doubtful reading does not win while
    another route is left; when no later route is accepted, the first such reading is returned.

    When a copy route reports that the page moved, the new address gets its own whole read, once and without copies, and
    the result carries the note `moved from <url> to <new url> since <date>`; `url` stays the address asked for. After a
    refusal, the new address (on any site) is read by the direct route alone. When the new address gives
    nothing, the note `new address not readable: <new url>` follows, and a reading accepted later is of the asked URL.
    An accepted copy's `final_url` is always the asked URL.

    `convert` converts each fetched body (`_convert` in this process when None; the command passes its child-process
    converter). A conversion stopped by its limits (`ConversionStopped`) is judged like a failed conversion: a refusal or
    wall the reply shows still refuses, otherwise the route failed with `not fetched: conversion stopped (<why>)`.

    `time_left` gives the seconds left of the caller's time budget (None: no budget, and each route is called as
    `route(url)`). With a budget, before each route the time left is read: under `_MIN_ROUTE_SECONDS` the route is not
    called and is listed in `tried` as `SKIPPED`; otherwise it is called as `route(url, timeout=t)` with `t` the smaller of
    its own limit (`ROUTE_SECONDS`) and the time left. A skipped direct route is a direct route without a reply: copies
    only, and they are skipped too. A move's read of the new address shares the same budget. A clock that raises counts
    as no time left."""
    table = load_routes() if table is None else _checked_table(table)
    notes = [BROKEN_NOTE] if getattr(table, "broken", False) else []

    def attempt(name: str, same: tuple[str, ...] = ()) -> Attempt | None:
        """`_attempt` within the budget; None when the route is skipped because the budget is used."""
        if time_left is None:
            return _attempt(name, url, routes, same, convert)
        try:
            left = float(time_left())
        except Exception:  # a broken clock: fail closed, call nothing more
            left = 0.0
        if not left >= _MIN_ROUTE_SECONDS:  # also NaN
            return None
        return _attempt(name, url, routes, same, convert, min(ROUTE_SECONDS.get(name, left), left))

    f, klass, converted, verdict = attempt("direct") or (None, "", None, Verdict(False, SKIPPED))
    if verdict.status == PRIVATE_ADDRESS:  # never asked of a service or an archive either: the refusal ends the read
        return Read(url, url, "none", klass, verdict, None, tried=[("direct", verdict.status)], notes=notes, fetched=f)
    sent_home = f is not None and f.status != 0 and verdict.ok and _sent_home(url, f.url)
    if sent_home:  # a removed page: the archive may still hold it, a live service would read the home page too
        verdict = Verdict(False, SENT_HOME)
    elif f is not None and verdict.ok:
        verdict = _redirected(url, f.url, _elsewhere(url, f, converted, verdict))
    short = f is not None and verdict.ok and verdict.warning.startswith(_WARNINGS["short"] + " (")
    if f is not None and verdict.ok and not short:
        return Read(url, f.url, "direct", klass, verdict, converted, notes=_warned(verdict, notes), fetched=f)
    tried = [("direct", f"ok with a warning: {verdict.warning}" if short else verdict.status)]
    # Fail closed: no usable direct reply, or one the rule could not check, may be a refusal; the reply alone decides
    # before the verdict, so a refusing status, a challenge header or a redirect mark refuses even when nothing converted.
    refused = f is None or verdict.status == _UNCHECKED or refusal(f, verdict)
    gone = not refused and (f.status in _GONE or sent_home or verdict.status == ERROR_REDIRECT)
    _, fallbacks, copies = table.get(_row_key(klass, refused)) or BUILTIN_ROUTES[_row_key(klass, refused)]
    # A short direct page (`short`) is held while the live fallbacks are tried; a stored copy never replaces the live page.
    steps = ([] if refused or gone else fallbacks) + (copies if use_copies and not short else [])
    if refused:
        steps = [name for name in steps if name in _COPY_ROUTES]
    redirected = f is not None and f.status != 0 and _url_key(f.url) != _url_key(url)
    same_page = (f.url,) if redirected else ()

    def accepted(name: str, got: Fetched, got_class: str, got_text: Converted | None, got_verdict: Verdict) -> Read:
        done = notes + [_READ_NOTES.get(name, f"read through {name}")]
        if verdict.status == "no text layer":
            done.append(f"text recognised by {name}: check numbers against the original")
        # A copy is of the asked page, and after a failed move the reading is of the asked page too: never another address.
        final_url = url if name in _COPY_ROUTES or moved_to else f.url if redirected else got.url
        heads = _headers(got)
        copy_date = heads.get(COPY_DATE, "") if name in _COPY_ROUTES else ""  # only a copy route's reading is a copy
        if name in _COPY_ROUTES and copy_date and heads.get(COPY_AGE):
            age = f"{heads[COPY_AGE]} day{'' if heads[COPY_AGE] == '1' else 's'} old"
            done += [f"archive copy captured {copy_date} ({age})", f"archive address: {heads.get(COPY_ADDRESS, '')}"]
        others = [t for t in tried if t[0] != name]
        copied = name in _COPY_ROUTES
        if not copied:  # a service's own final address after redirects (`FINAL_URL`), else the direct fetch's when it was redirected
            got_verdict = _redirected(url, heads.get(FINAL_URL, "") or (f.url if redirected else ""), got_verdict)
        return Read(url, final_url, name, got_class, got_verdict, got_text, copied, copy_date, others, _warned(got_verdict, done),
                    got, copy_age=heads.get(COPY_AGE, "") if copied else "", copy_address=heads.get(COPY_ADDRESS, "") if copied else "")

    # the first soft reading of a service route, or the short direct page
    held: tuple[str, Fetched, str, Converted | None, Verdict] | None = ("direct", f, klass, converted, verdict) if short else None
    moved_to = ""
    ended_on_error = False
    for name in steps:
        # a service stated the target's refusal, or ended on an error page's address: the live routes end there
        if (refused or ended_on_error) and name not in _COPY_ROUTES:
            continue
        result = attempt(name, same_page)
        if result is None:
            tried.append((name, SKIPPED))
            continue
        got, got_class, got_text, got_verdict = result
        if name in _COPY_ROUTES and (target := _move_target(url, got)):
            # The new address gets its own whole read, once and without copies, so no second lookup and no second move.
            # After a refusal the target, on any site, is read directly only: a move must not open the live services.
            new = read(target, routes, _DIRECT_ONLY if refused else table, use_copies=False,
                       convert=convert, time_left=time_left)
            since = _headers(got).get(MOVED_SINCE, "")
            moved = f"moved from {url} to {target}" + (f" since {since}" if since else "")
            tried += [(name, "moved")] + [(f"{n} (new address)", status) for n, status in new.tried]
            if new.route != "none":
                return replace(new, url=url, tried=tried, notes=[n for n in notes if n not in new.notes] + new.notes + [moved],
                               moved_to=new.final_url, moved_since=since)
            notes += [moved, f"new address not readable: {target}"]
            moved_to = new.final_url
            continue
        if got is not None and got_verdict.ok:
            if not (got_verdict.warning and name not in _PAGE_ROUTES):
                return accepted(name, got, got_class, got_text, got_verdict)
            held = held or (name, got, got_class, got_text, got_verdict)
            tried.append((name, f"ok with a warning: {got_verdict.warning}"))
            if (code := target_error(got)) is not None and refusing_status(code):
                refused = True  # the service read a page the target refused: the live routes end, copies may follow
            continue
        tried.append((name, got_verdict.status))
        ended_on_error = ended_on_error or got_verdict.status == ERROR_REDIRECT
        if got is not None and (code := target_error(got)) is not None and refusing_status(code):
            refused = True
    if held and held[0] == "direct":  # no fallback gave the page: the direct text, with its warning
        return Read(url, f.url, "direct", klass, verdict, converted, tried=tried[1:], notes=_warned(verdict, notes), fetched=f)
    if held:
        return accepted(*held)
    if sent_home:  # no copy was accepted: the direct reading, with the warning (GUESS: to be judged on real pages)
        home = _suspected("home", "a deeper address of the site ended on its home page; no stored copy was accepted")
        return Read(url, f.url, "direct", klass, home, converted, tried=tried[1:], notes=_warned(home, notes), fetched=f)
    return Read(url, moved_to or (f.url if f is not None else url), "none", klass, verdict, None, False, "", tried, notes, f)


# The services a caller may name for an explicit service read (`read_service`, the command `read_service.py`).
SERVICE_ROUTES = frozenset({"jina"})
_MARKDOWN_MARK = "\nMarkdown Content:"  # where Jina's header block ends and the page's text begins
# A Jina `Warning:` line saying the target needs a captcha or a login, or blocked the reading (Jina writes "This page maybe
# requiring CAPTCHA, please make sure you are authorized to access this page."). DOCUMENTED (the CAPTCHA line) and ADDED.
_SERVICE_WALL_WARNING = re.compile(r"^Warning:[^\n]*\b(?:captcha|log ?in|sign ?in|blocked|access denied)", re.I | re.M)


def _service_head(f: Fetched) -> str | None:
    """A Jina reply's whole header block (everything before the first `Markdown Content:` line, however long its title),
    or None when the reply has none."""
    text = f.raw.decode("utf-8", "replace") if isinstance(f.raw, bytes) else ""
    at = text.find(_MARKDOWN_MARK)
    return None if at < 0 else text[:at]


def _service_route(route: Route) -> Route:
    """`route` with its reply's `URL Source:` and `Final URL:` lines read from the whole header block (`_service_head`),
    so a long title cannot push them out of the first `_REPLY_HEAD` characters and past the checks of `_attempt`."""
    def wrapped(url: str, **kw: object) -> Fetched:
        got = route(url, **kw)
        head = _service_head(got) if isinstance(got, Fetched) else None
        if head is not None:
            if m := _URL_SOURCE_LINE.search(head):
                got.headers[REPLY_URL] = m.group(1)
            if m := _FINAL_URL_LINE.search(head):
                got.headers[FINAL_URL] = m.group(1)
        return got
    return wrapped


def read_service(url: str, name: str, routes: dict[str, Route] = ROUTES, convert: Converter | None = None,
                 time_left: Callable[[], float] | None = None) -> Read:
    """Read `url` through the service route `name` alone (one of `SERVICE_ROUTES`; ValueError for any other), because the
    caller asked for it: no direct fetch, no copy, no other service. The reader itself never calls this: `read` never
    tries a live service after a refusal. The reply gets every check the route has as a fallback in `read` (`_attempt`:
    the class, the conversion, `judge_result` with the service's usage-limit message and the wall and emptiness checks, a
    reply for another URL, a final address on an error page), read on the whole header block (`_service_head`). Stricter
    than `read`, failing closed: any target error status of 400 or more the header block states fails the read with that
    status; a `Warning:` line of a captcha, login or block (`_SERVICE_WALL_WARNING`) is a bot check; a reply without a
    header block, whose target status cannot be seen, is not checked. A soft reading is returned with its warning, and a
    final address on another address than `url` gets the warning of `_redirected`. The time budget works as in `read`."""
    if name not in SERVICE_ROUTES:
        raise ValueError(f"not a service route: {name!r}")
    timeout = None
    if time_left is not None:
        try:
            left = float(time_left())
        except Exception:  # a broken clock: fail closed, call nothing
            left = 0.0
        if not left >= _MIN_ROUTE_SECONDS:
            return Read(url, url, "none", "", Verdict(False, SKIPPED), None, tried=[(name, SKIPPED)])
        timeout = min(ROUTE_SECONDS.get(name, left), left)
    wrapped = {**routes, name: _service_route(routes[name])} if name in routes else routes
    got, klass, converted, verdict = _attempt(name, url, wrapped, (), convert, timeout)
    if got is not None and got.status != 0 and not got.error:
        head = _service_head(got)
        m = _TARGET_ERROR_LINE.search(head) if head is not None else None
        if m and int(m.group(1)) >= 400:
            verdict = _failed(f"not fetched: HTTP {m.group(1)}", f"the service says the target answered HTTP {m.group(1)}")
        elif head is not None and _SERVICE_WALL_WARNING.search(head):
            verdict = _failed("wall: bot check", "the service warns of a captcha, login or block")
        elif head is None and verdict.ok:
            verdict = _failed("not fetched: no reader header block", "a service reply without its header block")
    if got is None or not verdict.ok:
        return Read(url, url, "none", klass, verdict, None, tried=[(name, verdict.status)], fetched=got)
    verdict = _redirected(url, _headers(got).get(FINAL_URL, ""), verdict)
    return Read(url, got.url, name, klass, verdict, converted, notes=_warned(verdict, [_READ_NOTES.get(name, f"read through {name}")]),
                fetched=got)
