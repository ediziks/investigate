"""Routes and the chain: which route reads a page is data (`routes.tsv`); a page that refuses a plain script gets copies
only, never a live service route, whatever table is given. No test touches the network: routes are fakes, saved replies,
or (for the direct route's own code) a local HTTP server on 127.0.0.1 started inside the test."""
from __future__ import annotations

import io
import itertools
import json
import shutil
import subprocess
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

import pagelib
from conftest import page

LIVE = set(pagelib.ROUTES) - pagelib._COPY_ROUTES - {"direct"}  # live routes: never called for a page that refuses scripts
EXA_NOTE = "read through exa (a cached copy or its own fetch)"


def route_from(name, status=200, headers=None, label="direct"):
    def r(url):
        r.calls.append(url)
        return pagelib.Fetched(url, status, headers or {"content-type": "text/html"}, page(name).read_bytes(), label)
    r.calls = []; return r


def body_route(raw: bytes, status=200, headers=None, label="direct", at=""):
    def r(url): r.calls.append(url); return pagelib.Fetched(at or url, status, headers or {"content-type": "text/html"}, raw, label)
    r.calls = []; return r


def never(label):
    def r(url): r.calls.append(url); raise AssertionError(f"{label} must not be called")
    r.calls = []; return r


def failing(label, error="timeout"):
    def r(url): r.calls.append(url); return pagelib.Fetched(url, 0, {}, b"", label, error)
    r.calls = []; return r


class Resp:
    """A fake urllib response over a byte stream."""

    def __init__(self, body: bytes, url: str = "https://example.org/x", headers=None, status: int = 200):
        self.buf, self.url, self.status = io.BytesIO(body), url, status
        self.headers = headers or {"Content-Type": "text/html"}

    def read(self, n=-1): return self.buf.read(n)
    def geturl(self): return self.url
    def __enter__(self): return self
    def __exit__(self, *a): return False


ARTICLE = b"<html><body><p>" + b"word " * 80 + b"</p></body></html>"


# ---- the chain


# A short page with a login box and text of its own: the failure rule keeps its text with a warning (a soft result).
# Hand-made, no third-party text.
SOFT_WALL = ("<html><head><title>Account</title></head><body><h1>Account</h1><form><input type=email>"
             "<input type=password><button>Sign in</button></form>"
             + "<p>By signing in you accept the terms of use of this service and the privacy notice of the site.</p>" * 8
             + "</body></html>").encode()
SOFT_NOTE = "warning: login wall suspected"


def test_a_soft_result_from_direct_is_accepted_with_its_warning_first():
    routes = {"direct": body_route(SOFT_WALL), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": never("archive")}
    got = pagelib.read("https://example.org/x", routes, table=pagelib.load_routes(Path("/nonexistent/routes.tsv")))
    assert got.verdict.ok and got.route == "direct" and got.tried == [] and got.converted is not None
    assert got.notes[0].startswith(SOFT_NOTE + " (") and got.notes[1:] == [pagelib.BROKEN_NOTE]
    assert "Sign in" not in got.notes[0]


def test_a_soft_result_from_a_service_waits_while_another_route_is_left():
    routes = {"direct": route_from("openvsx.html"), "parallel": body_route(SOFT_WALL, label="parallel"),
              "jina": route_from("govuk_rates.html", label="jina"), "exa": never("exa"), "archive": never("archive")}
    got = pagelib.read("https://open-vsx.org/x", routes)
    assert got.route == "jina" and got.verdict.warning == "" and got.notes == ["read through jina"]
    assert got.tried[0] == ("direct", "empty shell") and got.tried[1][0] == "parallel" and "login wall suspected" in got.tried[1][1]
    assert routes["exa"].calls == []


def test_a_plain_result_from_a_service_is_taken_before_the_next_route():
    routes = {"direct": route_from("openvsx.html"), "parallel": route_from("govuk_rates.html", label="parallel"),
              "jina": never("jina"), "exa": never("exa"), "archive": never("archive")}
    got = pagelib.read("https://open-vsx.org/x", routes)
    assert got.route == "parallel" and got.verdict.warning == "" and got.notes == ["read through parallel"]


def test_the_first_soft_result_is_returned_when_nothing_else_is_accepted():
    routes = {"direct": route_from("openvsx.html"), "parallel": failing("parallel"), "jina": body_route(SOFT_WALL, label="jina"),
              "exa": body_route(SOFT_WALL, label="exa"), "archive": failing("archive", "no capture")}
    got = pagelib.read("https://open-vsx.org/x", routes)
    assert got.route == "jina" and got.verdict.ok and got.converted is not None and not got.is_copy
    assert got.notes[0].startswith(SOFT_NOTE + " (") and got.notes[1:] == ["read through jina"]
    assert [t[0] for t in got.tried] == ["direct", "parallel", "exa", "archive"]
    assert routes["exa"].calls and routes["archive"].calls  # every route was tried first


def test_a_soft_result_from_a_copy_is_accepted_like_any_ok_result():
    routes = {"direct": route_from("openvsx.html"), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
              "archive": body_route(SOFT_WALL, label="archive")}
    got = pagelib.read("https://open-vsx.org/x", routes)
    assert got.route == "archive" and got.is_copy and got.notes[0].startswith(SOFT_NOTE + " (")
    assert got.notes[1:] == ["read through archive"]


def test_a_service_soft_result_loses_to_a_later_copy():
    routes = {"direct": route_from("openvsx.html"), "parallel": body_route(SOFT_WALL, label="parallel"), "jina": failing("jina"),
              "exa": failing("exa"), "archive": route_from("govuk_rates.html", label="archive")}
    got = pagelib.read("https://open-vsx.org/x", routes)
    assert got.route == "archive" and got.is_copy and got.verdict.warning == "" and got.notes == ["read through archive"]


def test_a_good_direct_fetch_calls_nothing_else():
    routes = {"direct": route_from("govuk_rates.html"), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": never("archive")}
    got = pagelib.read("https://www.gov.uk/rates", routes)
    assert got.verdict.ok and got.route == "direct" and not got.is_copy and got.tried == []
    assert got.notes == [] and got.converted is not None and got.klass == "html"
    assert all(r.calls == [] for name, r in routes.items() if name != "direct")


def test_a_refusing_page_gets_no_live_service_route_only_copies():
    routes = {"direct": route_from("shop_coolblue.html", 403), "parallel": never("parallel"), "jina": never("jina"),
              "exa": never("exa"), "archive": failing("archive", "no capture")}
    got = pagelib.read("https://www.coolblue.nl/x", routes)
    assert not got.verdict.ok and got.route == "none"
    assert [t[0] for t in got.tried] == ["direct", "archive"]
    assert all(routes[name].calls == [] for name in LIVE)


def test_a_consent_gate_with_status_200_is_a_refusal_too():
    routes = {"direct": route_from("tweakers_pw.html"), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": route_from("service-replies/exa_tweakers_pw.txt", headers={"content-type": "text/plain"}, label="archive")}
    got = pagelib.read("https://tweakers.net/pricewatch/1/x.html", routes)
    assert got.verdict.ok and got.is_copy and got.route == "archive" and got.tried[0] == ("direct", "wall: consent")
    assert "read through archive" in got.notes and all(routes[name].calls == [] for name in LIVE)


def test_an_empty_shell_falls_through_to_the_fallbacks_in_table_order():
    routes = {"direct": route_from("openvsx.html"), "parallel": failing("parallel", "429"),
              "jina": route_from("govuk_rates.html", label="jina"), "exa": never("exa"), "archive": never("archive")}
    got = pagelib.read("https://open-vsx.org/x", routes)
    assert got.verdict.ok and got.route == "jina" and [t[0] for t in got.tried] == ["direct", "parallel"]
    assert not got.is_copy and got.notes == ["read through jina"] and routes["exa"].calls == []


def test_use_copies_false_stops_before_the_copies():
    routes = {"direct": failing("direct"), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
              "archive": never("archive")}
    got = pagelib.read("https://example.org/x", routes, use_copies=False)
    assert not got.verdict.ok and [t[0] for t in got.tried] == ["direct", "parallel", "jina", "exa"] and routes["archive"].calls == []


def test_the_table_is_data(tmp_path):
    t = tmp_path / "routes.tsv"; t.write_text("class\tfirst\tfallbacks\tcopies\nhtml\tdirect\tjina\t\n", encoding="utf-8")
    routes = {"direct": route_from("openvsx.html"), "parallel": never("parallel"), "jina": route_from("govuk_rates.html", label="jina"),
              "exa": never("exa"), "archive": never("archive")}
    assert pagelib.read("https://open-vsx.org/x", routes, table=pagelib.load_routes(t)).route == "jina"
    assert "built-in order used" in " ".join(pagelib.read("https://www.gov.uk/rates", {**routes, "direct": route_from("govuk_rates.html")},
                                                          table=pagelib.load_routes(tmp_path / "missing.tsv")).notes)


def test_direct_route_sends_no_personal_data():
    seen = {}
    def fake_open(req, timeout=0): seen.update(dict(req.header_items())); return Resp(ARTICLE)
    got = pagelib.direct("https://example.org/x", opener=fake_open)
    assert seen["User-agent"] == "investigate-skill/1.1" and seen["Accept-encoding"] == "identity" and "@" not in " ".join(seen.values())
    assert got.status == 200 and got.route == "direct" and got.headers["content-type"] == "text/html" and got.raw == ARTICLE


# ---- the refusal rule holds for every class, every table and both copy settings


def _workbook() -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("xl/workbook.xml", "<workbook/>")
    return out.getvalue()


BODIES = {"html": (b"<html><body><p>Prices</p></body></html>", "text/html"), "pdf": (b"%PDF-1.4\n%%EOF\n", "application/pdf"),
          "spreadsheet": (_workbook(), "application/octet-stream"), "text": (b"plain text reply", "text/plain"),
          "binary": (b"\x00\x01\x02\x03" * 50, "image/png")}
TEXT_WALLS = {"wall: bot check": "Ben je een robot?", "wall: consent": "Geef toestemming voor cookies om verder te gaan.",
              "wall: login": "Sign in to continue reading."}


# Refusing statuses: the five the J3 rule named, and examples of the rest (`pagelib.refusing_status`: every 4xx but 404
# and 410, every status outside 100-599).
REFUSING_SAMPLE = (400, 401, 403, 406, 407, 429, 451, 999)
assert all(pagelib.refusing_status(s) for s in REFUSING_SAMPLE)


def _refusals():
    """(name, class, status, headers, body, the direct verdict expected) for every refusing status and every wall."""
    for klass, (body, ctype) in BODIES.items():
        for status in REFUSING_SAMPLE:
            # the site's own 403 or 429 with any body is a wall since the fail-closed rule (`_refusal_wall`)
            plain = f"not fetched: HTTP {status}"
            yield f"{klass}-{status}", klass, status, {"content-type": ctype}, body, "wall: bot check" if status in (403, 429) else plain
        yield f"{klass}-challenge", klass, 200, {"content-type": ctype, "cf-mitigated": "challenge"}, body, "wall: bot check"
    for want, words in TEXT_WALLS.items():
        yield f"html-{want}", "html", 200, {"content-type": "text/html"}, f"<html><body><p>{words}</p></body></html>".encode(), want
        yield f"text-{want}", "text", 200, {"content-type": "text/plain"}, words.encode(), want


HOSTILE = {
    "live copies for refused": {"refused": ("direct", [], ["parallel", "jina", "exa"])},
    "fallbacks for refused": {"refused": ("direct", ["parallel"], ["archive"])},
    "live everywhere": {k: ("direct", ["parallel", "jina", "exa"], ["parallel", "jina", "exa", "archive"]) for k in pagelib.BUILTIN_ROUTES},
    "route table claiming to be sound": pagelib.RouteTable({"refused": ("direct", [], ["jina"])}),
    "live first route": {"refused": ("jina", [], [])},
    "malformed row": {"refused": "jina"},
}


def _tables(tmp_path):
    hostile_file = tmp_path / "hostile.tsv"
    hostile_file.write_text("class\tfirst\tfallbacks\tcopies\nrefused\tdirect\tjina\tparallel,exa\n", encoding="utf-8")
    yield "shipped file", pagelib.load_routes()
    yield "default (None)", None
    yield "hostile file", pagelib.load_routes(hostile_file)
    yield "built-in", pagelib.BUILTIN_ROUTES
    yield from HOSTILE.items()


def test_after_a_refusal_only_copy_routes_are_called_whatever_the_table(tmp_path):
    refusals, tables = list(_refusals()), list(_tables(tmp_path))
    for (name, klass, status, headers, body, want), (source, table), use_copies in itertools.product(refusals, tables, (True, False)):
        called = []
        def recorder(label):
            def r(url): called.append(label); return pagelib.Fetched(url, 0, {}, b"", label, "timeout")
            return r
        routes = {n: recorder(n) for n in pagelib.ROUTES}
        routes["direct"] = body_route(body, status, headers)
        got = pagelib.read("https://example.org/x", routes, table=table, use_copies=use_copies)
        where = f"{name} / {source} / use_copies={use_copies}"
        assert got.tried[0] == ("direct", want), where
        assert set(called) <= pagelib._COPY_ROUTES, where
        if not use_copies:
            assert called == [], where
    assert len(refusals) == 5 * (len(REFUSING_SAMPLE) + 1) + 6 and len(tables) == 10


def test_a_hostile_table_argument_falls_back_to_the_built_in_order_with_the_note():
    for source, table in HOSTILE.items():
        got = pagelib.read("https://www.gov.uk/rates", {"direct": route_from("govuk_rates.html")}, table=table)
        assert got.notes == [pagelib.BROKEN_NOTE], source


def test_a_sound_table_argument_is_used_without_a_note():
    routes = {"direct": route_from("openvsx.html"), "parallel": never("parallel"), "jina": route_from("govuk_rates.html", label="jina"),
              "exa": never("exa"), "archive": never("archive")}
    got = pagelib.read("https://open-vsx.org/x", routes, table={"html": ("direct", ["jina"], [])})
    assert got.route == "jina" and got.notes == ["read through jina"]


def test_a_refusing_page_with_use_copies_false_calls_nothing_else():
    routes = {"direct": route_from("shop_coolblue.html", 403), "parallel": never("parallel"), "jina": never("jina"),
              "exa": never("exa"), "archive": never("archive")}
    got = pagelib.read("https://www.coolblue.nl/x", routes, use_copies=False)
    # Coolblue's 34-character 403 body is a wall since the fail-closed rule (was "not fetched: HTTP 403")
    assert got.route == "none" and not got.verdict.ok and got.tried == [("direct", "wall: bot check")]
    assert all(r.calls == [] for name, r in routes.items() if name != "direct")


@pytest.mark.parametrize("status", [404, 410])
def test_a_page_that_does_not_exist_goes_to_the_copies_only(status):
    routes = {"direct": body_route(b"<html><body><h1>Not found</h1></body></html>", status), "parallel": never("parallel"),
              "jina": never("jina"), "exa": never("exa"), "archive": route_from("govuk_rates.html", label="archive")}
    got = pagelib.read("https://www.gov.uk/old", routes)
    assert got.route == "archive" and got.is_copy and got.tried == [("direct", f"not fetched: HTTP {status}")]
    assert all(routes[n].calls == [] for n in LIVE) and routes["archive"].calls == ["https://www.gov.uk/old"]
    gone = routes["direct"]("https://www.gov.uk/old")
    assert not pagelib.refuses_scripts(pagelib.judge_result(gone, None), gone)


def test_a_failed_read_that_does_not_refuse_tries_fallbacks_then_copies():
    routes = {"direct": route_from("govuk_rates.html", 500), "parallel": failing("parallel"), "jina": failing("jina"),
              "exa": failing("exa"), "archive": route_from("govuk_rates.html", label="archive")}
    got = pagelib.read("https://www.gov.uk/rates", routes)
    assert got.route == "archive" and got.is_copy and [t[0] for t in got.tried] == ["direct", "parallel", "jina", "exa"]
    assert got.tried[0] == ("direct", "not fetched: HTTP 500")


def test_nothing_accepted_keeps_the_direct_verdict_and_the_reasons():
    routes = {"direct": route_from("openvsx.html"), "parallel": failing("parallel", "service error (HTTP 429)"), "jina": failing("jina"),
              "exa": failing("exa"), "archive": failing("archive", "no capture")}
    got = pagelib.read("https://open-vsx.org/x", routes)
    assert got.route == "none" and got.verdict.status == "empty shell" and got.converted is None and not got.is_copy
    assert got.tried == [("direct", "empty shell"), ("parallel", "not fetched: service error (HTTP 429)"), ("jina", "not fetched: timeout"),
                         ("exa", "not fetched: timeout"), ("archive", "not fetched: no capture")]


def test_reasons_never_quote_the_page_or_the_reply():
    wall = b"<html><body><p>Ben je een robot? Bevestig dat je geen robot bent. SECRET-PHRASE-XYZ</p></body></html>"
    reply = b"SECRET-PHRASE-XYZ " * 3
    routes = {"direct": body_route(wall, 200), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": body_route(reply, headers={"content-type": "text/plain"}, label="archive")}
    got = pagelib.read("https://example.org/x", routes)
    assert got.route == "none" and [t[0] for t in got.tried] == ["direct", "archive"]
    assert "SECRET" not in repr(got.tried) and "robot" not in repr(got.tried)


def test_a_scan_read_by_a_service_carries_a_warning_about_numbers():
    if shutil.which("pdftotext") is None:
        pytest.skip("pdftotext not installed")
    routes = {"direct": route_from("jfk_scan.pdf", headers={"content-type": "application/pdf"}),
              "parallel": route_from("govuk_rates.html", label="parallel"),
              "jina": never("jina"), "exa": never("exa"), "archive": never("archive")}
    got = pagelib.read("https://example.org/scan.pdf", routes)
    assert got.tried == [("direct", "no text layer")] and got.route == "parallel"
    assert got.notes == ["read through parallel", "text recognised by parallel: check numbers against the original"]


def test_exa_is_a_service_reading_without_a_copy_date():
    routes = {"direct": failing("direct"), "parallel": failing("parallel"), "jina": failing("jina"),
              "exa": route_from("govuk_rates.html", headers={"content-type": "text/html", "x-copy-date": "2025-03-18"}, label="exa"),
              "archive": never("archive")}
    got = pagelib.read("https://www.gov.uk/rates", routes)
    # Changed in the final fix round (review M7): only a copy route's reading has a copy date.
    assert got.route == "exa" and not got.is_copy and got.copy_date == "" and got.notes == [EXA_NOTE]
    assert got.final_url == "https://www.gov.uk/rates"


def test_a_page_read_directly_ignores_a_copy_date_header():
    direct = route_from("govuk_rates.html", headers={"content-type": "text/html", "x-copy-date": "2020-01-01"})
    got = pagelib.read("https://www.gov.uk/rates", {"direct": direct})
    assert got.copy_date == "" and not got.is_copy


def test_a_route_the_caller_does_not_have_is_a_failed_route():
    got = pagelib.read("https://example.org/x", {"direct": failing("direct")}, use_copies=False)
    assert got.tried == [("direct", "not fetched: timeout"), ("parallel", "route not available"), ("jina", "route not available"),
                         ("exa", "route not available")]


def test_a_route_that_raises_is_a_failed_attempt_without_the_exception_text():
    def boom(url): raise RuntimeError("SECRET-PHRASE-XYZ")
    routes = {"direct": failing("direct"), "parallel": boom, "jina": route_from("govuk_rates.html", label="jina"), "exa": never("exa"),
              "archive": never("archive")}
    got = pagelib.read("https://www.gov.uk/rates", routes)
    assert got.route == "jina" and got.tried == [("direct", "not fetched: timeout"), ("parallel", "not fetched: route error")]
    assert "SECRET" not in repr(got)


def test_final_url_keeps_the_redirect_target_direct_followed():
    routes = {"direct": body_route(b"", 500, at="https://www.gov.uk/new-rates"), "parallel": failing("parallel"),
              "jina": route_from("govuk_rates.html", label="jina"), "exa": never("exa"), "archive": never("archive")}
    got = pagelib.read("https://www.gov.uk/rates", routes)
    assert got.route == "jina" and got.final_url == "https://www.gov.uk/new-rates" and got.url == "https://www.gov.uk/rates"


# ---- a reply for another URL


def _named(at: str, label="parallel"):
    def r(url):
        return pagelib.Fetched(url, 200, {"content-type": "text/html", "x-reply-url": at}, page("govuk_rates.html").read_bytes(), label)
    return r


@pytest.mark.parametrize("asked, named", [
    ("https://www.gov.uk/rates", "HTTPS://WWW.GOV.UK/rates"),
    ("https://www.gov.uk/rates", "https://www.gov.uk:443/rates/"),
    ("https://www.gov.uk/rates#top", "https://www.gov.uk/rates"),
    ("https://tr.wikipedia.org/wiki/Türkiye", "https://tr.wikipedia.org/wiki/T%C3%BCrkiye"),
    ("http://example.org/a?b=c d", "http://example.org:80/a?b=c%20d"),
])
def test_a_reply_naming_the_same_url_in_another_spelling_is_accepted(asked, named):
    routes = {"direct": failing("direct"), "parallel": _named(named), "jina": never("jina"), "exa": never("exa"), "archive": never("archive")}
    assert pagelib.read(asked, routes).route == "parallel"


def test_a_reply_for_another_url_is_a_failed_route():
    routes = {"direct": failing("direct"), "parallel": _named("https://www.gov.uk/other"), "jina": _named("https://www.gov.uk/rates", "jina"),
              "exa": never("exa"), "archive": never("archive")}
    got = pagelib.read("https://www.gov.uk/rates", routes)
    assert got.tried[1] == ("parallel", "not fetched: reply is for another URL") and got.route == "jina"


def test_a_reply_for_the_redirect_target_direct_saw_is_accepted():
    routes = {"direct": body_route(b"", 500, at="https://www.gov.uk/new-rates"), "parallel": _named("https://www.gov.uk/new-rates"),
              "jina": never("jina"), "exa": never("exa"), "archive": never("archive")}
    assert pagelib.read("https://www.gov.uk/rates", routes).route == "parallel"


def test_the_saved_wrong_tweakers_reading_names_the_asked_url_so_the_url_check_cannot_catch_it():
    text = page("service-replies/exa_tweakers_pw.txt").read_text(encoding="utf-8")
    asked = "https://tweakers.net/pricewatch/2195472/bambu-lab-p2s.html"
    got = pagelib.exa(asked, run=fake_run(json.dumps({"content": [{"type": "text", "text": text}]}).encode()))
    assert got.headers["x-reply-url"] == asked  # the index holds another product's page under the asked URL


# ---- the table file


def test_the_file_equals_the_built_in_table():
    path = Path(pagelib.__file__).with_name("routes.tsv")
    assert path.read_text(encoding="utf-8").splitlines()[0] == "class\tfirst\tfallbacks\tcopies"
    table = pagelib.load_routes()
    assert table == pagelib.BUILTIN_ROUTES and not table.broken
    assert table["html"] == ("direct", ["parallel", "jina", "exa"], ["archive"])
    assert table["pdf"] == ("direct", ["parallel"], ["archive"]) and table["spreadsheet"] == ("direct", ["jina"], ["archive"])
    assert table["refused"] == ("direct", [], ["archive"]) and pagelib._COPY_ROUTES == {"archive"}


@pytest.mark.parametrize("rows", [
    "html\tdirect\tparallel\tarchive\nscan\tdirect\t\tarchive\n",           # unknown class
    "html\tdirect\tbrowser\tarchive\n",                                    # route name not in ROUTES
    "html\t\tparallel\tarchive\n",                                         # empty first route
    "html\tjina\tparallel\tarchive\n",                                     # a first route other than direct
    "html\tdirect\tparallel\tarchive\nhtml\tdirect\tjina\tarchive\n",      # duplicate class
    "html\tdirect\tparallel\tjina\n",                                      # a live route named as a copy
    "html\tdirect\tparallel\texa\n",                                       # exa is a service, not a copy
    "refused\tdirect\tjina\tarchive\n",                                    # a live route for a refusing page
    "html\tdirect\tparallel,jina,parallel\tarchive\n",                     # a route twice in a row
    "html\tdirect\tarchive\tarchive\n",                                    # the same route as fallback and copy
    "html\tdirect\tdirect,jina\tarchive\n",                                # direct as a fallback
    "pdf\tdirect\tparallel\tdirect\n",                                     # direct as a copy
    "html\tdirect\tparallel\tarchive\textra\n",                            # too many columns
    "",                                                                    # header only
])
def test_a_broken_file_gives_the_built_in_order_with_a_note(tmp_path, rows):
    t = tmp_path / "routes.tsv"; t.write_text("class\tfirst\tfallbacks\tcopies\n" + rows, encoding="utf-8")
    table = pagelib.load_routes(t)
    assert table == pagelib.BUILTIN_ROUTES and table.broken
    got = pagelib.read("https://www.gov.uk/rates", {"direct": route_from("govuk_rates.html")}, table=table)
    assert got.notes == ["routes.tsv unreadable: built-in order used"]


def test_a_file_without_the_header_is_broken(tmp_path):
    t = tmp_path / "routes.tsv"; t.write_text("html\tdirect\tjina\tarchive\n", encoding="utf-8")
    assert pagelib.load_routes(t).broken


def test_a_class_missing_from_the_file_uses_its_built_in_row(tmp_path):
    t = tmp_path / "routes.tsv"; t.write_text("class\tfirst\tfallbacks\tcopies\nhtml\tdirect\t jina , parallel \t\n", encoding="utf-8")
    table = pagelib.load_routes(t)
    assert not table.broken and table["html"] == ("direct", ["jina", "parallel"], []) and table["pdf"] == pagelib.BUILTIN_ROUTES["pdf"]


def test_a_byte_order_mark_and_indented_comments_are_fine(tmp_path):
    t = tmp_path / "routes.tsv"
    t.write_bytes("﻿class\tfirst\tfallbacks\tcopies\n   # saved by a spreadsheet program\nhtml\tdirect\tjina\tarchive\n".encode())
    table = pagelib.load_routes(t)
    assert not table.broken and table["html"] == ("direct", ["jina"], ["archive"])


# ---- the direct route's own code, against a local server


class _Handler(BaseHTTPRequestHandler):
    seen: list[dict[str, str]] = []
    paths: list[str] = []
    ret_visits = 0
    big = b"x" * (15 * 1024 * 1024 + 10)

    def log_message(self, *a):  # keep the test output clean
        pass

    def _send(self, status: int, body: bytes, headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        for k, v in (headers or {"Content-Type": "text/html"}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _drip(self) -> None:
        """One byte every 0.2 s: each socket read is quick, the whole body takes 10 s."""
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", "50")
        self.end_headers()
        try:
            for _ in range(50):
                self.wfile.write(b"x")
                self.wfile.flush()
                time.sleep(0.2)
        except OSError:  # the reader gave up
            pass

    def _header_drip(self) -> None:
        """A status line, then one header line every 0.5 s for 30 s: each socket read is quick, the headers never end."""
        try:
            self.wfile.write(b"HTTP/1.1 200 OK\r\n")
            for n in range(60):
                self.wfile.write(f"X-Drip-{n}: x\r\n".encode())
                self.wfile.flush()
                time.sleep(0.5)
        except OSError:  # the reader gave up and closed the connection
            pass

    def do_GET(self):
        _Handler.seen.append(dict(self.headers.items()))
        _Handler.paths.append(self.path)
        if self.path == "/page" or self.path.startswith("/wiki/"):
            self._send(200, ARTICLE)
        elif self.path == "/moved":
            self._send(302, b"", {"Location": "/page"})
        elif self.path == "/to-ftp":
            self._send(302, b"", {"Location": "ftp://127.0.0.1/file"})
        elif self.path == "/loop-cookie":
            self._send(302, b"", {"Location": "/loop-cookie", "Set-Cookie": "check=1; Path=/"})
        elif self.path == "/loop":
            self._send(302, b"", {"Location": "/loop"})
        elif self.path.startswith("/hop/"):
            self._send(302, b"", {"Location": f"/hop/{int(self.path.rsplit('/', 1)[1]) + 1}"})
        elif self.path == "/gone":
            self._send(404, b"<html><body><h1>Not found</h1></body></html>", {"Content-Type": "text/html", "X-Test": "kept"})
        elif self.path == "/big":
            self._send(200, self.big, {"Content-Type": "text/plain"})
        elif self.path == "/drip":
            self._drip()
        elif self.path == "/header-drip":
            self._header_drip()
        elif self.path.startswith("/slow-hop/"):
            step = int(self.path.rsplit("/", 1)[1])
            time.sleep(0.4)
            self._send(302, b"", {"Location": f"/slow-hop/{step + 1}"}) if step < 5 else self._send(200, ARTICLE)
        elif self.path.startswith("/cookie-hop/"):
            step = int(self.path.rsplit("/", 1)[1])
            self._send(302, b"", {"Location": f"/cookie-hop/{step + 1}", "Set-Cookie": f"check={step}; Path=/"})
        elif self.path.startswith("/bust?n="):
            self._send(302, b"", {"Location": f"/bust?n={int(self.path.rsplit('=', 1)[1]) + 1}"})
        elif self.path == "/ret":
            _Handler.ret_visits += 1
            self._send(302, b"", {"Location": "/ret2"}) if _Handler.ret_visits == 1 else self._send(200, ARTICLE)
        elif self.path == "/ret2":
            self._send(302, b"", {"Location": "/ret"})
        else:
            self._send(500, b"")


@pytest.fixture
def server(monkeypatch, local_server_ok):
    for name in ("http_proxy", "https_proxy", "all_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("no_proxy", "*")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    _Handler.seen, _Handler.paths, _Handler.ret_visits = [], [], 0
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
    srv.server_close()
    thread.join()


def test_direct_reads_a_page_and_sends_only_generic_headers(server):
    got = pagelib.direct(server + "/page")
    assert got.status == 200 and got.error == "" and b"word word" in got.raw and got.headers["content-type"] == "text/html"
    sent = {k.lower(): v for k, v in _Handler.seen[0].items()}
    assert sent["user-agent"] == "investigate-skill/1.1" and sent["accept-encoding"] == "identity" and "accept" in sent
    assert not {"cookie", "referer", "from", "authorization"} & set(sent) and "@" not in " ".join(sent.values())


def test_direct_follows_a_redirect_and_records_the_final_url(server):
    got = pagelib.direct(server + "/moved")
    assert got.status == 200 and got.url == server + "/page" and b"word" in got.raw


def test_direct_stops_at_a_redirect_to_another_scheme(server):
    got = pagelib.direct(server + "/to-ftp")
    assert got.status == 0 and got.error == "redirect to a non-http URL"


def test_direct_returns_an_http_error_with_its_body_and_headers(server):
    got = pagelib.direct(server + "/gone")
    assert got.status == 404 and b"Not found" in got.raw and got.headers["x-test"] == "kept" and got.error == ""


def test_direct_keeps_15_mb_and_marks_a_longer_body(server):
    got = pagelib.direct(server + "/big")
    assert got.error == "body over 15 MB" and len(got.raw) == 15 * 1024 * 1024


def test_direct_keeps_a_total_deadline_against_a_slow_drip(server):
    start = time.monotonic()
    got = pagelib.direct(server + "/drip", timeout=0.6)
    assert got.status == 0 and got.error == "timeout" and got.raw == b"" and time.monotonic() - start < 3


@pytest.mark.parametrize("path", ["/loop-cookie", "/loop"])
def test_a_redirect_loop_refuses_scripts(server, path):
    got = pagelib.direct(server + path)
    assert got.status == 0 and got.error == pagelib.REDIRECT_LOOP
    assert pagelib.refuses_scripts(pagelib.judge_result(got, None), got)
    routes = {"direct": pagelib.direct, "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive")}
    read = pagelib.read(server + path, routes)
    assert [t[0] for t in read.tried] == ["direct", "archive"] and all(routes[n].calls == [] for n in LIVE)


def test_too_many_hops_through_different_urls_is_an_ordinary_failure(server):
    got = pagelib.direct(server + "/hop/0")
    assert got.status == 0 and got.error == "redirect not followed"
    assert not pagelib.refuses_scripts(pagelib.judge_result(got, None), got)


def test_direct_encodes_a_non_ascii_path_and_query_once(server):
    got = pagelib.direct(server + "/wiki/Türkiye?q=a b&x=ç")
    assert got.status == 200 and _Handler.paths[-1] == "/wiki/T%C3%BCrkiye?q=a%20b&x=%C3%A7"
    assert pagelib.direct(server + "/wiki/T%C3%BCrkiye?q=100%").status == 200
    assert _Handler.paths[-1] == "/wiki/T%C3%BCrkiye?q=100%25"


def test_read_keeps_the_url_asked_for(server):
    got = pagelib.read(server + "/wiki/Türkiye", {"direct": pagelib.direct})
    assert got.route == "direct" and got.url == server + "/wiki/Türkiye"


def test_direct_turns_a_refused_connection_into_a_failed_route(local_server_ok):
    import socket
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]  # closed again before the call: nothing listens there
    got = pagelib.direct(f"http://127.0.0.1:{port}/x")
    assert got.status == 0 and got.error.startswith("network error") and got.raw == b""


def test_direct_turns_a_timeout_into_a_failed_route():
    def slow(req, timeout=0): raise TimeoutError("timed out")
    assert pagelib.direct("https://example.org/x", opener=slow).error == "timeout"


@pytest.mark.parametrize("url", ["ftp://example.org/x", "file:///etc/hosts", "https://user:pw@example.org/x", "https://u@example.org/",
                                 "javascript:alert(1)", "example.org/x", "https:///x"])
def test_only_plain_http_urls_are_fetched(url):
    def boom(*a, **k): raise AssertionError("must not be called")
    for route in (lambda u: pagelib.direct(u, opener=boom), lambda u: pagelib.jina(u, opener=boom),
                  lambda u: pagelib.parallel(u, run=boom), lambda u: pagelib.exa(u, run=boom)):
        got = route(url)
        assert got.status == 0 and got.error == "unsupported URL"


# ---- service routes: the request each builds, and what its reply becomes


def test_jina_asks_for_plain_text_with_the_generic_headers():
    seen = {}
    def fake_open(req, timeout=0):
        seen["url"] = req.full_url; seen.update(dict(req.header_items()))
        return Resp(b"Title: x\n\nMarkdown Content:\n" + b"word " * 80, headers={"Content-Type": "text/plain; charset=utf-8"})
    got = pagelib.jina("https://example.org/x", opener=fake_open)
    assert seen["url"] == "https://r.jina.ai/https://example.org/x" and seen["Accept"] == "text/plain"
    assert seen["User-agent"] == "investigate-skill/1.1" and seen["Accept-encoding"] == "identity"
    assert got.route == "jina" and got.url == "https://example.org/x" and got.status == 200


def test_jina_gets_the_page_url_encoded_with_an_idna_host():
    seen = {}
    def fake_open(req, timeout=0): seen["url"] = req.full_url; return Resp(ARTICLE)
    got = pagelib.jina("https://bücher.example/Türkiye?q=a b", opener=fake_open)
    assert seen["url"] == "https://r.jina.ai/https://xn--bcher-kva.example/T%C3%BCrkiye?q=a%20b"
    assert got.url == "https://bücher.example/Türkiye?q=a b"


def fake_run(stdout: bytes = b"", returncode: int = 0, calls: list | None = None, raises: Exception | None = None):
    def run(args, **kw):
        if calls is not None:
            calls.append((args, kw))
        if raises:
            raise raises
        return subprocess.CompletedProcess(args, returncode, stdout, b"")
    return run


def test_parallel_builds_the_benchmark_call_and_passes_only_the_config_path():
    calls = []
    reply = {"results": [{"url": "https://example.org/x", "full_content": "word " * 80, "title": "x", "publish_date": None}], "errors": []}
    got = pagelib.parallel("https://example.org/x", run=fake_run(json.dumps(reply).encode(), calls=calls))
    args, kw = calls[0]
    assert args == ["mcporter", "call", "--config", str(Path.home() / ".mcporter" / "mcporter-parallel.json"), "parallel.web_fetch", "--args",
                    json.dumps({"urls": ["https://example.org/x"], "full_content": True, "allow_live_fetch": True}),
                    "--output", "json", "--timeout", "150000"]
    assert kw["timeout"] == 180 and kw["capture_output"] and not kw.get("shell")
    assert got.status == 200 and got.route == "parallel" and got.raw == ("word " * 80).encode() and got.error == ""
    assert got.headers["x-reply-url"] == "https://example.org/x"


def test_exa_builds_the_benchmark_call_and_sets_no_copy_date():
    calls = []
    text = "# Title\nURL: https://example.org/x\nPublished: 2025-03-18T00:00:00.000Z\n\n" + "word " * 80
    reply = {"content": [{"type": "text", "text": text}]}
    got = pagelib.exa("https://example.org/x", run=fake_run(json.dumps(reply).encode(), calls=calls))
    assert calls[0][0] == ["mcporter", "call", "exa.web_fetch_exa", "--args",
                           json.dumps({"urls": ["https://example.org/x"], "maxCharacters": 400000}), "--output", "json", "--timeout", "150000"]
    # Changed in the final fix round (review M7, I4): Exa's `Published:` line is the service's date, not a copy date.
    assert got.status == 200 and got.route == "exa" and got.raw == text.encode() and "x-copy-date" not in got.headers
    assert got.headers["x-reply-url"] == "https://example.org/x"


def test_exa_without_a_date_line_gives_no_date():
    reply = {"content": [{"type": "text", "text": "# T\nPublished: soon, says the page\n" + "word " * 80}]}
    assert "x-copy-date" not in pagelib.exa("https://example.org/x", run=fake_run(json.dumps(reply).encode())).headers


def test_a_missing_mcporter_is_a_failed_route():
    for route in (pagelib.parallel, pagelib.exa):
        got = route("https://example.org/x", run=fake_run(raises=FileNotFoundError("mcporter")))
        assert got.status == 0 and got.error == "mcporter not installed"


def test_a_hanging_mcporter_is_a_failed_route():
    got = pagelib.parallel("https://example.org/x", run=fake_run(raises=subprocess.TimeoutExpired("mcporter", 180)))
    assert got.status == 0 and got.error == "mcporter timed out"


def test_a_huge_service_reply_is_bounded():
    got = pagelib.parallel("https://example.org/x", run=fake_run(b" " * (32 * 1024 * 1024 + 1)))
    assert got.status == 0 and got.error == "service reply over 32 MB" and got.raw == b""
    reply = {"results": [{"full_content": "a" * (15 * 1024 * 1024 + 5)}], "errors": []}
    got = pagelib.parallel("https://example.org/x", run=fake_run(json.dumps(reply).encode()))
    assert got.error == "body over 15 MB" and len(got.raw) == 15 * 1024 * 1024


def test_a_saved_rate_limit_reply_is_a_failed_route_without_its_text():
    raw = page("service-replies/parallel_429.json").read_bytes()
    got = pagelib.parallel("https://example.org/x", run=fake_run(raw, returncode=1))
    assert got.status == 429 and got.raw == b"" and got.error == "service error (HTTP 429)"
    routes = {"direct": route_from("openvsx.html"), "parallel": lambda u: pagelib.parallel(u, run=fake_run(raw, returncode=1)),
              "jina": failing("jina"), "exa": failing("exa"), "archive": failing("archive")}
    tried = pagelib.read("https://open-vsx.org/x", routes).tried
    assert tried[1] == ("parallel", "not fetched: service error (HTTP 429)") and "key" not in repr(tried).lower()


@pytest.mark.parametrize("stdout, code, want", [
    (b"not json", 0, "service reply is not JSON"),
    (b"oops", 3, "mcporter exit 3"),
    (json.dumps({"results": [], "errors": []}).encode(), 0, "service error"),
    (json.dumps({"results": [{"full_content": "x"}], "errors": [{"url": "x", "error_type": "fetch"}]}).encode(), 0, "service error"),
    (json.dumps({"error": "boom"}).encode(), 1, "service error"),
    (json.dumps(["not", "an", "object"]).encode(), 0, "service error"),
])
def test_parallel_errors_never_carry_reply_text(stdout, code, want):
    got = pagelib.parallel("https://example.org/x", run=fake_run(stdout, returncode=code))
    assert got.status == 0 and got.error == want and got.raw == b""


@pytest.mark.parametrize("reply", [{"isError": True, "content": [{"type": "text", "text": "Error: fetch failed for that URL"}]},
                                   {"content": [{"type": "text", "text": "Failed to fetch"}]},
                                   {"content": "not a list"}])
def test_exa_errors_never_carry_reply_text(reply):
    got = pagelib.exa("https://example.org/x", run=fake_run(json.dumps(reply).encode()))
    assert got.status == 0 and got.error == "service error" and got.raw == b""


def test_a_saved_service_reading_goes_through_the_failure_rule_as_data():
    text = page("service-replies/exa_tweakers_pw.txt").read_text(encoding="utf-8")
    reply = json.dumps({"content": [{"type": "text", "text": text}]}).encode()
    routes = {"direct": route_from("openvsx.html"), "parallel": failing("parallel"), "jina": failing("jina"),
              "exa": lambda u: pagelib.exa(u, run=fake_run(reply)), "archive": never("archive")}
    got = pagelib.read("https://tweakers.net/pricewatch/2195472/bambu-lab-p2s.html", routes)
    assert got.verdict.ok and got.route == "exa" and not got.is_copy and "4.717,79" in got.converted.main and got.notes == [EXA_NOTE]


def test_a_reply_that_tells_the_agent_what_to_do_is_a_failed_route():
    msg = ("You've hit the free-tier rate limit for Parallel MCP. To continue with higher limits, sign in by connecting "
           "https://mcp.parallel.ai/mcp?login, or add your own API key.")
    reply = json.dumps({"results": [{"full_content": msg}], "errors": []}).encode()
    routes = {"direct": route_from("openvsx.html"), "parallel": lambda u: pagelib.parallel(u, run=fake_run(reply)), "jina": failing("jina"),
              "exa": failing("exa"), "archive": failing("archive")}
    got = pagelib.read("https://open-vsx.org/x", routes)
    assert got.tried[1] == ("parallel", "not fetched: service message") and got.route == "none"


def test_routes_holds_every_name_the_table_uses():
    names = {n for first, fallbacks, copies in pagelib.BUILTIN_ROUTES.values() for n in (first, *fallbacks, *copies)}
    assert names <= set(pagelib.ROUTES) and set(pagelib.ROUTES) == {"direct", "jina", "parallel", "exa", "archive"}


# ---- fail closed: a refusal is decided from the reply alone, before and apart from conversion


def _reply_refusals():
    """(name, Fetched) for every reply that refuses by itself, in every class: each refusing status, a challenge header, and
    the redirect marks (a loop, a hop chain shaped like a cookie or bot check)."""
    for klass, (body, ctype) in BODIES.items():
        for status in REFUSING_SAMPLE:
            yield f"{klass}-{status}", pagelib.Fetched("https://example.org/x", status, {"content-type": ctype}, body, "direct")
        yield f"{klass}-challenge", pagelib.Fetched("https://example.org/x", 200, {"content-type": ctype, "cf-mitigated": "challenge"},
                                                    body, "direct")
        for mark in (pagelib.REDIRECT_LOOP, pagelib.REDIRECT_CHECK):
            yield f"{klass}-{mark}", pagelib.Fetched("https://example.org/x", 0, {"content-type": ctype}, body, "direct", mark)


def _raise(*a, **k):
    raise RuntimeError("SECRET-PHRASE-XYZ")


FAULTS = ("page_class", "_convert", "judge_result")


def test_a_refusal_holds_when_class_convert_or_judge_fails(tmp_path, monkeypatch):
    replies, tables = list(_reply_refusals()), list(_tables(tmp_path))
    for fault in FAULTS:
        with monkeypatch.context() as m:
            m.setattr(pagelib, fault, _raise)
            for (name, reply), (source, table), use_copies in itertools.product(replies, tables, (True, False)):
                called = []
                def recorder(label):
                    def r(url): called.append(label); return pagelib.Fetched(url, 0, {}, b"", label, "timeout")
                    return r
                routes = {n: recorder(n) for n in pagelib.ROUTES}
                routes["direct"] = lambda url, reply=reply: reply
                got = pagelib.read("https://example.org/x", routes, table=table, use_copies=use_copies)
                where = f"{fault} / {name} / {source} / use_copies={use_copies}"
                assert set(called) <= pagelib._COPY_ROUTES, where
                assert got.route != "direct" and "SECRET" not in repr(got), where
                if not use_copies:
                    assert called == [], where
    assert len(replies) == 5 * (len(REFUSING_SAMPLE) + 3) and len(tables) == 10


@pytest.mark.parametrize("direct", [_raise, lambda url: None, lambda url: "not a reply"], ids=["raises", "None", "string"])
def test_a_direct_route_that_gives_nothing_usable_gets_copies_only(direct):
    routes = {"direct": direct, "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"), "archive": failing("archive")}
    got = pagelib.read("https://example.org/x", routes)
    assert got.route == "none" and got.tried == [("direct", "not fetched: route error"), ("archive", "not fetched: timeout")]
    assert routes["archive"].calls and "SECRET" not in repr(got)


def test_a_missing_direct_route_gets_copies_only():
    routes = {"parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"), "archive": failing("archive")}
    got = pagelib.read("https://example.org/x", routes)
    assert [t[0] for t in got.tried] == ["direct", "archive"]


def test_a_reply_that_does_not_refuse_and_cannot_be_converted_goes_on_to_the_fallbacks(monkeypatch):
    monkeypatch.setattr(pagelib, "_convert", _raise)
    routes = {"direct": body_route(ARTICLE), "parallel": failing("parallel"), "jina": body_route(ARTICLE, label="jina"),
              "exa": failing("exa"), "archive": failing("archive")}
    got = pagelib.read("https://example.org/x", routes)
    assert got.tried[0] == ("direct", "not fetched: conversion failed") and routes["parallel"].calls and routes["jina"].calls
    assert "SECRET" not in repr(got)


def test_a_conversion_failure_still_sees_a_wall_marker_in_the_raw_page(monkeypatch):
    monkeypatch.setattr(pagelib, "_convert", _raise)
    gate = b'<html><head><script src="https://example.org/privacygate/consent.js"></script></head><body></body></html>'
    routes = {"direct": body_route(gate), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive")}
    got = pagelib.read("https://example.org/x", routes)
    assert [t[0] for t in got.tried] == ["direct", "archive"] and got.tried[0] == ("direct", "wall: consent")


@pytest.mark.parametrize("fault", ["page_class", "judge_result"])
def test_a_reply_the_rule_cannot_check_gets_copies_only(monkeypatch, fault):
    monkeypatch.setattr(pagelib, fault, _raise)
    routes = {"direct": body_route(ARTICLE), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive")}
    got = pagelib.read("https://example.org/x", routes)
    assert [t[0] for t in got.tried] == ["direct", "archive"] and got.tried[0] == ("direct", "not fetched: reply could not be checked")


def test_read_filters_live_routes_after_a_refusal_even_with_an_unchecked_table(monkeypatch):
    monkeypatch.setattr(pagelib, "_checked_table", lambda table: table)
    table = {"refused": ("direct", ["parallel", "jina", "exa"], ["parallel", "jina", "exa", "archive"]),
             "html": ("direct", ["parallel", "jina", "exa"], ["parallel", "jina", "exa", "archive"])}
    routes = {"direct": body_route(ARTICLE, 403), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive")}
    got = pagelib.read("https://example.org/x", routes, table=table)
    assert [t[0] for t in got.tried] == ["direct", "archive"] and all(routes[n].calls == [] for n in LIVE)


# ---- one deadline over the whole fetch


def _fetch_threads():
    return [t for t in threading.enumerate() if t.name.startswith("pagelib-fetch")]


def _assert_workers_end():
    """Every worker is a daemon thread (it cannot keep the process alive) and ends soon: its connection was closed."""
    for t in _fetch_threads():
        assert t.daemon
        t.join(3)
        assert not t.is_alive()


def test_one_deadline_covers_headers_that_drip(server):
    start = time.monotonic()
    got = pagelib.direct(server + "/header-drip", timeout=1.0)
    took = time.monotonic() - start
    assert got.status == 0 and got.error == "timeout" and got.raw == b"" and took < 1.6, took
    _assert_workers_end()


def test_one_deadline_covers_every_redirect_hop(server):
    start = time.monotonic()
    got = pagelib.direct(server + "/slow-hop/0", timeout=1.0)
    took = time.monotonic() - start
    assert got.status == 0 and got.error == "timeout" and got.raw == b"" and took < 1.6, took
    _assert_workers_end()


def test_a_slow_chain_inside_the_deadline_is_read(server):
    got = pagelib.direct(server + "/slow-hop/3", timeout=3.0)
    assert got.status == 200 and got.url == server + "/slow-hop/5"


def test_jinas_deadline_covers_the_open_too():
    release = threading.Event()
    def stalled(req, timeout=0): release.wait(5); return Resp(ARTICLE)
    try:
        start = time.monotonic()
        got = pagelib.jina("https://example.org/x", opener=stalled, timeout=0.3)
        assert got.status == 0 and got.error == "timeout" and got.raw == b"" and time.monotonic() - start < 1
        assert all(t.daemon for t in _fetch_threads())
    finally:
        release.set()
    _assert_workers_end()


# ---- small fixes


@pytest.mark.parametrize("asked, named", [
    ("http://www.gov.uk/rates", "https://www.gov.uk/rates"),
    ("https://gov.uk/rates", "https://www.gov.uk/rates"),
    ("http://www.example.org/a?b=1", "https://example.org/a?b=1"),
])
def test_scheme_and_www_do_not_make_another_page(asked, named):
    routes = {"direct": failing("direct"), "parallel": _named(named), "jina": never("jina"), "exa": never("exa"), "archive": never("archive")}
    assert pagelib.read(asked, routes).route == "parallel"


@pytest.mark.parametrize("asked, named", [
    ("https://www.gov.uk/rates", "https://www.gov.uk/Rates"),
    ("https://www.gov.uk/rates", "https://www.gov.uk:8443/rates"),
    ("https://www.gov.uk/rates?a=1", "https://www.gov.uk/rates?a=2"),
    ("http://www.gov.uk:443/rates", "https://www.gov.uk/rates"),
])
def test_path_case_port_and_query_still_make_another_page(asked, named):
    routes = {"direct": failing("direct"), "parallel": _named(named), "jina": never("jina"), "exa": never("exa"), "archive": failing("archive")}
    assert pagelib.read(asked, routes).tried[1] == ("parallel", "not fetched: reply is for another URL")


def _jina_reply(source: str) -> bytes:
    return f"Title: Rates\n\nURL Source: {source}\n\nMarkdown Content:\n".encode() + b"word " * 80


def test_jina_names_the_url_of_its_url_source_line():
    got = pagelib.jina("https://example.org/x", opener=lambda req, timeout=0: Resp(_jina_reply("https://example.org/other"),
                                                                                  headers={"Content-Type": "text/plain"}))
    assert got.headers["x-reply-url"] == "https://example.org/other"
    def served(req, timeout=0): return Resp(b"word " * 80, headers={"Content-Type": "text/plain", "X-Reply-Url": "https://e.org/y"})
    assert "x-reply-url" not in pagelib.jina("https://example.org/x", opener=served).headers


def test_a_jina_reply_for_another_url_is_a_failed_route():
    def jina_for(source):
        return lambda url: pagelib.jina(url, opener=lambda req, timeout=0: Resp(_jina_reply(source), headers={"Content-Type": "text/plain"}))
    routes = {"direct": failing("direct"), "parallel": failing("parallel"), "jina": jina_for("https://example.org/other"),
              "exa": never("exa"), "archive": failing("archive")}
    got = pagelib.read("https://example.org/x", routes)
    assert got.tried[2] == ("jina", "not fetched: reply is for another URL")
    assert pagelib.read("https://example.org/x", {**routes, "jina": jina_for("https://example.org/x")}).route == "jina"


def test_a_saved_jina_reply_names_its_url():
    raw = page("service-replies/jina_wetten_btw.txt").read_bytes()
    got = pagelib.jina("https://wetten.overheid.nl/BWBR0002629/2026-01-01",
                       opener=lambda req, timeout=0: Resp(raw, headers={"Content-Type": "text/plain"}))
    assert got.headers["x-reply-url"] == "https://wetten.overheid.nl/BWBR0002629/2026-01-01"


class _BrokenItems(dict):
    def items(self): raise RuntimeError("broken")


class _BrokenFlag(dict):
    @property
    def broken(self): raise KeyError("broken")


class _BrokenIter:
    def items(self): return iter(self)
    def __iter__(self): raise OSError("broken")


@pytest.mark.parametrize("table", [_BrokenItems({"html": ("direct", [], [])}), _BrokenFlag({"html": ("direct", [], [])}), _BrokenIter()],
                         ids=["items", "flag", "iter"])
def test_a_table_that_raises_is_a_broken_table(table):
    got = pagelib.read("https://www.gov.uk/rates", {"direct": route_from("govuk_rates.html")}, table=table)
    assert got.route == "direct" and got.notes == [pagelib.BROKEN_NOTE]


def test_the_first_return_to_the_starting_url_is_followed(server):
    got = pagelib.direct(server + "/ret")
    assert got.status == 200 and got.url == server + "/ret"


@pytest.mark.parametrize("path", ["/cookie-hop/0", "/bust?n=0"])
def test_a_hop_chain_with_cookies_or_only_new_queries_refuses_scripts(server, path):
    got = pagelib.direct(server + path)
    assert got.status == 0 and got.error == pagelib.REDIRECT_CHECK
    assert pagelib.refuses_scripts(pagelib.judge_result(got, None), got)
    routes = {"direct": pagelib.direct, "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive")}
    assert [t[0] for t in pagelib.read(server + path, routes).tried] == ["direct", "archive"]


def test_a_host_whose_encoding_changes_its_letters_is_not_fetched():
    def boom(*a, **k): raise AssertionError("must not be called")
    for route in (lambda u: pagelib.direct(u, opener=boom), lambda u: pagelib.jina(u, opener=boom)):
        got = route("https://faß.example/x")
        assert got.status == 0 and got.error == "unsupported URL"
    routes = {"direct": lambda u: pagelib.direct(u, opener=boom), "parallel": route_from("govuk_rates.html", label="parallel"),
              "jina": never("jina"), "exa": never("exa"), "archive": never("archive")}
    got = pagelib.read("https://faß.example/x", routes)
    assert got.route == "parallel" and got.tried == [("direct", "not fetched: unsupported URL")]


# ---- round 3: a failed conversion is still checked for a wall; an abandoned fetch stops; broken contracts fail closed


def _none(*a, **k):
    return None


CONVERSION_FAULTS = {"raises": _raise, "returns None": _none}


def _wall_bodies():
    """(name, body, content type, the direct verdict expected) for walls with status 200 that a conversion failure must not
    hide: the saved page whose wall shows in its markup (eurlex)."""
    yield "eurlex", page("eurlex_etias.html").read_bytes(), "text/html", "wall: bot check"


def test_a_wall_in_a_reply_whose_conversion_failed_gets_copies_only(tmp_path, monkeypatch):
    bodies, tables = list(_wall_bodies()), list(_tables(tmp_path))
    for fault, convert in CONVERSION_FAULTS.items():
        with monkeypatch.context() as m:
            m.setattr(pagelib, "_convert", convert)
            for (name, body, ctype, want), (source, table), use_copies in itertools.product(bodies, tables, (True, False)):
                called = []
                def recorder(label):
                    def r(url): called.append(label); return pagelib.Fetched(url, 0, {}, b"", label, "timeout")
                    return r
                routes = {n: recorder(n) for n in pagelib.ROUTES}
                routes["direct"] = body_route(body, 200, {"content-type": ctype})
                got = pagelib.read("https://example.org/x", routes, table=table, use_copies=use_copies)
                where = f"{fault} / {name} / {source} / use_copies={use_copies}"
                assert got.tried[0] == ("direct", want), where
                assert set(called) <= pagelib._COPY_ROUTES and got.route != "direct", where
                if not use_copies:
                    assert called == [], where
    assert len(bodies) == 1 and len(tables) == 10


@pytest.mark.parametrize("fault", CONVERSION_FAULTS)
@pytest.mark.parametrize("name, want", [("eurlex_etias.html", "wall: bot check")])
def test_a_saved_wall_whose_conversion_failed_calls_no_live_route(monkeypatch, fault, name, want):
    monkeypatch.setattr(pagelib, "_convert", CONVERSION_FAULTS[fault])
    routes = {"direct": route_from(name), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive", "no capture")}
    got = pagelib.read("https://example.org/x", routes)
    assert got.tried[0] == ("direct", want) and [t[0] for t in got.tried] == ["direct", "archive"]  # the patch hits the copy too
    assert all(routes[n].calls == [] for n in LIVE) and routes["archive"].calls


def test_an_html_converter_that_returns_nothing_still_sees_the_wall(monkeypatch):
    monkeypatch.setattr(pagelib, "html_to_text", _none)
    routes = {"direct": route_from("eurlex_etias.html"), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive", "no capture")}
    assert pagelib.read("https://example.org/x", routes).tried[0] == ("direct", "wall: bot check")


@pytest.mark.parametrize("fault", CONVERSION_FAULTS)
def test_an_ordinary_page_whose_conversion_failed_goes_on_to_the_fallbacks(monkeypatch, fault):
    monkeypatch.setattr(pagelib, "_convert", CONVERSION_FAULTS[fault])
    routes = {"direct": route_from("govuk_rates.html"), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
              "archive": failing("archive")}
    got = pagelib.read("https://www.gov.uk/rates", routes)
    assert got.tried[0] == ("direct", "not fetched: conversion failed") and [t[0] for t in got.tried] == ["direct", "parallel", "jina",
                                                                                                         "exa", "archive"]


def test_an_abandoned_fetch_sends_no_further_request(server, monkeypatch):
    import socket
    real = socket.create_connection
    def slow_connect(*a, **k): time.sleep(0.4); return real(*a, **k)
    monkeypatch.setattr(socket, "create_connection", slow_connect)
    got = pagelib.direct(server + "/hop/0", timeout=1.0)  # connects end at about 0.4, 0.8 and 1.2 s: the deadline falls in the third
    returned = time.monotonic()
    seen = list(_Handler.paths)
    assert got.error == "timeout" and seen[:1] == ["/hop/0"] and len(seen) <= 2
    for t in _fetch_threads():
        t.join(1.2)
        assert not t.is_alive()
    assert time.monotonic() - returned < 1.3
    time.sleep(0.5)  # a worker that went on would have sent its next hop by now
    assert _Handler.paths == seen


def test_a_cancelled_worker_stops_at_its_next_hop_and_in_its_body_loop():
    import urllib.request
    pagelib._FETCH.cancelled = threading.Event()
    try:
        assert pagelib._read_body(Resp(ARTICLE), time.monotonic() + 10) == ARTICLE
        pagelib._FETCH.cancelled.set()
        assert pagelib._read_body(Resp(ARTICLE), time.monotonic() + 10) is None
        with pytest.raises(pagelib._Cancelled):
            pagelib._SafeRedirect().http_error_302(urllib.request.Request("http://127.0.0.1/a"), io.BytesIO(), 302, "Found",
                                                   {"location": "/b"})
    finally:
        del pagelib._FETCH.cancelled


@pytest.mark.parametrize("broken", [None, "ok", pagelib.Verdict], ids=["None", "string", "class"])
def test_a_judge_that_returns_no_verdict_is_a_reply_that_could_not_be_checked(monkeypatch, broken):
    monkeypatch.setattr(pagelib, "judge_result", lambda f, c: broken)
    routes = {"direct": body_route(ARTICLE), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive")}
    got = pagelib.read("https://example.org/x", routes)
    assert got.tried[0] == ("direct", "not fetched: reply could not be checked") and [t[0] for t in got.tried] == ["direct", "archive"]


@pytest.mark.parametrize("value", [None, 12, b"https://example.org/x", ["https://example.org/x"], object()])
def test_url_key_of_a_value_that_is_not_a_string_does_not_raise(value):
    key = pagelib._url_key(value)
    assert isinstance(key, tuple) and key != pagelib._url_key("https://example.org/x")
    hash(key)


def test_read_does_not_raise_on_a_reply_without_a_string_url():
    def nameless(url): return pagelib.Fetched(None, 500, {"content-type": "text/html"}, ARTICLE, "direct")
    routes = {"direct": nameless, "parallel": _named("https://example.org/x"), "jina": never("jina"), "exa": never("exa"),
              "archive": never("archive")}
    assert pagelib.read("https://example.org/x", routes).route == "parallel"


def _plain_failure(f, converted):
    return pagelib.Verdict(False, "not fetched: HTTP 500")


@pytest.mark.parametrize("name, reply", list(_reply_refusals()), ids=[n for n, _ in _reply_refusals()])
def test_a_reply_that_refuses_by_itself_refuses_whatever_the_rule_answers(monkeypatch, name, reply):
    monkeypatch.setattr(pagelib, "judge_result", _plain_failure)
    monkeypatch.setattr(pagelib, "refuses_scripts", _none)
    routes = {"direct": lambda url: reply, "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive")}
    got = pagelib.read("https://example.org/x", routes)
    assert [t[0] for t in got.tried] == ["direct", "archive"] and all(routes[n].calls == [] for n in LIVE)


def test_a_reply_that_does_not_refuse_by_itself_is_not_called_a_refusal(monkeypatch):
    monkeypatch.setattr(pagelib, "refuses_scripts", _none)
    for status, headers in ((200, {}), (500, {"cf-mitigated": "passed"}), (404, {"x-amzn-waf-action": ""})):
        assert not pagelib.refusal(pagelib.Fetched("https://example.org/x", status, headers, b"", "direct"))


@pytest.mark.parametrize("named, want", [("https://fass.example/x", "not fetched: reply is for another URL"),
                                         ("https://faß.example/x", "ok")])
def test_the_reply_url_check_encodes_the_host_as_the_fetch_does(named, want):
    routes = {"direct": failing("direct"), "parallel": _named(named), "jina": failing("jina"), "exa": failing("exa"),
              "archive": failing("archive")}
    got = pagelib.read("https://faß.example/x", routes)
    assert (got.tried[1][1] if len(got.tried) > 1 else got.verdict.status) == want
    assert pagelib._url_key("https://faß.example/x") != pagelib._url_key("https://fass.example/x")
    assert pagelib._url_key("https://bücher.example/x") == pagelib._url_key("https://xn--bcher-kva.example/x")


@pytest.mark.parametrize("klass", ["webpage", "", None, ["html"]], ids=["unknown", "empty", "None", "list"])
def test_a_page_class_outside_the_five_names_is_a_reply_that_could_not_be_checked(monkeypatch, klass):
    monkeypatch.setattr(pagelib, "page_class", lambda f: klass)
    routes = {"direct": body_route(ARTICLE), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive")}
    got = pagelib.read("https://example.org/x", routes)
    assert got.tried[0] == ("direct", "not fetched: reply could not be checked") and [t[0] for t in got.tried] == ["direct", "archive"]


# ---- archive round 1: a move after a refusal opens no live service by a side door; a wall verdict refuses by itself


# name: (asked, the move target, the target's own direct fetch refuses, live services allowed on the target)
MOVE_VARIANTS = {
    "same host": ("https://example.org/x", "https://example.org/y", False, False),
    "www": ("https://example.org/x", "https://www.example.org/y", False, False),
    "subdomain": ("https://example.org/x", "https://news.example.org/y", False, False),
    "parent": ("https://news.example.org/x", "https://example.org/y", False, False),
    "sibling": ("https://news.example.org/x", "https://blog.example.org/y", False, False),
    "other host": ("https://example.org/x", "https://example.net/y", False, False),  # I1: no live service after a refusal
    "other host that refuses": ("https://example.org/x", "https://example.net/y", True, False),
}


def move_read(asked, target, target_refuses, status, headers, body, table):
    """`read` of a refusing page whose archive lookup reports a move to `target`; returns (Read, [(route, url), ...])."""
    calls = []

    def recorder(label):
        def r(url): calls.append((label, url)); return pagelib.Fetched(url, 0, {}, b"", label, "timeout")
        return r

    def direct(url):
        calls.append(("direct", url))
        if url == asked:
            return pagelib.Fetched(url, status, headers, body, "direct")
        if target_refuses:
            return pagelib.Fetched(url, 403, {"content-type": "text/html"}, ARTICLE, "direct")
        return pagelib.Fetched(url, 0, {}, b"", "direct", "timeout")

    def archive(url):
        calls.append(("archive", url))
        return pagelib.Fetched(url, 0, {"location": target, pagelib.MOVED_SINCE: "2025-08-02"}, b"", "archive", "moved")

    routes = {**{n: recorder(n) for n in pagelib.ROUTES}, "direct": direct, "archive": archive}
    return pagelib.read(asked, routes, table=table), calls


def test_after_a_refusal_a_move_opens_no_live_service_on_any_host(tmp_path):
    refusals, tables = list(_refusals()), list(_tables(tmp_path))
    moves = {name: 0 for name in MOVE_VARIANTS}
    for (name, klass, status, headers, body, want), (source, table), (variant, (asked, target, refuses, live)) in itertools.product(
            refusals, tables, MOVE_VARIANTS.items()):
        got, calls = move_read(asked, target, refuses, status, headers, body, table)
        on_asked = [label for label, url in calls if url == asked]
        on_target = [label for label, url in calls if url == target]
        where = f"{name} / {source} / {variant}"
        assert got.tried[0] == ("direct", want) and on_asked[0] == "direct" and set(on_asked[1:]) <= pagelib._COPY_ROUTES, where
        assert len(calls) == len(on_asked) + len(on_target), where
        if "archive" not in on_asked:  # the table names no copy route: nothing moves
            assert on_target == [], where
            continue
        moves[variant] += 1
        assert on_target.count("direct") == 1 and on_target[0] == "direct" and "archive" not in on_target, where
        if live and source == "built-in":
            assert on_target == ["direct", *pagelib.BUILTIN_ROUTES["html"][1]], where
        assert set(on_target) <= ({"direct"} | LIVE if live else {"direct"}), where
        if live:
            assert set(on_target) & LIVE, where
    assert all(n == len(refusals) * len(tables) for n in moves.values()), moves  # a bad table falls back to the built-in order


@pytest.mark.parametrize("variant", MOVE_VARIANTS)
def test_the_calls_of_one_move_variant(variant):
    asked, target, refuses, live = MOVE_VARIANTS[variant]
    got, calls = move_read(asked, target, refuses, 403, {"content-type": "text/html"}, ARTICLE, None)
    want = [("direct", asked), ("archive", asked), ("direct", target)]
    if live:
        want += [(n, target) for n in pagelib.BUILTIN_ROUTES["html"][1]]
    assert calls == want and got.url == asked and got.route == "none"


def test_a_wall_verdict_refuses_even_when_refuses_scripts_answers_wrongly(monkeypatch):
    monkeypatch.setattr(pagelib, "refuses_scripts", _none)
    body = f"<html><body><p>{TEXT_WALLS['wall: consent']}</p></body></html>".encode()
    routes = {"direct": body_route(body), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive")}
    got = pagelib.read("https://example.org/x", routes)
    assert got.tried == [("direct", "wall: consent"), ("archive", "not fetched: timeout")]
    assert all(routes[n].calls == [] for n in LIVE)


# ---- final review fixes (2026-12-02)


def _no_live(direct, archive=None):
    """Routes where every live service fails the test when called; the archive records its calls."""
    return {"direct": direct, "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
            "archive": archive or failing("archive", "no capture")}


MOD_SECURITY = (b"<html><body><h1>Not Acceptable!</h1><p>An appropriate representation of the requested resource could not be "
                b"found on this server. This error was generated by Mod_Security.</p></body></html>")


@pytest.mark.parametrize("status,body", [(999, b""), (406, MOD_SECURITY), (400, b"<html><body>Bad request</body></html>"),
                                         (418, b"<html><body>No</body></html>")])
def test_c2b_an_unknown_refusal_opens_no_live_service(status, body):
    routes = _no_live(body_route(body, status))
    got = pagelib.read("https://www.example.org/in/someone", routes)
    assert got.route == "none" and routes["archive"].calls == ["https://www.example.org/in/someone"]
    assert all(routes[n].calls == [] for n in LIVE)


def test_c2b_a_refusing_status_refuses_even_when_its_conversion_fails():
    def broken(f, klass): raise RuntimeError("converter broke")
    routes = _no_live(body_route(MOD_SECURITY, 406))
    got = pagelib.read("https://example.org/x", routes, convert=broken)
    assert got.route == "none" and all(routes[n].calls == [] for n in LIVE)


@pytest.mark.parametrize("status", [404, 410, 500, 503])
def test_c2b_not_found_and_server_errors_still_do_not_refuse(status):
    assert not pagelib.refusing_status(status)


LOGIN_AFTER_REDIRECT = (b"<!doctype html><html><head><title>Sign in - Example Accounts</title></head><body><main><h1>Sign in</h1>"
                        b"<form action=/login method=post><label>Email<input type=email name=u></label><label>Password"
                        b"<input type=password name=p></label><button>Next</button></form><p><a href=/forgot>Forgot password?"
                        b"</a> <a href=/signup>Create account</a></p></main></body></html>")


def test_c2a_a_login_form_reached_by_redirect_refuses():
    routes = _no_live(body_route(LOGIN_AFTER_REDIRECT, at="https://accounts.example.com/signin?continue=https://example.com/doc"))
    got = pagelib.read("https://example.com/doc", routes)
    assert got.route == "none" and got.tried[0] == ("direct", "wall: login")
    assert all(routes[n].calls == [] for n in LIVE) and routes["archive"].calls == ["https://example.com/doc"]


# Item 1 (last fixes): honest short pages with a login box are read, with the soft warning (the final re-review's pages).
FORUM_LOGIN_BOX = ("<html><head><title>Forum - post</title></head><body><header><form action='/login'><input name=u>"
                   "<input type=password name=p><button>Log in</button></form></header><main><h1>How do I reset the counter?</h1>"
                   + "<p>Hold the button for five seconds until the light blinks twice, then release it.</p>" * 6
                   + "</main></body></html>").encode()
PRICING_MODAL = ("<html><head><title>Pricing</title></head><body><main><h1>Pricing</h1>"
                 + "<p>The basic plan costs 9 euro a month and includes ten users.</p>" * 8
                 + "</main><div class='modal fade' id='login'><form><input type=email><input type=password><button>Sign in</button>"
                 "</form></div></body></html>").encode()


@pytest.mark.parametrize("raw,text", [(FORUM_LOGIN_BOX, "Hold the button for five seconds"),
                                      (PRICING_MODAL, "The basic plan costs 9 euro a month")])
def test_item1_a_short_page_with_a_login_box_and_its_own_text_is_read_with_a_warning(raw, text):
    routes = _no_live(body_route(raw))
    got = pagelib.read("https://forum.example/t/1", routes)
    assert got.route == "direct" and got.verdict.ok and got.verdict.status == "ok"
    assert got.verdict.warning.startswith("login wall suspected") and text in got.converted.main
    assert routes["archive"].calls == []


def test_item1_the_text_inside_the_password_form_does_not_count_as_the_page():
    form = ("<html><body><form><p>" + "Write the code you got from the club secretary in the field below, then press the button. " * 5
            + "</p><input type=password></form><p>Help</p></body></html>")
    outside = form.replace("<form><p>", "<p>").replace("</p><input type=password></form>", "</p><form><input type=password></form>")
    for raw, want in ((form, "wall: login"), (outside, "ok")):
        got = pagelib.judge_result(pagelib.Fetched("https://x.example/a", 200, {"content-type": "text/html"}, raw.encode(), "direct"),
                                   pagelib.html_to_text(raw))
        assert got.status == want, (want, got)


# C3: service replies that are not the page


EXCERPTS_ONLY = {"results": [{"url": "https://news.example/b", "full_content": "", "excerpts": [
    "First excerpt of the article that talks about many things and is long enough to look like a page. " * 3,
    "Second excerpt further down the article, several paragraphs later, cut out of its context. " * 3]}]}


@pytest.mark.parametrize("first", [{"url": "https://news.example/b", "full_content": ""},
                                   {"url": "https://news.example/b", "full_content": " \n", "excerpts": []},
                                   {"url": "https://news.example/b", "full_content": None, "excerpts": ["", "  ", None]}])
def test_item4_an_empty_parallel_reply_without_excerpts_is_an_empty_body(first):
    run = fake_run(json.dumps({"results": [first]}).encode())
    got = pagelib.parallel("https://news.example/b", run=run)
    assert got.status == 0 and got.error == "empty body"
    routes = {"direct": failing("direct"), "parallel": lambda u: pagelib.parallel(u, run=run), "jina": failing("jina"),
              "exa": failing("exa"), "archive": failing("archive", "no capture")}
    assert ("parallel", "not fetched: empty body") in pagelib.read("https://news.example/b", routes).tried


def test_c3a_a_parallel_reply_with_excerpts_only_is_a_failed_route():
    run = fake_run(json.dumps(EXCERPTS_ONLY).encode())
    got = pagelib.parallel("https://news.example/b", run=run)
    assert got.status == 0 and got.error == "excerpts only" and got.raw == b""
    routes = {"direct": failing("direct"), "parallel": lambda u: pagelib.parallel(u, run=run), "jina": failing("jina"),
              "exa": failing("exa"), "archive": failing("archive", "no capture")}
    read = pagelib.read("https://news.example/b", routes)
    assert read.route == "none" and ("parallel", "not fetched: excerpts only") in read.tried


JINA_TARGET_403 = ("Title: Access denied\nURL Source: https://news.example/a\nWarning: Target URL returned error 403: Forbidden\n\n"
                   "Markdown Content:\n" + "We are sorry, but your request could not be completed at this time. Our systems "
                   "have detected unusual traffic from your network. Please try again later. " * 3).encode()


def _jina_serving(raw: bytes):
    def r(url):
        r.calls.append(url)
        return pagelib.jina(url, opener=lambda req, timeout=0: Resp(raw, headers={"Content-Type": "text/plain"}))
    r.calls = []
    return r


def test_c3b_a_jina_reply_that_states_the_targets_error_fails_with_that_status():
    got = pagelib.jina("https://news.example/a", opener=lambda req, timeout=0: Resp(JINA_TARGET_403, headers={"Content-Type": "text/plain"}))
    text = got.raw.decode()
    assert pagelib.target_error(got) == 403
    assert pagelib.judge_result(got, pagelib.Converted(text, text)).status == "not fetched: HTTP 403"
    # a fake service route that skips the route's own code (the review's reproduction) is judged the same way
    fake = pagelib.Fetched("https://news.example/a", 200, {"content-type": "text/plain"}, JINA_TARGET_403, "jina")
    assert pagelib.judge_result(fake, pagelib.Converted(text, text)).status == "not fetched: HTTP 403"


def test_c3b_a_refusing_target_status_ends_the_live_routes():
    jina = _jina_serving(JINA_TARGET_403)
    archive = failing("archive", "no capture")
    routes = {"direct": failing("direct"), "parallel": failing("parallel"), "jina": jina, "exa": never("exa"), "archive": archive}
    read = pagelib.read("https://news.example/a", routes)
    assert read.route == "none" and ("jina", "not fetched: HTTP 403") in read.tried
    assert jina.calls == ["https://news.example/a"] and archive.calls == ["https://news.example/a"] and routes["exa"].calls == []


def test_c3b_a_target_not_found_fails_the_service_but_does_not_refuse():
    raw = JINA_TARGET_403.replace(b"error 403: Forbidden", b"error 404: Not Found")
    exa = failing("exa")
    routes = {"direct": failing("direct"), "parallel": failing("parallel"), "jina": _jina_serving(raw), "exa": exa,
              "archive": failing("archive", "no capture")}
    read = pagelib.read("https://news.example/a", routes)
    assert ("jina", "not fetched: HTTP 404") in read.tried and exa.calls == ["https://news.example/a"]


def test_c3b_only_the_reply_head_of_a_service_states_the_targets_error():
    in_page = (b"Title: Errors\nURL Source: https://news.example/a\n\nMarkdown Content:\n" + b"word " * 80
               + b"\nWarning: Target URL returned error 403: Forbidden\n")
    other = JINA_TARGET_403.replace(b"Warning: Target URL returned error 403: Forbidden",
                                    b"Warning: This page contains iframe that are currently hidden, consider enabling iframe processing.")
    for raw in (in_page, other):
        reply = pagelib.Fetched("https://news.example/a", 200, {"content-type": "text/plain"}, raw, "jina")
        assert pagelib.target_error(reply) is None
    own_bytes = pagelib.Fetched("https://news.example/a", 200, {"content-type": "text/plain"}, JINA_TARGET_403, "direct")
    assert pagelib.target_error(own_bytes) is None  # the site's own text quoting the line is page text


def test_c3b_a_fake_service_route_that_states_a_refusal_ends_the_live_routes():
    jina = body_route(JINA_TARGET_403, headers={"content-type": "text/plain"}, label="jina")
    routes = {"direct": failing("direct"), "parallel": failing("parallel"), "jina": jina, "exa": never("exa"),
              "archive": failing("archive", "no capture")}
    read = pagelib.read("https://news.example/a", routes)
    assert read.route == "none" and routes["exa"].calls == [] and ("jina", "not fetched: HTTP 403") in read.tried


# Last fixes item 3 (m-1): a reply without Jina's header block (Exa, Parallel) is never failed by a quoted line.
QUOTED_ERROR_DOC = ("Title: Reader API errors\nURL: https://docs.example/errors\nPublished: 2025-01-01\n\n# Errors\n\nWhen the "
                    "target fails, the reply starts with a line like this:\n\nWarning: Target URL returned error 403: Forbidden\n\n"
                    + "More documentation text follows here. " * 40)


def test_item3_an_exa_or_parallel_reply_that_quotes_the_target_error_line_is_the_page():
    exa_raw = json.dumps({"content": [{"type": "text", "text": QUOTED_ERROR_DOC}]}).encode()
    par_raw = json.dumps({"results": [{"url": None, "full_content": QUOTED_ERROR_DOC.split("\n\n", 1)[1]}]}).encode()
    for name, route in (("exa", lambda u: pagelib.exa(u, run=fake_run(exa_raw))),
                        ("parallel", lambda u: pagelib.parallel(u, run=fake_run(par_raw)))):
        got = route("https://docs.example/errors")
        assert got.status == 200 and pagelib.target_error(got) is None, name
        routes = {"direct": failing("direct"), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
                  "archive": never("archive"), name: route}
        read = pagelib.read("https://docs.example/errors", routes)
        assert read.route == name and "More documentation text" in read.converted.main, (name, read.tried)


# C4: a live redirect to the home page


HOME_PAGE = ("<html><head><title>Example News - Home</title></head><body><nav>"
             + "".join(f"<a href='/s{i}'>Section {i}</a> " for i in range(20)) + "</nav><main>"
             + "".join(f"<article><h2>Headline number {i} of today's front page</h2><p>" + "Teaser text of the story. " * 8
                       + "</p></article>" for i in range(12)) + "</main></body></html>").encode()


def test_c4_a_direct_read_sent_to_the_home_page_tries_the_archive_then_gives_the_warned_direct_reading():
    # Last fixes item 2c (was: NOT CHECKED): without an accepted copy the direct reading is kept, with the soft warning.
    archive = failing("archive", "no capture")
    routes = _no_live(body_route(HOME_PAGE, at="https://news.example/"), archive)
    got = pagelib.read("https://news.example/2024/05/old-story", routes)
    assert got.route == "direct" and got.verdict.ok and got.verdict.status == "ok" and got.final_url == "https://news.example/"
    assert got.verdict.warning.startswith("redirected to the home page") and got.notes[0] == f"warning: {got.verdict.warning}"
    assert got.tried == [("archive", "not fetched: no capture")] and "Headline number 3" in got.converted.main
    assert all(routes[n].calls == [] for n in LIVE) and archive.calls == ["https://news.example/2024/05/old-story"]


def test_c4_a_page_sent_to_the_home_page_is_read_from_its_archive_copy_when_one_exists():
    archive = body_route(ARTICLE, label="archive")
    routes = _no_live(body_route(HOME_PAGE, at="https://news.example/"), archive)
    got = pagelib.read("https://news.example/2024/05/old-story", routes)
    assert got.route == "archive" and got.is_copy and not got.verdict.warning
    assert got.tried == [("direct", "not fetched: redirected to the home page")]
    assert all(routes[n].calls == [] for n in LIVE)


def test_c4_without_copies_the_warned_direct_reading_comes_at_once():
    routes = _no_live(body_route(HOME_PAGE, at="https://news.example/"), never("archive"))
    got = pagelib.read("https://news.example/2024/05/old-story", routes, use_copies=False)
    assert got.route == "direct" and got.verdict.warning.startswith("redirected to the home page") and got.tried == []


# The eight pairs of the final re-review (I-2): a home page asked by another spelling, or another site's address that lands
# on a home page, is read as the page; a deeper path of the same site sent home is read with the warning.
REVIEW_PAIRS = [("https://example.com/en/", "https://example.com/", True),
                ("https://example.com/index.html", "https://example.com/", False),
                ("https://example.com/index.php", "https://example.com/", False),
                ("https://example.com/?utm_source=newsletter", "https://example.com/", False),
                ("https://example.com/?ref=hn", "https://www.example.com/", False),
                ("https://example.com/home", "https://example.com/", True),
                ("https://bit.ly/3xYz", "https://example.com/", False),
                ("https://t.co/AbCd", "https://example.com/", False)]


@pytest.mark.parametrize("asked, final, warned", REVIEW_PAIRS)
def test_c4_the_review_pairs_are_read_directly(asked, final, warned):
    archive = failing("archive", "no capture")
    got = pagelib.read(asked, _no_live(body_route(HOME_PAGE, at=final), archive))
    assert got.route == "direct" and got.verdict.ok and got.final_url == final, got.tried
    assert got.verdict.warning.startswith("redirected to the home page") is warned
    assert archive.calls == ([asked] if warned else [])


@pytest.mark.parametrize("asked, final", [("http://news.example/", "https://news.example/"),
                                          ("https://news.example", "https://www.news.example/"),
                                          ("https://news.example/2024/05/old-story", "https://news.example/2024/05/old-story/"),
                                          ("https://news.example/a", "https://news.example/?p=42")])
def test_c4_a_home_page_asked_or_a_redirect_elsewhere_is_no_removal(asked, final):
    got = pagelib.read(asked, _no_live(body_route(HOME_PAGE, at=final)))
    assert got.route == "direct" and not got.verdict.warning.startswith("redirected to the home page"), got.tried
    # Decision fix round item 2: a move to another address (here another query) is read, with its own warning.
    moved = pagelib._url_key(final) != pagelib._url_key(asked)
    assert got.verdict.warning == (f"redirected to another address: {final}" if moved else ""), got.verdict


# Last fixes item 2: the row a.example/x -> b.example was True; another site's home page is not "sent home" (ruling 2a).
@pytest.mark.parametrize("url, target, sent", [("https://a.example/x", "https://a.example/", True),
                                               ("https://a.example/x", "https://b.example", False),
                                               ("https://bit.ly/3xYz", "https://a.example/", False),
                                               ("https://a.example/", "https://a.example/", False),
                                               ("https://a.example/x", "https://a.example/?p=1", False),
                                               ("https://a.example/x", "https://a.example/y", False),
                                               ("https://news.a.example/x", "https://a.example/", True),
                                               ("https://a.example/index.html", "https://a.example/", False),
                                               ("https://a.example/en/INDEX.PHP?x=1", "https://a.example/", False),
                                               ("https://a.example/default.aspx", "https://a.example/", False),
                                               ("https://a.example/?utm_source=x", "https://a.example/", False),
                                               ("https://a.example/index", "https://a.example/", True),
                                               ("https://a.example/indexes.html/x", "https://a.example/", True),
                                               ("https://a.example/en/", "https://a.example/", True)])
def test_c4_one_home_page_rule(url, target, sent):
    assert pagelib._sent_home(url, target) is sent


# C1a: a short page on another site after redirects


CONSENT_ELSEWHERE = ("<html><head><title>Avant d'accéder au site</title></head><body><h1>Nous respectons votre vie privée</h1><p>"
                     + "Nous et nos partenaires utilisons des cookies pour stocker et accéder à des informations sur votre "
                     "appareil, mesurer l'audience et personnaliser les annonces. " * 4
                     + "</p><button>Tout accepter</button><button>Tout refuser</button></body></html>").encode()
ELSEWHERE = "another site's page suspected"


def test_c1a_a_short_page_on_another_site_after_redirects_carries_a_warning():
    routes = _no_live(body_route(CONSENT_ELSEWHERE, at="https://cmp.consent-vendor.example/?ref=x"))
    got = pagelib.read("https://journal.example.fr/article", routes)
    assert got.route == "direct" and got.verdict.ok and got.verdict.warning.startswith(ELSEWHERE + " ("), got.verdict
    assert got.notes[0].startswith("warning: " + ELSEWHERE) and all(routes[n].calls == [] for n in LIVE)


@pytest.mark.parametrize("raw, final", [
    (CONSENT_ELSEWHERE, "https://consent.example.fr/?ref=x"),  # the same site: no structural signal
    (b"<html><body><h1>Rates</h1><p>" + b"The rates of this year are set as follows. " * 60 + b"</p></body></html>",
     "https://other.example/rates"),  # a long page after a move to another site is the page
])
def test_c1a_a_same_site_or_long_page_after_redirects_gets_only_the_redirect_warning(raw, final):
    # Decision fix round item 2: no "another site" suspicion, but the move to another address is named (was: clean).
    got = pagelib.read("https://journal.example.fr/article", _no_live(body_route(raw, at=final)))
    assert got.route == "direct" and got.verdict.warning == f"redirected to another address: {final}", got.verdict


# I1: after a refusal every move target is read by the direct route alone


def test_i1_a_move_to_another_site_after_a_refusal_opens_no_live_service():
    asked, target = "https://example.org/rates", "https://other.example/rates"
    shell = b"<html><body><div id=app></div><script>" + b"x" * 4000 + b"</script></body></html>"

    def direct(url):
        return pagelib.Fetched(url, 200, {"content-type": "text/html"}, shell, "direct") if url == target else \
            pagelib.Fetched(url, 403, {"content-type": "text/html"}, b"Forbidden", "direct")

    def archive(url):
        return pagelib.Fetched(url, 0, {"location": target, pagelib.MOVED_SINCE: "2025-01-01"}, b"", "archive", "moved")

    routes = _no_live(direct, archive)
    got = pagelib.read(asked, routes)
    assert got.route == "none" and all(routes[n].calls == [] for n in LIVE)
    assert ("direct (new address)", "empty shell") in got.tried


# ---- Decision fix round (5 Dec 2026), items 2-5: redirects, error-page addresses, a service's target status

CANONICAL = "https://news.example/articles/night-buses"


def test_d2_a_direct_read_that_ends_on_another_address_is_read_with_a_warning():
    routes = _no_live(body_route(ARTICLE, at=CANONICAL), never("archive"))
    got = pagelib.read("https://news.example/2024/05/night-buses", routes)
    assert got.route == "direct" and got.verdict.ok and got.verdict.status == "ok" and got.final_url == CANONICAL
    assert got.verdict.warning == f"redirected to another address: {CANONICAL}"
    assert got.notes[0] == f"warning: redirected to another address: {CANONICAL}" and "word" in got.converted.main
    assert all(routes[n].calls == [] for n in LIVE) and got.tried == []


@pytest.mark.parametrize("asked", [CANONICAL + "/", CANONICAL.replace("https:", "http:"), CANONICAL.replace("news.", "www.news."),
                                   CANONICAL.replace("news.example", "NEWS.Example"), CANONICAL + "#comments"])
def test_d2_a_redirect_that_only_respells_the_address_gets_no_warning(asked):
    got = pagelib.read(asked, _no_live(body_route(ARTICLE, at=CANONICAL), never("archive")))
    assert got.route == "direct" and got.verdict.ok and got.verdict.warning == "", got.verdict


def test_d2_the_home_page_rule_is_unchanged_by_the_redirect_warning():
    got = pagelib.read("https://news.example/2024/05/old-story", _no_live(body_route(HOME_PAGE, at="https://news.example/")))
    assert got.verdict.warning.startswith("redirected to the home page") and "another address" not in got.verdict.warning


def test_d2_a_soft_reading_keeps_its_own_warning_after_a_redirect():
    got = pagelib.read("https://news.example/account", _no_live(body_route(SOFT_WALL, at="https://news.example/login")))
    assert got.route == "direct" and got.verdict.warning.startswith("login wall suspected")


def _jina_moved(final: str, warning: str = "", text: str = "") -> bytes:
    """A made-up Jina reply for https://news.example/a with a `Final URL:` line (and a `Warning:` line when given)."""
    head = "Title: Night buses\n\nURL Source: https://news.example/a\n\n" + (f"Final URL: {final}\n\n" if final else "")
    head += f"Warning: {warning}\n\n" if warning else ""
    return (head + "Markdown Content:\n" + (text or "The night buses will run every thirty minutes from March. " * 30)).encode()


def _service_only(jina_route, archive=None):
    return {"direct": failing("direct"), "parallel": failing("parallel"), "jina": jina_route, "exa": never("exa"),
            "archive": archive or never("archive")}


def test_d3_a_jina_reading_whose_final_url_is_another_address_is_read_with_a_warning():
    jina = _jina_serving(_jina_moved("https://news.example/b"))
    got = pagelib.read("https://news.example/a", _service_only(jina))
    assert got.route == "jina" and got.verdict.ok and got.verdict.warning == "redirected to another address: https://news.example/b"
    assert "night buses" in got.converted.main and jina.calls == ["https://news.example/a"]


@pytest.mark.parametrize("final", ["https://news.example/a/", "http://www.news.example/a", ""])
def test_d3_a_jina_final_url_that_only_respells_the_address_gets_no_warning(final):
    got = pagelib.read("https://news.example/a", _service_only(_jina_serving(_jina_moved(final))))
    assert got.route == "jina" and got.verdict.ok and got.verdict.warning == "", got.verdict


def test_d3_the_final_url_is_read_only_from_the_jina_header_block():
    quoted = _jina_moved("", text="Final URL: https://news.example/b\n\n" + "The night buses will run from March. " * 30)
    got = pagelib.jina("https://news.example/a", opener=lambda req, timeout=0: Resp(quoted, headers={"Content-Type": "text/plain"}))
    assert pagelib.FINAL_URL not in got.headers
    sent = pagelib.jina("https://news.example/a", opener=lambda req, timeout=0: Resp(
        _jina_moved(""), headers={"Content-Type": "text/plain", pagelib.FINAL_URL: "https://news.example/b"}))
    assert pagelib.FINAL_URL not in sent.headers  # a server cannot set the route's own header


ERROR_REDIRECT = "not fetched: redirected to an error page"
NOT_HERE = ("<html><head><title>Sorry</title></head><body><h1>Sorry</h1><p>"
            + "We could not find what you asked for. Use the menu or the search box to find your way. " * 30
            + "</p></body></html>").encode()


@pytest.mark.parametrize("final", ["https://news.example/404", "https://news.example/en/404.html", "https://news.example/404/"])
def test_d4_a_direct_read_redirected_to_an_error_path_is_a_not_found(final):
    archive = failing("archive", "no capture")
    routes = _no_live(body_route(NOT_HERE, at=final), archive)
    got = pagelib.read("https://news.example/2024/05/old-story", routes)
    assert got.route == "none" and got.tried[0] == ("direct", ERROR_REDIRECT), got.tried
    assert archive.calls == ["https://news.example/2024/05/old-story"] and all(routes[n].calls == [] for n in LIVE)


def test_d4_an_archive_copy_is_read_after_a_redirect_to_an_error_path():
    routes = _no_live(body_route(NOT_HERE, at="https://news.example/404"), body_route(ARTICLE, label="archive"))
    got = pagelib.read("https://news.example/2024/05/old-story", routes)
    assert got.route == "archive" and got.is_copy and got.tried == [("direct", ERROR_REDIRECT)]


@pytest.mark.parametrize("final", ["https://news.example/docs/404-error-codes", "https://news.example/404s.html",
                                   "https://news.example/a404/b"])
def test_d4_a_path_that_only_contains_404_is_no_error_page(final):
    got = pagelib.read("https://news.example/docs/errors", _no_live(body_route(ARTICLE, at=final), never("archive")))
    assert got.route == "direct" and got.verdict.ok and got.verdict.warning == f"redirected to another address: {final}"


def test_d4_a_jina_reading_whose_final_url_is_an_error_path_is_a_not_found():
    archive = failing("archive", "no capture")
    jina = _jina_serving(_jina_moved("https://news.example/404"))
    got = pagelib.read("https://news.example/a", _service_only(jina, archive))
    assert got.route == "none" and ("jina", ERROR_REDIRECT) in got.tried, got.tried
    assert archive.calls == ["https://news.example/a"]  # the copies are next; exa (never) is not called


ARTICLE_TEXT = "The night buses will run every thirty minutes between midnight and five from March onwards. " * 40


def test_d5_a_target_403_with_a_whole_ordinary_page_is_read_with_a_warning():
    archive = failing("archive", "no capture")
    jina = _jina_serving(_jina_moved("", "Target URL returned error 403: Forbidden", ARTICLE_TEXT))
    routes = _service_only(jina, archive)
    got = pagelib.read("https://news.example/a", routes)
    assert got.route == "jina" and got.verdict.ok and got.verdict.status == "ok", got.tried
    assert got.verdict.warning == "the service reported HTTP 403 from the site" and "night buses" in got.converted.main
    # the target refused: the live routes end (exa is not called), the copies are still tried before the warned reading
    assert jina.calls == ["https://news.example/a"] and routes["exa"].calls == [] and archive.calls == ["https://news.example/a"]


@pytest.mark.parametrize("text, status", [
    ("Access to this page has been denied. Please try again later. " * 8, "not fetched: HTTP 403"),  # short wall text
    ("<script>window._cf_chl_opt = {cType: 'managed'};</script>\n" + "One moment please. " * 15, "wall: bot check"),  # marker
    ("Sorry.", "not fetched: HTTP 403")])  # nearly empty
def test_d5_a_target_403_with_a_wall_or_an_empty_reply_is_refused_as_before(text, status):
    archive = failing("archive", "no capture")
    jina = _jina_serving(_jina_moved("", "Target URL returned error 403: Forbidden", text))
    got = pagelib.read("https://news.example/a", _service_only(jina, archive))
    assert got.route == "none" and ("jina", status) in got.tried, got.tried
    assert archive.calls == ["https://news.example/a"]


@pytest.mark.parametrize("code", [404, 410])
def test_d5_a_target_not_found_stays_a_failure_however_long_the_page(code):
    reply = pagelib.Fetched("https://news.example/a", 200, {"content-type": "text/plain"},
                            _jina_moved("", f"Target URL returned error {code}: Gone", ARTICLE_TEXT), "jina")
    text = reply.raw.decode()
    assert pagelib.judge_result(reply, pagelib.Converted(text, text)).status == f"not fetched: HTTP {code}"


# ---- Review of the decision fix round (5 Dec 2026): an asked error path, and a service reading after a direct redirect

SHELL_PAGE = b'<html><head><script src="/app.js"></script></head><body><div id="root"></div></body></html>'


@pytest.mark.parametrize("asked,final", [
    ("https://docs.example/Web/HTTP/Status/404", "https://docs.example/Web/HTTP/Reference/Status/404"),
    ("https://docs.example/status/404", "https://docs.example/status/404?lang=en"),
    ("https://docs.example/404.html", "https://docs.example/en/404.html")])
def test_r1_an_asked_address_on_an_error_path_is_not_refused_after_a_redirect(asked, final):
    got = pagelib.read(asked, _no_live(body_route(ARTICLE, at=final), never("archive")))
    assert got.route == "direct" and got.verdict.ok and got.verdict.warning == f"redirected to another address: {final}", got.tried


def test_r2_a_service_reading_after_a_direct_redirect_carries_the_redirect_warning():
    direct = body_route(SHELL_PAGE, at="https://news.example/b")
    jina = _jina_serving(_jina_moved(""))
    routes = {"direct": direct, "parallel": failing("parallel"), "jina": jina, "exa": never("exa"), "archive": never("archive")}
    got = pagelib.read("https://news.example/a", routes)
    assert got.route == "jina" and got.verdict.ok, got.tried
    assert got.verdict.warning == "redirected to another address: https://news.example/b"
