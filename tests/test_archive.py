"""The archive route: the capture list decides between a dated copy, a moved page and a removed page, and `read` follows a
move to the new address once. No test touches the network: the capture list comes from a fake `get_json` or a fake
opener, and the one test of the real opener uses a local server on 127.0.0.1 standing in for the archive."""
from __future__ import annotations

import gzip
import itertools
import json
import random
import re
import threading
import urllib.parse
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

import pagelib
from conftest import made, page
from test_chain import SOFT_WALL, Resp, body_route, failing, never, route_from

TODAY = date(2026, 12, 2)
FIELDS = ("timestamp", "original", "statuscode", "digest", "mimetype")
ARTICLE = b"<html><head><title>Rates</title></head><body><p>" + b"word " * 120 + b"</p></body></html>"


def caps(*rows):
    return [dict(zip(FIELDS, r)) for r in rows]


def cdx(*rows):
    """A capture list as the archive sends it: a header row, then one row per capture."""
    return [list(FIELDS), *[list(r) for r in rows]]


def cdx_file(name):
    return json.loads(made(name).read_text(encoding="utf-8"))


def clock():
    return TODAY


class Opener:
    """A fake opener that records every request and answers from `replies`: (status, headers, body) per call, in order."""

    def __init__(self, *replies):
        self.replies, self.requests = list(replies), []

    def __call__(self, req, timeout=0):
        self.requests.append(req)
        status, headers, body = self.replies.pop(0)
        return Resp(body, url=req.full_url, headers=headers, status=status)

    @property
    def urls(self):
        return [r.full_url for r in self.requests]


def archive_route(listing, *copies, opener=None):
    """The real archive route with the capture list `listing` (from `get_json`) and the copy replies `copies`."""
    seen = []
    op = opener or Opener(*copies)
    def get_json(target): seen.append(target); return listing
    def route(url): return pagelib.archive(url, opener=op, get_json=get_json, clock=clock)
    route.lists, route.opener = seen, op
    return route


# ---- which capture the list points to


def test_newest_good_capture_is_a_copy_with_its_age():
    s = pagelib.archive_state(caps(("20260301120000", "https://example.org/a", "200", "D1", "text/html"),
                                   ("20261003120000", "https://example.org/a", "200", "D2", "text/html")), TODAY)
    assert (s.kind, s.timestamp, s.age_days) == ("copy", "20261003120000", 60)


def test_a_run_of_redirects_at_the_end_means_moved_not_the_last_good_copy():
    s = pagelib.archive_state(caps(("20250707120000", "https://example.org/faq", "200", "D1", "text/html"),
                                   ("20250802120000", "https://example.org/faq", "301", "D2", "text/html"),
                                   ("20260910120000", "https://example.org/faq", "301", "D2", "text/html")), TODAY)
    assert (s.kind, s.since) == ("moved", "2025-08-02")
    assert s.timestamp == "20260910120000" and (s.before.kind, s.before.timestamp) == ("copy", "20250707120000")


def test_a_404_after_the_last_good_capture_means_removed():
    s = pagelib.archive_state(caps(("20260115120000", "https://example.org/p", "200", "D1", "text/html"),
                                   ("20260820120000", "https://example.org/p", "404", "D3", "text/html")), TODAY)
    assert (s.kind, s.last_seen, s.since) == ("removed", "2026-01-15", "2026-08-20")


def test_no_capture():
    assert pagelib.archive_state([], TODAY).kind == "none"


def test_the_run_of_permanent_redirects_starts_after_the_last_other_capture_and_a_temporary_one_is_ignored():
    s = pagelib.archive_state(caps(("20250101000000", "https://example.org/a", "301", "D1", "text/html"),
                                   ("20250301000000", "https://example.org/a", "200", "D2", "text/html"),
                                   ("20250501000000", "https://example.org/a", "302", "D3", "text/html"),
                                   ("20250601000000", "https://example.org/a", "301", "D4", "text/html")), TODAY)
    assert (s.kind, s.since, s.timestamp) == ("moved", "2025-06-01", "20250601000000")


def test_removed_dates_the_first_404_or_410_after_the_last_good_capture():
    s = pagelib.archive_state(caps(("20260115120000", "https://example.org/p", "200", "D1", "text/html"),
                                   ("20260301120000", "https://example.org/p", "301", "D2", "text/html"),
                                   ("20260410120000", "https://example.org/p", "410", "D3", "text/html"),
                                   ("20260820120000", "https://example.org/p", "404", "D4", "text/html")), TODAY)
    assert (s.kind, s.last_seen, s.since) == ("removed", "2026-01-15", "2026-04-10")


def test_only_404s_is_removed_without_a_last_seen_date():
    s = pagelib.archive_state(caps(("20260115120000", "https://example.org/p", "404", "D1", "text/html")), TODAY)
    assert (s.kind, s.last_seen, s.since) == ("removed", "", "2026-01-15")


def test_a_page_that_came_back_after_a_404_is_a_copy():
    s = pagelib.archive_state(caps(("20260115120000", "https://example.org/p", "404", "D1", "text/html"),
                                   ("20260820120000", "https://example.org/p", "200", "D2", "text/html")), TODAY)
    assert (s.kind, s.timestamp) == ("copy", "20260820120000")


def test_a_revisit_counts_as_the_capture_it_repeats():
    s = pagelib.archive_state(caps(("20260101000000", "https://example.org/a", "200", "D1", "text/html"),
                                   ("20260201000000", "https://example.org/a", "404", "D2", "text/html"),
                                   ("20260301000000", "https://example.org/a", "-", "D1", "warc/revisit")), TODAY)
    assert (s.kind, s.timestamp) == ("copy", "20260301000000")
    s = pagelib.archive_state(caps(("20260101000000", "https://example.org/a", "200", "D1", "text/html"),
                                   ("20260201000000", "https://example.org/a", "404", "D2", "text/html"),
                                   ("20260301000000", "https://example.org/a", "-", "D2", "warc/revisit")), TODAY)
    assert (s.kind, s.since) == ("removed", "2026-02-01")


def test_a_revisit_of_an_unknown_capture_is_a_copy_candidate_whose_fetch_decides():
    s = pagelib.archive_state(caps(("20260101000000", "https://example.org/a", "200", "D1", "text/html"),
                                   ("20260301000000", "https://example.org/a", "-", "D9", "warc/revisit"),
                                   ("20260401000000", "https://example.org/a", "-", "", "warc/revisit")), TODAY)
    assert (s.kind, s.timestamp) == ("copy", "20260401000000")


def test_a_server_error_capture_is_ignored():
    s = pagelib.archive_state(caps(("20261003120000", "https://example.org/a", "200", "D1", "text/html"),
                                   ("20261115120000", "https://example.org/a", "503", "D2", "text/html")), TODAY)
    assert (s.kind, s.timestamp, s.age_days) == ("copy", "20261003120000", 60)


def test_a_capture_newer_than_today_is_zero_days_old():
    s = pagelib.archive_state(caps(("20261205000000", "https://example.org/a", "200", "D1", "text/html")), TODAY)
    assert (s.kind, s.age_days) == ("copy", 0)


def test_the_capture_order_does_not_matter():
    rows = caps(("20261003120000", "https://example.org/a", "200", "D2", "text/html"),
                ("20260301120000", "https://example.org/a", "200", "D1", "text/html"))
    assert pagelib.archive_state(rows, TODAY).timestamp == "20261003120000"


def test_malformed_rows_are_skipped():
    rows = [None, "row", {"timestamp": "2026"}, {"timestamp": "20269999999999", "original": "https://example.org/a", "statuscode": "200"},
            {"timestamp": "20261003120000", "original": "https://example.org/a", "statuscode": "ok"},
            {"timestamp": 20261003120000, "original": "https://example.org/a", "statuscode": "200"},
            {"timestamp": "20261003120000", "original": "", "statuscode": "200"},
            *caps(("20260301120000", "https://example.org/a", "200", "D1", "text/html"))]
    s = pagelib.archive_state(rows, TODAY)
    assert (s.kind, s.timestamp) == ("copy", "20260301120000")
    assert pagelib.archive_state(rows[:-1], TODAY).kind == "none"


def test_the_hand_made_capture_lists():
    rows = [dict(zip(FIELDS, r)) for r in cdx_file("cdx_copy.json")[1:]]
    assert (pagelib.archive_state(rows, TODAY).kind, pagelib.archive_state(rows, TODAY).timestamp) == ("copy", "20261003120000")
    rows = [dict(zip(FIELDS, r)) for r in cdx_file("cdx_moved.json")[1:]]
    assert pagelib.archive_state(rows, TODAY).since == "2025-08-02"
    rows = [dict(zip(FIELDS, r)) for r in cdx_file("cdx_removed.json")[1:]]
    assert pagelib.archive_state(rows, TODAY).kind == "removed"


# ---- the route: the two requests it builds and what it returns


def test_the_route_asks_for_the_capture_list_then_the_stored_bytes():
    route = archive_route(cdx_file("cdx_copy.json"), (200, {"Content-Type": "text/html"}, ARTICLE))
    got = route("https://example.org/cpi")
    assert route.lists == ["https://web.archive.org/cdx/search/cdx?url=https%3A%2F%2Fexample.org%2Fcpi&output=json"
                           "&fl=timestamp,original,statuscode,digest,mimetype&limit=-30"]
    assert route.opener.urls == ["https://web.archive.org/web/20261003120000id_/https://example.org/cpi"]  # id_: no toolbar
    assert got.status == 200 and got.error == "" and got.route == "archive" and got.raw == ARTICLE
    assert got.url == "https://example.org/cpi"  # the asked page, not the archive's address
    assert got.headers[pagelib.COPY_DATE] == "2026-10-03" and got.headers[pagelib.COPY_AGE] == "60"
    assert got.headers[pagelib.COPY_ADDRESS] == "https://web.archive.org/web/20261003120000/https://example.org/cpi"


@pytest.mark.parametrize("asked, stored, copy", [
    ("https://example.org/a b?x=1&y=2#part", "https://example.org/a%20b?x=1&y=2",
     "https://web.archive.org/web/20261003120000id_/https://example.org/a%20b?x=1&y=2"),
    ("https://bücher.example/Türkiye?q=ç&r=1#top", "https://xn--bcher-kva.example/T%C3%BCrkiye?q=%C3%A7&r=1",
     "https://web.archive.org/web/20261003120000id_/https://xn--bcher-kva.example/T%C3%BCrkiye?q=%C3%A7&r=1"),
    ("https://example.org/Türkiye?q=ç", "https://example.org/Türkiye?q=ç",
     "https://web.archive.org/web/20261003120000id_/https://example.org/T%C3%BCrkiye?q=%C3%A7"),
    ("https://bücher.example/a", "https://bücher.example/a", "https://web.archive.org/web/20261003120000id_/https://xn--bcher-kva.example/a"),
])
def test_an_awkward_url_is_one_query_value_in_the_list_and_the_archives_own_form_in_the_copy_address(asked, stored, copy):
    route = archive_route(cdx(("20261003120000", stored, "200", "D1", "text/html")), (200, {"Content-Type": "text/html"}, ARTICLE))
    got = route(asked)
    query = urllib.parse.urlsplit(route.lists[0]).query
    assert urllib.parse.parse_qs(query) == {"url": [pagelib._request_url(asked)], "output": ["json"],
                                            "fl": ["timestamp,original,statuscode,digest,mimetype"], "limit": ["-30"]}
    assert "#" not in route.lists[0] and " " not in route.lists[0] and route.lists[0].isascii()
    assert route.opener.urls == [copy] and got.status == 200 and got.url == asked


def test_both_requests_go_to_the_archive_host_with_the_generic_headers():
    listing = json.dumps(cdx_file("cdx_copy.json")).encode()
    op = Opener((200, {"Content-Type": "application/json"}, listing), (200, {"Content-Type": "text/html"}, ARTICLE))
    got = pagelib.archive("https://example.org/cpi", opener=op, clock=clock)
    assert got.status == 200 and got.headers[pagelib.COPY_DATE] == "2026-10-03" and len(op.requests) == 2
    for req in op.requests:
        sent = {k.lower(): v for k, v in req.header_items()}
        assert urllib.parse.urlsplit(req.full_url).hostname == "web.archive.org"
        assert sent["user-agent"] == "investigate-skill/1.1" and sent["accept-encoding"] == "identity"
        assert not {"cookie", "referer", "from", "authorization"} & set(sent)


@pytest.mark.parametrize("reply", [None, "", "text", 5, {"error": "Blocked Site Error"}, [["foo", "bar"]], ["not a row"], [[]]])
def test_an_unreadable_capture_list_is_none_with_a_fixed_reason(reply):
    route = archive_route(reply)
    got = route("https://example.org/a")
    assert got.status == 0 and got.error == "archive: capture list not readable" and route.opener.requests == []


@pytest.mark.parametrize("reply", [[], [list(FIELDS)], cdx(("20261003120000", "https://example.org/other", "200", "D1", "text/html"))])
def test_an_empty_capture_list_or_one_for_other_pages_is_no_capture(reply):
    route = archive_route(reply)
    got = route("https://example.org/a")
    assert got.status == 0 and got.error == "no capture" and route.opener.requests == []


def test_captures_of_the_same_page_in_another_spelling_count():
    route = archive_route(cdx(("20261003120000", "http://www.example.org/a/", "200", "D1", "text/html")),
                          (200, {"Content-Type": "text/html"}, ARTICLE))
    assert route("https://example.org/a").status == 200
    assert route.opener.urls == ["https://web.archive.org/web/20261003120000id_/https://example.org/a"]


def test_a_failed_list_fetch_is_not_readable_and_the_copy_is_not_asked_for():
    op = Opener((503, {"Content-Type": "text/html"}, b"busy"))
    got = pagelib.archive("https://example.org/a", opener=op, clock=clock)
    assert got.error == "archive: capture list not readable" and len(op.requests) == 1


def test_a_removed_page_gives_its_dates_and_fetches_no_copy():
    route = archive_route(cdx_file("cdx_removed.json"))
    got = route("https://example.org/p")
    assert got.status == 0 and got.error == "removed (last seen 2026-01-15)" and route.opener.requests == []
    route = archive_route(cdx(("20260820120000", "https://example.org/p", "410", "D1", "text/html")))
    assert route("https://example.org/p").error == "removed (no good capture listed)"


def test_a_moved_page_gives_the_target_from_the_captured_redirect():
    loc = "https://web.archive.org/web/20250802120000id_/https://example.org/new?a=1&b=2"
    route = archive_route(cdx_file("cdx_moved.json"), (301, {"Location": loc}, b""))
    got = route("https://example.org/old")
    assert route.opener.urls == ["https://web.archive.org/web/20260910120000id_/https://example.org/old"]
    assert (got.status, got.error, got.raw, got.url) == (0, "moved", b"", "https://example.org/old")
    assert got.headers == {"location": "https://example.org/new?a=1&b=2", pagelib.MOVED_SINCE: "2025-08-02"}


@pytest.mark.parametrize("loc, target", [
    ("/web/20250802120000id_/https://example.org/new", "https://example.org/new"),
    ("/web/20250802120000/https://example.org/new", "https://example.org/new"),
    ("https://example.org/new#x", "https://example.org/new"),
    ("/en/new", "https://example.org/en/new"),
    ("new", "https://example.org/new"),
    ("ftp://example.org/new", None),
    ("/web/20250802120000id_/javascript:alert(1)", None),
    ("https://web.archive.org/save/https://example.org/new", None),
    ("", None),
])
def test_the_target_is_read_from_any_form_of_the_location(loc, target):
    route = archive_route(cdx_file("cdx_moved.json"), (302, {"Location": loc} if loc else {}, b""))
    got = route("https://example.org/old")
    assert got.error == "moved" and got.headers.get("location") == target and got.headers[pagelib.MOVED_SINCE] == "2025-08-02"


def test_a_copy_the_archive_redirects_is_not_taken():
    route = archive_route(cdx_file("cdx_copy.json"), (302, {"Location": "/web/20261004000000id_/https://example.org/cpi"}, b""))
    got = route("https://example.org/cpi")
    assert got.status == 0 and got.error == "archive: copy not served at its capture address" and len(route.opener.requests) == 1


def test_the_route_never_raises():
    def boom(*a, **k): raise RuntimeError("SECRET-PHRASE-XYZ")
    got = pagelib.archive("https://example.org/a", opener=boom, get_json=boom, clock=clock)
    assert got.status == 0 and got.error == "archive: capture list not readable"
    got = pagelib.archive("https://example.org/cpi", opener=boom, get_json=lambda t: cdx_file("cdx_copy.json"), clock=clock)
    assert got.status == 0 and got.error.startswith("network error") and "SECRET" not in repr(got)
    got = pagelib.archive("https://example.org/cpi", opener=boom, get_json=lambda t: cdx_file("cdx_copy.json"), clock=boom)
    assert got.status == 0 and got.error == "archive: capture list not readable"
    assert pagelib.archive("ftp://example.org/a", opener=boom, get_json=boom).error == "unsupported URL"


def test_the_route_table_uses_the_real_archive_route():
    assert pagelib.ROUTES["archive"] is pagelib.archive


# ---- a copy is data: the failure rule judges it like any page


def test_an_archive_copy_carries_its_date_and_is_marked_as_a_copy():
    body = gzip.compress(page("bls_cpi.archive.html").read_bytes())
    routes = {"direct": failing("direct"), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
              "archive": archive_route(cdx_file("cdx_copy.json"), (200, {"Content-Type": "text/html"}, body))}
    got = pagelib.read("https://example.org/cpi", routes)
    assert got.is_copy and got.route == "archive" and got.copy_date == "2026-10-03" and any("days old" in n for n in got.notes)
    assert got.verdict.ok and got.final_url == "https://example.org/cpi"
    assert got.notes == ["read through archive", "archive copy captured 2026-10-03 (60 days old)",
                         "archive address: https://web.archive.org/web/20261003120000/https://example.org/cpi"]


WALL = b"<html><head><title>Just a moment...</title></head><body><p>Checking your browser before accessing.</p></body></html>"
SHELL = b'<html><head><script src="/app.js"></script></head><body><div id="root"></div></body></html>'
ERROR_PAGE = (b"<html><head><title>404 Not Found</title></head><body><h1>Not found</h1><p>"
              + b"The page you asked for is not here any more. Use the search box or the menu to find what you need. " * 3 + b"</p></body></html>")


@pytest.mark.parametrize("body, status", [(WALL, "wall: bot check"), (SHELL, "not fetched: empty body"), (ERROR_PAGE, "error page")])
def test_a_capture_listed_as_200_whose_stored_body_fails_the_rule_is_a_failed_copy(body, status):
    routes = {"direct": failing("direct"), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
              "archive": archive_route(cdx_file("cdx_copy.json"), (200, {"Content-Type": "text/html"}, body))}
    got = pagelib.read("https://example.org/cpi", routes)
    assert got.route == "none" and not got.is_copy and got.copy_date == "" and got.converted is None
    assert got.tried[-1] == ("archive", status)
    assert not any("days old" in n for n in got.notes)


def test_a_soft_copy_is_accepted_with_the_warning_and_the_copy_notes():
    routes = {"direct": failing("direct"), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
              "archive": archive_route(cdx_file("cdx_copy.json"), (200, {"Content-Type": "text/html"}, SOFT_WALL))}
    got = pagelib.read("https://example.org/cpi", routes)
    assert got.route == "archive" and got.is_copy and got.verdict.warning
    assert got.notes[0].startswith("warning: login wall suspected")
    assert got.notes[1:] == ["read through archive", "archive copy captured 2026-10-03 (60 days old)",
                             "archive address: https://web.archive.org/web/20261003120000/https://example.org/cpi"]


def test_a_server_cannot_label_a_page_as_an_archive_copy():
    heads = {"Content-Type": "text/html", "X-Copy-Date": "1999-01-01", "X-Copy-Age": "1", "X-Copy-Address": "https://e.org/"}
    got = pagelib.direct("https://example.org/a", opener=Opener((200, heads, ARTICLE)))
    assert not {pagelib.COPY_DATE, pagelib.COPY_AGE, pagelib.COPY_ADDRESS} & set(got.headers)


# ---- after a refusal: the real archive route is the only thing called, and it contacts only the archive


def test_after_a_refusal_the_real_archive_route_is_the_only_route_called_and_it_contacts_only_the_archive():
    op = Opener((200, {"Content-Type": "application/json"}, json.dumps(cdx_file("cdx_copy.json")).encode()),
                (200, {"Content-Type": "text/html"}, ARTICLE))
    routes = {"direct": body_route(ARTICLE, 403), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": lambda u: pagelib.archive(u, opener=op, clock=clock)}
    got = pagelib.read("https://example.org/cpi", routes)
    # A 403 with a page of 600 visible characters fails closed as a wall since the 403/429 wall checks (was HTTP 403).
    assert got.route == "archive" and got.is_copy and got.tried == [("direct", "wall: bot check")]
    assert len(op.requests) == 2 and {urllib.parse.urlsplit(u).hostname for u in op.urls} == {"web.archive.org"}


# ---- read follows a move once


def _by_url(pages: dict, label="direct"):
    """A fake route that serves `pages[url]` (a Fetched factory) and records the URLs asked."""
    def r(url): r.calls.append(url); return pages.get(url, lambda u: pagelib.Fetched(u, 0, {}, b"", label, "timeout"))(url)
    r.calls = []; return r


def _serve(name):
    return lambda u: pagelib.Fetched(u, 200, {"content-type": "text/html"}, page(name).read_bytes(), "direct")


def _moved_archive(location="https://web.archive.org/web/20250802120000id_/https://example.org/new"):
    return archive_route(cdx_file("cdx_moved.json"), (301, {"Location": location}, b""))


def test_read_follows_a_move_and_reads_the_new_address_live():
    routes = {"direct": _by_url({"https://example.org/new": _serve("govuk_rates.html")}), "parallel": failing("parallel"),
              "jina": failing("jina"), "exa": failing("exa"), "archive": _moved_archive()}
    got = pagelib.read("https://example.org/old", routes)
    assert got.verdict.ok and got.final_url == "https://example.org/new" and got.route == "direct" and not got.is_copy
    assert "moved from https://example.org/old to https://example.org/new since 2025-08-02" in got.notes
    assert got.url == "https://example.org/old"
    assert routes["direct"].calls == ["https://example.org/old", "https://example.org/new"]
    assert routes["archive"].lists and len(routes["archive"].lists) == 1  # one capture-list lookup, none for the new address
    assert got.tried == [("direct", "not fetched: timeout"), ("parallel", "not fetched: timeout"), ("jina", "not fetched: timeout"),
                         ("exa", "not fetched: timeout"), ("archive", "moved")]


def test_after_a_refusal_a_move_to_the_same_host_gets_its_own_direct_fetch_and_its_own_rule():
    refuse = lambda u: pagelib.Fetched(u, 403, {"content-type": "text/html"}, ARTICLE, "direct")
    routes = {"direct": _by_url({"https://example.org/old": refuse, "https://example.org/new": refuse}), "parallel": never("parallel"),
              "jina": never("jina"), "exa": never("exa"), "archive": _moved_archive()}
    got = pagelib.read("https://example.org/old", routes)
    assert got.route == "none" and not got.verdict.ok and routes["direct"].calls == ["https://example.org/old", "https://example.org/new"]
    # A 403 with a page of 600 visible characters fails closed as a wall since the 403/429 wall checks (was HTTP 403).
    assert got.tried == [("direct", "wall: bot check"), ("archive", "moved"), ("direct (new address)", "wall: bot check")]
    assert got.final_url == "https://example.org/new"
    assert got.notes[-2:] == ["moved from https://example.org/old to https://example.org/new since 2025-08-02",
                              "new address not readable: https://example.org/new"]
    assert len(routes["archive"].lists) == 1


def test_a_failed_new_address_tries_its_own_live_fallbacks_but_never_the_archive_again():
    routes = {"direct": _by_url({}), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
              "archive": _moved_archive()}
    got = pagelib.read("https://example.org/old", routes)
    assert got.route == "none" and len(routes["archive"].lists) == 1
    assert [t[0] for t in got.tried] == ["direct", "parallel", "jina", "exa", "archive", "direct (new address)",
                                         "parallel (new address)", "jina (new address)", "exa (new address)"]
    assert routes["parallel"].calls == ["https://example.org/old", "https://example.org/new"]


@pytest.mark.parametrize("location", ["https://web.archive.org/web/20250802120000id_/ftp://example.org/new", ""])
def test_a_move_to_no_usable_address_is_not_followed(location):
    routes = {"direct": _by_url({}), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
              "archive": _moved_archive(location)}
    got = pagelib.read("https://example.org/old", routes)
    assert got.route == "none" and routes["direct"].calls == ["https://example.org/old"]
    assert got.tried[-1] == ("archive", "not fetched: moved") and not any(n.startswith("moved from") for n in got.notes)


def test_a_soft_service_reading_still_wins_when_the_new_address_fails():
    soft = lambda u: pagelib.Fetched(u, 200, {"content-type": "text/html"}, SOFT_WALL, "parallel")
    routes = {"direct": _by_url({}), "parallel": _by_url({"https://example.org/old": soft}, "parallel"), "jina": failing("jina"),
              "exa": failing("exa"), "archive": _moved_archive()}
    got = pagelib.read("https://example.org/old", routes)
    assert got.route == "parallel" and got.verdict.warning and got.final_url == "https://example.org/old"
    assert got.notes[-3:] == ["moved from https://example.org/old to https://example.org/new since 2025-08-02",
                              "new address not readable: https://example.org/new", "read through parallel"]


# ---- the real opener, against a local server standing in for the archive


class _Archive(BaseHTTPRequestHandler):
    paths: list[str] = []

    def log_message(self, *a):
        pass

    def _send(self, status, body, headers):
        self.send_response(status)
        for k, v in headers.items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        _Archive.paths.append(self.path)
        if self.path.startswith("/cdx/search/cdx?"):
            self._send(200, json.dumps(cdx_file("cdx_moved.json")).encode(), {"Content-Type": "application/json"})
        elif self.path.startswith("/web/20260910120000id_/"):
            self._send(301, b"", {"Location": "/web/20260910120000id_/https://example.org/new"})
        else:
            self._send(200, ARTICLE, {"Content-Type": "text/html"})


@pytest.fixture
def archive_server(monkeypatch, local_server_ok):
    for name in ("http_proxy", "https_proxy", "all_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("no_proxy", "*")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _Archive)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    _Archive.paths = []
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    monkeypatch.setattr(pagelib, "ARCHIVE", base)
    yield base
    srv.shutdown()
    srv.server_close()
    thread.join()


def test_the_real_opener_never_follows_the_captured_redirect(archive_server):
    got = pagelib.archive("https://example.org/old", clock=clock)
    assert got.error == "moved" and got.headers["location"] == "https://example.org/new"
    assert len(_Archive.paths) == 2 and _Archive.paths[0].startswith("/cdx/search/cdx?url=https%3A%2F%2Fexample.org%2Fold&")
    assert _Archive.paths[1] == "/web/20260910120000id_/https://example.org/old"


# ---- round 1: the rule reads spellings, repeats and redirects as a careful person would


def state_of(name):
    return pagelib.archive_state([dict(zip(FIELDS, r)) for r in cdx_file(name)[1:]], TODAY)


def test_an_http_spelling_that_keeps_redirecting_while_https_answers_has_its_run_removed_and_gives_the_newest_https_copy():
    s = state_of("cdx_everyday_spellings.json")  # http, www, a trailing dot and a user@ form among the rows; revisits too
    assert (s.kind, s.since, s.timestamp) == ("moved", "at least 2026-12-01", "20261201160000")  # the newest row is http's 301
    assert (s.before.kind, s.before.timestamp, s.before.age_days) == ("copy", "20261201120000", 1)


def test_https_answered_in_2024_then_only_http_redirects_reads_the_redirect_and_gives_the_2024_copy_with_three_requests():
    s = state_of("cdx_http_redirects_to_https.json")
    assert (s.kind, s.since, s.before.kind, s.before.timestamp) == ("moved", "at least 2025-01-10", "copy", "20240301120000")
    listing = json.dumps(cdx_file("cdx_http_redirects_to_https.json")).encode()
    op = Opener((200, {"Content-Type": "application/json"}, listing),
                (301, {"Location": "https://web.archive.org/web/20261130120000id_/https://example.org/a"}, b""),
                (200, {"Content-Type": "text/html"}, ARTICLE))
    got = pagelib.archive("https://example.org/a", opener=op, clock=clock)
    assert op.urls == ["https://web.archive.org/cdx/search/cdx?url=https%3A%2F%2Fexample.org%2Fa&output=json"
                       "&fl=timestamp,original,statuscode,digest,mimetype&limit=-30",
                       "https://web.archive.org/web/20261130120000id_/https://example.org/a",
                       "https://web.archive.org/web/20240301120000id_/https://example.org/a"]
    assert got.status == 200 and got.error == "" and got.url == "https://example.org/a" and got.raw == ARTICLE
    assert got.headers[pagelib.COPY_DATE] == "2024-03-01" and got.headers[pagelib.COPY_AGE] == str((TODAY - date(2024, 3, 1)).days)
    assert got.headers[pagelib.COPY_ADDRESS] == "https://web.archive.org/web/20240301120000/https://example.org/a"


def test_s1_a_stale_http_capture_neither_hides_the_move_nor_is_offered_as_the_copy():
    s = state_of("cdx_s1_moved_with_stale_http.json")
    assert (s.kind, s.since, s.timestamp, s.last_seen) == ("moved", "2025-08-02", "20260910120000", "2024-05-01")
    route = archive_route(cdx_file("cdx_s1_moved_with_stale_http.json"),
                          (301, {"Location": "https://web.archive.org/web/20260910120000id_/https://example.org/help/faq"}, b""))
    got = route("https://example.org/faq")
    assert (got.error, got.headers["location"], got.headers[pagelib.MOVED_SINCE]) == ("moved", "https://example.org/help/faq", "2025-08-02")
    assert route.opener.urls == ["https://web.archive.org/web/20260910120000id_/https://example.org/faq"]


def test_s2_a_removed_page_whose_http_spelling_redirects_to_it_is_removed_with_two_requests():
    s = state_of("cdx_s2_removed_then_http_redirects.json")
    assert (s.kind, s.before.kind, s.before.last_seen, s.before.since) == ("moved", "removed", "2025-01-15", "2026-03-10")
    route = archive_route(cdx_file("cdx_s2_removed_then_http_redirects.json"),
                          (301, {"Location": "https://web.archive.org/web/20261001120000id_/https://example.org/p"}, b""))
    got = route("https://example.org/p")
    assert (got.status, got.error) == (0, "removed (last seen 2025-01-15)")
    assert route.opener.urls == ["https://web.archive.org/web/20261001120000id_/https://example.org/p"]


def test_a_redirect_to_the_same_page_with_nothing_before_it_is_no_copy():
    route = archive_route(cdx(("20250802120000", "http://example.org/a", "301", "R", "text/html")),
                          (301, {"Location": "/web/20250802120000id_/https://www.example.org/a/"}, b""))
    got = route("https://example.org/a")
    assert (got.status, got.error) == (0, "archive: newest capture redirects to the same page") and len(route.opener.requests) == 1


def test_rows_that_are_all_revisits_of_an_unknown_capture_give_the_newest_as_a_candidate_that_the_route_fetches():
    rows = cdx(("20261001000000", "https://example.org/a", "-", "Z", "warc/revisit"),
               ("20261101000000", "http://example.org/a", "-", "Z", "warc/revisit"))
    s = pagelib.archive_state([dict(zip(FIELDS, r)) for r in rows[1:]], TODAY)
    assert (s.kind, s.timestamp) == ("copy", "20261101000000")
    route = archive_route(rows, (200, {"Content-Type": "text/html"}, ARTICLE))
    assert route("https://example.org/a").headers[pagelib.COPY_DATE] == "2026-11-01"
    assert route.opener.urls == ["https://web.archive.org/web/20261101000000id_/https://example.org/a"]
    route = archive_route(rows, (302, {"Location": "/web/20260101000000id_/https://example.org/a"}, b""))  # fails safely
    assert route("https://example.org/a").error == "archive: copy not served at its capture address"


def test_a_revisit_is_resolved_by_a_capture_in_another_spelling():
    s = pagelib.archive_state(caps(("20260101000000", "http://www.example.org/a", "404", "G", "text/html"),
                                   ("20260201000000", "https://example.org/a", "200", "A", "text/html"),
                                   ("20260301000000", "https://example.org/a", "-", "G", "warc/revisit")), TODAY)
    assert (s.kind, s.last_seen, s.since) == ("removed", "2026-02-01", "2026-03-01")


@pytest.mark.parametrize("code", ["302", "303", "307"])
def test_a_newer_temporary_redirect_is_not_a_move(code):
    s = pagelib.archive_state(caps(("20261003120000", "https://example.org/a", "200", "A", "text/html"),
                                   ("20261103120000", "https://example.org/a", code, "B", "text/html")), TODAY)
    assert (s.kind, s.timestamp) == ("copy", "20261003120000")


def test_a_308_is_a_move_like_a_301():
    s = pagelib.archive_state(caps(("20261003120000", "https://example.org/a", "200", "A", "text/html"),
                                   ("20261103120000", "https://example.org/a", "308", "B", "text/html")), TODAY)
    assert (s.kind, s.since) == ("moved", "2026-11-03")


def test_403_captures_are_neither_a_copy_nor_a_removal():
    s = pagelib.archive_state(caps(("20261003120000", "https://example.org/a", "200", "A", "text/html"),
                                   ("20261103120000", "https://example.org/a", "403", "B", "text/html"),
                                   ("20261113120000", "https://example.org/a", "403", "B", "text/html")), TODAY)
    assert (s.kind, s.timestamp) == ("copy", "20261003120000")
    assert pagelib.archive_state(caps(("20261103120000", "https://example.org/a", "403", "B", "text/html")), TODAY).kind == "none"


def test_a_200_and_a_404_with_the_same_timestamp_give_one_state_in_either_order():
    rows = caps(("20261003120000", "https://example.org/a", "404", "G", "text/html"),
                ("20261003120000", "http://example.org/a", "200", "A", "text/html"),
                ("20261003120000", "https://example.org/a", "301", "R", "text/html"))
    states = {repr(pagelib.archive_state(list(order), TODAY)) for order in itertools.permutations(rows)}
    assert len(states) == 1 and pagelib.archive_state(rows, TODAY).kind == "copy"
    gone = caps(("20261003120000", "https://example.org/a", "404", "G", "text/html"),
                ("20261003120000", "https://example.org/a", "410", "H", "text/html"))
    assert {repr(pagelib.archive_state(list(o), TODAY)) for o in itertools.permutations(gone)} == \
        {repr(pagelib.ArchiveState("removed", "20261003120000", since="2026-10-03"))}


def test_the_rule_never_raises_on_any_rows():
    rng = random.Random(5)
    values = [None, 5, "", "-", "200", "301", "404", "20261003120000", "20250101000000", "https://example.org/a",
              "http://www.example.org/a", ["x"], {"a": 1}, "99999999999999", "D1"]
    for _ in range(3000):
        rows = [{k: rng.choice(values) for k in rng.sample(FIELDS, rng.randint(0, 5))} for _ in range(rng.randint(0, 6))]
        rows += caps(*[(rng.choice(["20261003120000", "20250101000000"]), "https://example.org/a",
                        rng.choice(["200", "301", "308", "302", "404", "410", "403", "503", "-"]), rng.choice(["D1", "D2", ""]), "text/html")
                       for _ in range(rng.randint(0, 6))])
        rng.shuffle(rows)
        assert pagelib.archive_state(rows, TODAY).kind in ("copy", "moved", "removed", "none")


def test_a_move_to_the_home_page_is_a_removal_and_nothing_is_followed():
    route = archive_route(cdx_file("cdx_moved.json"), (301, {"Location": "/web/20250802120000id_/https://example.org/"}, b""))
    got = route("https://example.org/old")
    assert (got.status, got.error) == (0, "removed (now redirects to the home page, last seen 2025-07-07)")
    routes = {"direct": _by_url({}), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
              "archive": archive_route(cdx_file("cdx_moved.json"), (301, {"Location": "https://example.org"}, b""))}
    got = pagelib.read("https://example.org/old", routes)
    assert got.route == "none" and routes["direct"].calls == ["https://example.org/old"]
    assert got.tried[-1] == ("archive", "not fetched: removed (now redirects to the home page, last seen 2025-07-07)")
    assert not any(n.startswith("moved from") for n in got.notes)


def test_a_move_of_the_home_page_itself_is_a_move():
    route = archive_route(cdx(("20250802120000", "https://example.org/", "301", "R", "text/html")),
                          (301, {"Location": "https://example.net/"}, b""))
    assert route("https://example.org/").headers["location"] == "https://example.net/"


# ---- round 1: labels


def test_a_copy_keeps_the_asked_url_when_the_direct_fetch_was_redirected_before_the_refusal():
    routes = {"direct": body_route(ARTICLE, 403, at="https://example.org/b"), "parallel": never("parallel"), "jina": never("jina"),
              "exa": never("exa"), "archive": archive_route(cdx_file("cdx_copy.json"), (200, {"Content-Type": "text/html"}, ARTICLE))}
    got = pagelib.read("https://example.org/cpi", routes)
    assert got.route == "archive" and got.is_copy and got.final_url == "https://example.org/cpi"


@pytest.mark.parametrize("asked, listed, address", [
    ("https://example.org/a%20b", "https://example.org/a b#MARKER-FRAG", "https://example.org/a%20b"),
    ("https://example.org/a b", "https://MARKER-USER@example.org/a%20b", "https://example.org/a%20b"),
    ("https://bücher.example/Türkiye", "https://xn--bcher-kva.example/T%C3%BCrkiye#MARKER-FRAG",
     "https://xn--bcher-kva.example/T%C3%BCrkiye"),
])
def test_copy_addresses_are_built_from_the_asked_page_never_from_the_listed_text(asked, listed, address):
    routes = {"direct": failing("direct"), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
              "archive": archive_route(cdx(("20261003120000", listed, "200", "D1", "text/html")),
                                       (200, {"Content-Type": "text/html"}, ARTICLE))}
    got = pagelib.read(asked, routes)
    assert got.route == "archive" and routes["archive"].opener.urls == [f"https://web.archive.org/web/20261003120000id_/{address}"]
    assert got.notes[-1] == f"archive address: https://web.archive.org/web/20261003120000/{address}"
    assert "MARKER" not in repr(got) and "MARKER" not in repr(routes["archive"].opener.urls)


def test_a_copy_one_day_old_says_day():
    routes = {"direct": failing("direct"), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
              "archive": archive_route(cdx_file("cdx_everyday_spellings.json"),
                                       (301, {"Location": "/web/20261201160000id_/https://example.org/news"}, b""),
                                       (200, {"Content-Type": "text/html"}, ARTICLE))}
    got = pagelib.read("https://example.org/news", routes)
    assert "archive copy captured 2026-12-01 (1 day old)" in got.notes
    assert routes["archive"].opener.urls == ["https://web.archive.org/web/20261201160000id_/https://example.org/news",
                                             "https://web.archive.org/web/20261201120000id_/https://example.org/news"]


def test_the_move_target_in_the_note_is_the_routes_own_encoded_form():
    loc = "https://web.archive.org/web/20250802120000id_/https://bücher.example/neu ort#MARKER-FRAG"
    routes = {"direct": _by_url({"https://xn--bcher-kva.example/neu%20ort": _serve_body(ARTICLE)}), "parallel": failing("parallel"),
              "jina": failing("jina"), "exa": failing("exa"), "archive": _moved_archive(loc)}
    got = pagelib.read("https://example.org/old", routes)
    assert got.route == "direct" and "MARKER" not in repr(got)
    assert got.notes[-1] == "moved from https://example.org/old to https://xn--bcher-kva.example/neu%20ort since 2025-08-02"


# ---- round 1: after a refusal a move opens no live service on the same site


def _serve_body(raw, status=200):
    return lambda u: pagelib.Fetched(u, status, {"content-type": "text/html"}, raw, "direct")


@pytest.mark.parametrize("asked, target", [
    ("https://example.org/old", "https://example.org/new"),
    ("https://example.org/old", "https://www.example.org/new"),
    ("https://www.example.org/old", "https://example.org/new"),
    ("https://example.org/old", "https://news.example.org/new"),
    ("https://news.example.org/old", "https://example.org/new"),
    ("https://news.example.org/old", "https://blog.example.org/new"),
    ("https://a.b.example.org/old", "https://example.org/new"),
])
def test_after_a_refusal_a_move_on_the_same_site_is_read_directly_only(asked, target):
    loc = f"https://web.archive.org/web/20250802120000id_/{target}"
    routes = {"direct": _by_url({asked: _serve_body(ARTICLE, 403)}), "parallel": never("parallel"), "jina": never("jina"),
              "exa": never("exa"), "archive": archive_route(cdx(("20250802120000", asked, "301", "R", "text/html")),
                                                            (301, {"Location": loc}, b""))}
    got = pagelib.read(asked, routes)
    assert routes["direct"].calls == [asked, target] and len(routes["archive"].lists) == 1
    assert [t[0] for t in got.tried] == ["direct", "archive", "direct (new address)"]
    assert got.notes[-2:] == [f"moved from {asked} to {target} since at least 2025-08-02", f"new address not readable: {target}"]


def test_after_a_refusal_a_move_to_another_site_is_read_directly_only():
    # Changed in the final fix round (review I1): a move found after a refusal never opens the live services, on any site.
    loc = "https://web.archive.org/web/20250802120000id_/https://example.net/new"
    routes = {"direct": _by_url({"https://example.org/old": _serve_body(ARTICLE, 403)}), "parallel": never("parallel"),
              "jina": never("jina"), "exa": never("exa"), "archive": _moved_archive(loc)}
    got = pagelib.read("https://example.org/old", routes)
    assert got.route == "none" and got.notes[-1] == "new address not readable: https://example.net/new"
    assert all(routes[n].calls == [] for n in ("parallel", "jina", "exa"))
    assert routes["direct"].calls == ["https://example.org/old", "https://example.net/new"] and len(routes["archive"].lists) == 1


def test_a_move_after_a_page_that_did_not_refuse_still_gets_its_live_fallbacks_on_the_same_host():
    routes = {"direct": _by_url({}), "parallel": failing("parallel"), "jina": failing("jina"), "exa": failing("exa"),
              "archive": _moved_archive()}
    pagelib.read("https://example.org/old", routes)
    assert routes["parallel"].calls == ["https://example.org/old", "https://example.org/new"]


# ---- round 2: a same-page redirect removes only its own spelling's run; the newest capture decides


A, HTTP, WWW = "https://example.org/a", "http://example.org/a", "http://www.example.org/a"
LIST_URL = ("https://web.archive.org/cdx/search/cdx?url=https%3A%2F%2Fexample.org%2Fa&output=json"
            "&fl=timestamp,original,statuscode,digest,mimetype&limit=-30")


def capture_url(ts):
    return f"https://web.archive.org/web/{ts}id_/{A}"


class Captures:
    """A fake archive that answers by the capture asked for: `targets` maps a timestamp to the page its stored redirect
    names (`SAME` for the asked page itself) or to `COPY` (the stored bytes). Any other capture is a 404, so a request for
    the wrong capture never looks right. The first request is the capture list."""

    def __init__(self, listing, targets):
        self.listing, self.targets, self.urls = listing, targets, []

    def __call__(self, req, timeout=0):
        self.urls.append(req.full_url)
        if len(self.urls) == 1:
            return Resp(json.dumps(self.listing).encode(), url=req.full_url, headers={"Content-Type": "application/json"})
        m = re.fullmatch(r"https://web\.archive\.org/web/(\d{14})id_/(.+)", req.full_url)
        target = self.targets.get(m.group(1)) if m else None
        if target == COPY:
            return Resp(ARTICLE, url=req.full_url, headers={"Content-Type": "text/html"})
        if target:
            return Resp(b"", url=req.full_url, headers={"Location": f"/web/{m.group(1)}id_/{target}"}, status=301)
        return Resp(b"gone", url=req.full_url, headers={"Content-Type": "text/html"}, status=404)


COPY, SAME = "copy", A


def run_archive(rows, targets):
    """The real route on the list `rows` for the page `A`, with the archive `Captures(rows, targets)`."""
    op = Captures(cdx(*rows), targets)
    return pagelib.archive(A, opener=op, clock=clock), op.urls


def ts(day, hour="12"):
    return day.replace("-", "") + hour + "0000"


Q = [(ts("2024-03-01"), A, "200", "C1", "text/html"), (ts("2024-06-01"), HTTP, "301", "R1", "text/html"),
     (ts("2025-08-02"), A, "301", "M1", "text/html"), (ts("2025-09-01"), HTTP, "301", "R1", "text/html"),
     (ts("2026-09-10"), A, "301", "M1", "text/html")]
Q_TARGETS = {ts("2024-03-01"): COPY, ts("2024-06-01"): SAME, ts("2025-09-01"): SAME,
             ts("2025-08-02"): "https://example.org/new-place", ts("2026-09-10"): "https://example.org/new-place"}

# Q3: only 301 rows of both spellings, the earliest from http; the newest is http (Q3) or https (Q3b).
Q3 = [(ts("2026-01-01"), HTTP, "301", "R1", "text/html"), (ts("2026-02-01"), A, "301", "M1", "text/html"),
      (ts("2026-03-01"), HTTP, "301", "R1", "text/html"), (ts("2026-04-01"), A, "301", "M1", "text/html"),
      (ts("2026-05-01"), HTTP, "301", "R1", "text/html")]
Q3_TARGETS = {ts("2026-01-01"): SAME, ts("2026-03-01"): SAME, ts("2026-05-01"): SAME,
              ts("2026-02-01"): "https://example.org/new", ts("2026-04-01"): "https://example.org/new"}
Q3B = Q3[:-1]

EVERYDAY = [(ts("2024-03-01"), A, "200", "C1", "text/html")] + \
    [(ts(day), HTTP, "301", "R1", "text/html") for day in ("2025-01-10", "2025-06-01", "2026-03-15", "2026-11-30")]
INTERLEAVED = [(ts("2026-11-01"), HTTP, "301", "R1", "text/html"), (ts("2026-11-02"), A, "200", "C1", "text/html"),
               (ts("2026-11-03"), WWW, "301", "R2", "text/html"), (ts("2026-11-04", "08"), HTTP, "301", "R1", "text/html"),
               (ts("2026-11-04"), A, "200", "C2", "text/html")]
ANSWER_IN_THE_RUN = [(ts("2024-05-01"), A, "200", "C1", "text/html"), (ts("2025-08-02"), A, "301", "M1", "text/html"),
                     (ts("2025-10-01"), HTTP, "200", "C2", "text/html"), (ts("2026-09-10"), A, "301", "M1", "text/html")]
ONLY_SAME_PAGE = [(f"2026{m:02d}{d:02d}120000", HTTP, "301", "R1", "text/html") for m in range(1, 11) for d in (1, 11, 21)]
ONLY_MOVES = [(f"2026{m:02d}{d:02d}120000", A, "301", "M1", "text/html") for m in range(1, 11) for d in (1, 11, 21)]
TWO_SPELLINGS_SAME_PAGE = [(ts("2024-03-01"), A, "200", "C1", "text/html"), (ts("2025-01-01"), HTTP, "301", "R1", "text/html"),
                           (ts("2025-02-01"), WWW, "301", "R2", "text/html"), (ts("2026-01-01"), HTTP, "301", "R1", "text/html"),
                           (ts("2026-02-01"), WWW, "301", "R2", "text/html")]
OTHER_SPELLING_HOME = [(ts("2024-03-01"), A, "200", "C1", "text/html"), (ts("2025-01-01"), A, "301", "M1", "text/html"),
                       (ts("2026-01-01"), HTTP, "301", "R1", "text/html")]


def state(rows):
    return pagelib.archive_state(caps(*rows), TODAY)


def test_q_a_move_on_https_is_not_hidden_by_the_everyday_http_redirect():
    s = state(Q)
    assert (s.kind, s.since, s.timestamp, s.last_seen) == ("moved", "2025-08-02", ts("2026-09-10"), "2024-03-01")
    got, urls = run_archive(Q, Q_TARGETS)
    assert (got.status, got.error, got.raw) == (0, "moved", b"")
    assert got.headers == {"location": "https://example.org/new-place", pagelib.MOVED_SINCE: "2025-08-02"}
    assert urls == [LIST_URL, capture_url(ts("2026-09-10"))]


def test_q3_only_redirects_of_two_spellings_the_newest_to_the_same_page_reads_the_other_spelling():
    s = state(Q3)
    assert (s.kind, s.since, s.timestamp) == ("moved", "at least 2026-01-01", ts("2026-05-01"))
    assert (s.before.kind, s.before.since, s.before.timestamp) == ("moved", "at least 2026-02-01", ts("2026-04-01"))
    got, urls = run_archive(Q3, Q3_TARGETS)
    assert got.error == "moved" and got.headers == {"location": "https://example.org/new", pagelib.MOVED_SINCE: "at least 2026-02-01"}
    assert urls == [LIST_URL, capture_url(ts("2026-05-01")), capture_url(ts("2026-04-01"))]


def test_q3b_the_same_list_with_https_newest_is_a_move_with_two_requests():
    assert (state(Q3B).kind, state(Q3B).since) == ("moved", "at least 2026-02-01")
    got, urls = run_archive(Q3B, Q3_TARGETS)
    assert got.error == "moved" and got.headers["location"] == "https://example.org/new"
    assert urls == [LIST_URL, capture_url(ts("2026-04-01"))]


def test_the_everyday_case_gives_the_2024_https_copy_with_three_requests():
    s = state(EVERYDAY)
    assert (s.kind, s.since, s.before.kind, s.before.timestamp) == ("moved", "at least 2025-01-10", "copy", ts("2024-03-01"))
    got, urls = run_archive(EVERYDAY, {**{r[0]: SAME for r in EVERYDAY[1:]}, ts("2024-03-01"): COPY})
    assert got.status == 200 and got.raw == ARTICLE and got.headers[pagelib.COPY_DATE] == "2024-03-01"
    assert urls == [LIST_URL, capture_url(ts("2026-11-30")), capture_url(ts("2024-03-01"))]


def test_interleaved_spellings_with_an_https_200_newest_is_a_copy_with_two_requests():
    assert (state(INTERLEAVED).kind, state(INTERLEAVED).timestamp) == ("copy", ts("2026-11-04"))
    got, urls = run_archive(INTERLEAVED, {ts("2026-11-04"): COPY})
    assert got.status == 200 and got.headers[pagelib.COPY_DATE] == "2026-11-04" and urls == [LIST_URL, capture_url(ts("2026-11-04"))]


def test_an_answer_of_another_spelling_inside_the_run_does_not_hide_the_newer_move():
    s = state(ANSWER_IN_THE_RUN)
    assert (s.kind, s.since, s.timestamp, s.last_seen) == ("moved", "2025-08-02", ts("2026-09-10"), "2024-05-01")
    got, urls = run_archive(ANSWER_IN_THE_RUN, {ts("2025-08-02"): "https://example.org/b", ts("2026-09-10"): "https://example.org/b",
                                                ts("2025-10-01"): COPY})
    assert got.error == "moved" and got.headers == {"location": "https://example.org/b", pagelib.MOVED_SINCE: "2025-08-02"}
    assert urls == [LIST_URL, capture_url(ts("2026-09-10"))]


def test_s1_and_s2_keep_their_states():
    s1 = state_of("cdx_s1_moved_with_stale_http.json")
    assert (s1.kind, s1.since) == ("moved", "2025-08-02")
    s2 = state_of("cdx_s2_removed_then_http_redirects.json")
    assert (s2.kind, s2.since) == ("moved", "at least 2026-06-01")
    assert (s2.before.kind, s2.before.last_seen, s2.before.since) == ("removed", "2025-01-15", "2026-03-10")  # the route: test_s2_...


def test_thirty_redirects_to_the_same_page_and_nothing_else_is_no_copy_after_two_requests():
    assert len(ONLY_SAME_PAGE) == 30 and state(ONLY_SAME_PAGE).before.kind == "none"
    got, urls = run_archive(ONLY_SAME_PAGE, {r[0]: SAME for r in ONLY_SAME_PAGE})
    assert (got.status, got.error) == (0, "archive: newest capture redirects to the same page")
    assert urls == [LIST_URL, capture_url("20261021120000")]


def test_thirty_redirects_to_another_page_are_a_move_since_at_least_the_first_row():
    assert len(ONLY_MOVES) == 30 and (state(ONLY_MOVES).kind, state(ONLY_MOVES).since) == ("moved", "at least 2026-01-01")
    got, urls = run_archive(ONLY_MOVES, {r[0]: "https://example.org/b" for r in ONLY_MOVES})
    assert got.error == "moved" and got.headers == {"location": "https://example.org/b", pagelib.MOVED_SINCE: "at least 2026-01-01"}
    assert urls == [LIST_URL, capture_url("20261021120000")]


def test_a_move_since_at_least_reaches_the_note_of_read():
    routes = {"direct": _by_url({"https://example.org/b": _serve("govuk_rates.html")}), "parallel": failing("parallel"),
              "jina": failing("jina"), "exa": failing("exa"),
              "archive": archive_route(cdx(*ONLY_MOVES), (301, {"Location": "https://example.org/b"}, b""))}
    got = pagelib.read(A, routes)
    assert "moved from https://example.org/a to https://example.org/b since at least 2026-01-01" in got.notes


def test_two_spellings_that_both_redirect_to_the_same_page_give_the_older_https_copy_with_four_requests():
    s = state(TWO_SPELLINGS_SAME_PAGE)
    assert (s.timestamp, s.before.kind, s.before.timestamp, s.before.before.kind) == \
        (ts("2026-02-01"), "moved", ts("2026-01-01"), "copy")
    got, urls = run_archive(TWO_SPELLINGS_SAME_PAGE, {**{r[0]: SAME for r in TWO_SPELLINGS_SAME_PAGE[1:]}, ts("2024-03-01"): COPY})
    assert got.status == 200 and got.raw == ARTICLE and got.headers[pagelib.COPY_DATE] == "2024-03-01"
    assert urls == [LIST_URL, capture_url(ts("2026-02-01")), capture_url(ts("2026-01-01")), capture_url(ts("2024-03-01"))]
    assert {urllib.parse.urlsplit(u).hostname for u in urls} == {"web.archive.org"}


HTTPS_WWW, SLASH, HTTP_SLASH = "https://www.example.org/a", "https://example.org/a/", "http://example.org/a/"
THREE_SPELLINGS_SAME_PAGE = TWO_SPELLINGS_SAME_PAGE + [(ts("2026-03-01"), HTTPS_WWW, "301", "R3", "text/html")]
THREE_SPELLINGS_SAME_PAGE_TARGETS = {**{r[0]: SAME for r in THREE_SPELLINGS_SAME_PAGE[1:]}, ts("2024-03-01"): COPY}
LAST_SPELLING_MOVED = THREE_SPELLINGS_SAME_PAGE
FOUR_SPELLINGS_SAME_PAGE = [(ts("2026-01-01"), HTTP, "301", "R1", "text/html"), (ts("2026-02-01"), WWW, "301", "R2", "text/html"),
                            (ts("2026-03-01"), HTTPS_WWW, "301", "R3", "text/html"), (ts("2026-04-01"), SLASH, "301", "R4", "text/html")]
FIVE_SPELLINGS_SAME_PAGE = [(ts("2024-03-01"), A, "200", "C1", "text/html")] + FOUR_SPELLINGS_SAME_PAGE + \
    [(ts("2026-05-01"), HTTP_SLASH, "301", "R5", "text/html")]


def test_three_spellings_that_redirect_to_the_same_page_give_the_older_https_copy_with_five_requests():
    got, urls = run_archive(THREE_SPELLINGS_SAME_PAGE, THREE_SPELLINGS_SAME_PAGE_TARGETS)
    assert got.status == 200 and got.headers[pagelib.COPY_DATE] == "2024-03-01"
    assert urls == [LIST_URL, capture_url(ts("2026-03-01")), capture_url(ts("2026-02-01")), capture_url(ts("2026-01-01")),
                    capture_url(ts("2024-03-01"))]
    assert {urllib.parse.urlsplit(u).hostname for u in urls} == {"web.archive.org"}


def test_when_the_last_remaining_spelling_redirects_to_another_page_it_is_a_move():
    targets = {**THREE_SPELLINGS_SAME_PAGE_TARGETS, ts("2026-01-01"): "https://example.org/new-place"}
    got, urls = run_archive(LAST_SPELLING_MOVED, targets)
    assert got.error == "moved" and got.headers == {"location": "https://example.org/new-place", pagelib.MOVED_SINCE: "at least 2025-01-01"}
    assert urls == [LIST_URL, capture_url(ts("2026-03-01")), capture_url(ts("2026-02-01")), capture_url(ts("2026-01-01"))]


def test_four_spellings_that_all_redirect_to_the_same_page_stop_with_five_requests():
    got, urls = run_archive(FOUR_SPELLINGS_SAME_PAGE, {r[0]: SAME for r in FOUR_SPELLINGS_SAME_PAGE})
    assert (got.status, got.error) == (0, "archive: newest captures redirect to the same page")
    assert urls == [LIST_URL] + [capture_url(r[0]) for r in reversed(FOUR_SPELLINGS_SAME_PAGE)]
    assert {urllib.parse.urlsplit(u).hostname for u in urls} == {"web.archive.org"}


def test_at_most_four_redirect_captures_are_read_even_when_a_copy_is_left():
    got, urls = run_archive(FIVE_SPELLINGS_SAME_PAGE, {**{r[0]: SAME for r in FIVE_SPELLINGS_SAME_PAGE[1:]}, ts("2024-03-01"): COPY})
    assert (got.status, got.error) == (0, "archive: newest captures redirect to the same page")
    assert urls == [LIST_URL] + [capture_url(r[0]) for r in reversed(FIVE_SPELLINGS_SAME_PAGE[2:])]  # 4 reads, no fifth, no copy


def test_a_redirect_of_another_spelling_read_third_to_a_home_page_is_a_removal():
    got, urls = run_archive(OTHER_SPELLING_HOME, {ts("2026-01-01"): SAME, ts("2025-01-01"): "https://example.org/"})
    assert (got.status, got.error) == (0, "removed (now redirects to the home page, last seen 2024-03-01)")
    assert urls == [LIST_URL, capture_url(ts("2026-01-01")), capture_url(ts("2025-01-01"))]


@pytest.mark.parametrize("target, home", [("https://example.org/", True), ("https://example.org", True),
                                          ("https://example.org/?p=42", False), ("https://example.org/?", True),
                                          ("https://example.org/x", False)])
def test_a_home_page_has_an_empty_path_and_an_empty_query(target, home):
    assert pagelib._home_page(target) is home


def test_a_redirect_to_the_home_page_with_a_query_is_a_move_to_that_address():
    route = archive_route(cdx_file("cdx_moved.json"), (301, {"Location": "/web/20250802120000id_/https://example.org/?p=42"}, b""))
    got = route("https://example.org/old")
    assert got.error == "moved" and got.headers["location"] == "https://example.org/?p=42"


ROUND2_LISTS = [Q, Q3, Q3B, EVERYDAY, INTERLEAVED, ANSWER_IN_THE_RUN, ONLY_SAME_PAGE, ONLY_MOVES, TWO_SPELLINGS_SAME_PAGE,
                OTHER_SPELLING_HOME, THREE_SPELLINGS_SAME_PAGE, FOUR_SPELLINGS_SAME_PAGE, FIVE_SPELLINGS_SAME_PAGE]
MADE_LISTS = ["cdx_copy.json", "cdx_moved.json", "cdx_removed.json", "cdx_everyday_spellings.json", "cdx_http_redirects_to_https.json",
              "cdx_s1_moved_with_stale_http.json", "cdx_s2_removed_then_http_redirects.json"]


@pytest.mark.parametrize("rows", ROUND2_LISTS + [[tuple(r) for r in cdx_file(name)[1:]] for name in MADE_LISTS])
def test_the_state_of_every_list_is_the_same_in_thirty_random_orders(rows):
    rng, rows = random.Random(30), caps(*rows)
    want = repr(pagelib.archive_state(rows, TODAY))
    for _ in range(30):
        rng.shuffle(rows)
        assert repr(pagelib.archive_state(rows, TODAY)) == want


# ---- fix round 3: the newest capture of a run is read, a failed read is a failure, no capture address is asked twice

NEW = "https://example.org/new"
# A1: https answered in 2023; http redirected to the page itself in 2024, then to /new in 2026 (one run of 301s).
A1 = [(ts("2023-05-01"), A, "200", "C1", "text/html"), (ts("2024-02-01"), HTTP, "301", "R1", "text/html"),
      (ts("2024-09-01"), HTTP, "301", "R1", "text/html"), (ts("2026-09-01"), HTTP, "301", "M1", "text/html"),
      (ts("2026-10-01"), HTTP, "301", "M1", "text/html")]
A1_TARGETS = {ts("2023-05-01"): COPY, ts("2024-02-01"): SAME, ts("2024-09-01"): SAME, ts("2026-09-01"): NEW, ts("2026-10-01"): NEW}
A1B = A1 + [(ts("2025-03-01"), A, "200", "C2", "text/html")]
A1B_TARGETS = {**A1_TARGETS, ts("2025-03-01"): COPY}
# A1c: `/a` redirected to `/a/` in 2024, `/a/` answered in 2025, `/a` redirected to /new in 2026.
A1C = [(ts("2024-04-01"), A, "301", "R1", "text/html"), (ts("2025-04-01"), SLASH, "200", "C1", "text/html"),
       (ts("2026-04-01"), A, "301", "M1", "text/html")]
A1C_TARGETS = {ts("2024-04-01"): SLASH, ts("2025-04-01"): COPY, ts("2026-04-01"): NEW}
# A2: http redirected to /new in 2024, https answered in 2025, http redirects back to the page itself in 2026.
A2 = [(ts("2024-04-01"), HTTP, "301", "M1", "text/html"), (ts("2025-04-01"), A, "200", "C1", "text/html"),
      (ts("2026-04-01"), HTTP, "301", "R1", "text/html")]
A2_TARGETS = {ts("2024-04-01"): NEW, ts("2025-04-01"): COPY, ts("2026-04-01"): SAME}
# A9: two spellings redirect in the same second (one redirect chain crawled at once): one capture address, asked once.
A9 = [(ts("2024-04-01"), A, "200", "C1", "text/html"), ("20250101120000", WWW, "301", "R1", "text/html"),
      ("20250101120000", HTTPS_WWW, "301", "R2", "text/html")]
A9_TARGETS = {ts("2024-04-01"): COPY, "20250101120000": SAME}
# Five spellings behind an https copy, so a failed read can be the first, second, third or fourth redirect capture read.
FOUR_BEHIND_A_COPY = [(ts("2024-03-01"), A, "200", "C1", "text/html")] + FOUR_SPELLINGS_SAME_PAGE
FOUR_BEHIND_A_COPY_TARGETS = {ts("2024-03-01"): COPY, **{r[0]: SAME for r in FOUR_SPELLINGS_SAME_PAGE}}


def test_a1_the_newest_capture_of_the_run_is_read_and_the_move_dates_from_the_runs_start():
    s = state(A1)
    assert (s.kind, s.timestamp, s.since, s.last_seen) == ("moved", ts("2026-10-01"), "at least 2024-02-01", "2023-05-01")
    got, urls = run_archive(A1, A1_TARGETS)
    assert (got.status, got.error, got.raw) == (0, "moved", b"")
    assert got.headers == {"location": NEW, pagelib.MOVED_SINCE: "at least 2024-02-01"}
    assert urls == [LIST_URL, capture_url(ts("2026-10-01"))]


def test_a1b_a_newer_https_answer_inside_the_run_is_not_offered_over_the_move():
    got, urls = run_archive(A1B, A1B_TARGETS)
    assert got.error == "moved" and got.headers == {"location": NEW, pagelib.MOVED_SINCE: "at least 2024-02-01"}
    assert urls == [LIST_URL, capture_url(ts("2026-10-01"))]


def test_a1c_a_trailing_slash_spelling_that_answered_is_not_offered_over_the_newer_move():
    got, urls = run_archive(A1C, A1C_TARGETS)
    assert got.error == "moved" and got.headers == {"location": NEW, pagelib.MOVED_SINCE: "at least 2024-04-01"}
    assert urls == [LIST_URL, capture_url(ts("2026-04-01"))]


def test_a2_a_run_whose_newest_redirect_leads_back_to_the_page_gives_the_newer_copy():
    got, urls = run_archive(A2, A2_TARGETS)
    assert got.status == 200 and got.raw == ARTICLE and got.headers[pagelib.COPY_DATE] == "2025-04-01"
    assert urls == [LIST_URL, capture_url(ts("2026-04-01")), capture_url(ts("2025-04-01"))]


def test_a9_two_spellings_with_one_capture_address_are_read_once():
    got, urls = run_archive(A9, A9_TARGETS)
    assert got.status == 200 and got.headers[pagelib.COPY_DATE] == "2024-04-01"
    assert urls == [LIST_URL, capture_url("20250101120000"), capture_url(ts("2024-04-01"))]


def test_a9_without_a_copy_behind_it_is_no_copy_after_one_read():
    got, urls = run_archive(A9[1:], A9_TARGETS)
    assert (got.status, got.error) == (0, pagelib.SAME_PAGES)
    assert urls == [LIST_URL, capture_url("20250101120000")]


class FakeClock:
    """A fake monotonic clock: only `pagelib` sees it (threads keep the real one)."""

    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


@pytest.fixture
def fake_clock(monkeypatch):
    clk = FakeClock()
    monkeypatch.setattr(pagelib, "time", type("FakeTime", (), {"monotonic": staticmethod(clk)}))
    return clk


class Faulty(Captures):
    """`Captures` whose reply to the capture at `bad` is `fault(req)` instead: a reply, a raised error or a slow reply."""

    def __init__(self, listing, targets, bad, fault):
        super().__init__(listing, targets)
        self.bad, self.fault = bad, fault

    def __call__(self, req, timeout=0):
        if req.full_url == capture_url(self.bad):
            self.urls.append(req.full_url)
            return self.fault(req)
        return super().__call__(req, timeout)


def _raise(error):
    def fault(req): raise error
    return fault


def _answer(status, headers=None, body=b"stored text"):
    return lambda req: Resp(body, url=req.full_url, headers=headers or {"Content-Type": "text/html"}, status=status)


UNREADABLE = "archive: redirect capture not readable"
FAULTS = {"503": (_answer(503), UNREADABLE), "404": (_answer(404), UNREADABLE), "200": (_answer(200), UNREADABLE),
          "raised": (_raise(RuntimeError("stored text")), "network error: RuntimeError"),
          "socket timeout": (_raise(TimeoutError()), "timeout")}


@pytest.mark.parametrize("read", [1, 2, 3, 4])
@pytest.mark.parametrize("fault", sorted(FAULTS))
def test_a_failed_read_of_a_redirect_capture_is_a_failure_never_a_move(fault, read):
    reply, reason = FAULTS[fault]
    order = [r[0] for r in reversed(FOUR_SPELLINGS_SAME_PAGE)]  # the redirect captures in the order they are read
    op = Faulty(cdx(*FOUR_BEHIND_A_COPY), FOUR_BEHIND_A_COPY_TARGETS, order[read - 1], reply)
    got = pagelib.archive(A, opener=op, clock=clock)
    assert (got.status, got.error, got.raw, got.headers) == (0, reason, b"", {})
    assert op.urls == [LIST_URL] + [capture_url(t) for t in order[:read]]


def test_the_everyday_list_with_a_failing_redirect_capture_is_not_moved():
    op = Faulty(cdx(*EVERYDAY), {ts("2024-03-01"): COPY}, ts("2026-11-30"), _answer(503))
    got = pagelib.archive(A, opener=op, clock=clock)
    assert (got.status, got.error) == (0, UNREADABLE) and op.urls == [LIST_URL, capture_url(ts("2026-11-30"))]


def test_a_redirect_reply_that_names_no_target_is_still_a_move_without_one():
    op = Faulty(cdx(*EVERYDAY), {ts("2024-03-01"): COPY}, ts("2026-11-30"), _answer(301, {"Content-Type": "text/html"}, b""))
    got = pagelib.archive(A, opener=op, clock=clock)
    assert (got.status, got.error, got.headers) == (0, "moved", {pagelib.MOVED_SINCE: "at least 2025-01-10"})


@pytest.mark.parametrize("read", [1, 2, 3, 4])
def test_a_redirect_capture_slower_than_its_own_limit_is_a_timeout_never_a_move(fake_clock, read):
    def slow(req):
        fake_clock.now += pagelib._DIRECT_TIMEOUT + 1
        return Resp(b"", url=req.full_url, headers={"Location": f"/web/x/{A}"}, status=301)
    order = [r[0] for r in reversed(FOUR_SPELLINGS_SAME_PAGE)]
    op = Faulty(cdx(*FOUR_BEHIND_A_COPY), FOUR_BEHIND_A_COPY_TARGETS, order[read - 1], slow)
    got = pagelib.archive(A, opener=op, clock=clock)
    assert (got.status, got.error, got.headers) == (0, "timeout", {})
    assert op.urls == [LIST_URL] + [capture_url(t) for t in order[:read]]


@pytest.mark.parametrize("read", [1, 2, 3, 4])
def test_the_routes_time_running_out_during_a_redirect_read_is_a_timeout_never_a_move(fake_clock, read):
    order = [r[0] for r in reversed(FOUR_SPELLINGS_SAME_PAGE)]

    class Spending(Captures):
        """Every capture read takes 40 s of the fake clock: the route's 100 s run out during the `read`-th one."""

        def __call__(self, req, timeout=0):
            if len(self.urls) >= 1:
                fake_clock.now += 40 if len(self.urls) < read else 61
            return super().__call__(req, timeout)

    op = Spending(cdx(*FOUR_BEHIND_A_COPY), FOUR_BEHIND_A_COPY_TARGETS)
    got = pagelib.archive(A, opener=op, timeout=40 * (read - 1) + 30, clock=clock)
    assert (got.status, got.error, got.headers) == (0, "timeout", {})
    assert op.urls == [LIST_URL] + [capture_url(t) for t in order[:read]]


def test_a_slow_redirect_capture_on_the_everyday_list_is_a_timeout(fake_clock):
    def slow(req):
        fake_clock.now += pagelib._DIRECT_TIMEOUT + 1
        return Resp(b"", url=req.full_url, headers={"Location": f"/web/{ts('2026-11-30')}id_/{A}"}, status=301)
    op = Faulty(cdx(*EVERYDAY), {ts("2024-03-01"): COPY}, ts("2026-11-30"), slow)
    got = pagelib.archive(A, opener=op, clock=clock)
    assert (got.status, got.error) == (0, "timeout") and op.urls == [LIST_URL, capture_url(ts("2026-11-30"))]


ROUND3_LISTS = {"A1": (A1, A1_TARGETS), "A1b": (A1B, A1B_TARGETS), "A1c": (A1C, A1C_TARGETS), "A2": (A2, A2_TARGETS),
                "A9": (A9, A9_TARGETS), "A9 alone": (A9[1:], A9_TARGETS), "four behind a copy": (FOUR_BEHIND_A_COPY, FOUR_BEHIND_A_COPY_TARGETS)}
# The round-2 lists with the archives their route tests use: their request sequences must not depend on row order either.
ROUND2_ROUTE_LISTS = {
    "Q": (Q, Q_TARGETS), "Q3": (Q3, Q3_TARGETS), "Q3b": (Q3B, Q3_TARGETS),
    "everyday": (EVERYDAY, {**{r[0]: SAME for r in EVERYDAY[1:]}, ts("2024-03-01"): COPY}),
    "interleaved": (INTERLEAVED, {ts("2026-11-04"): COPY}),
    "answer in the run": (ANSWER_IN_THE_RUN, {ts("2025-08-02"): "https://example.org/b", ts("2026-09-10"): "https://example.org/b",
                                              ts("2025-10-01"): COPY}),
    "only same page": (ONLY_SAME_PAGE, {r[0]: SAME for r in ONLY_SAME_PAGE}),
    "only moves": (ONLY_MOVES, {r[0]: "https://example.org/b" for r in ONLY_MOVES}),
    "two spellings": (TWO_SPELLINGS_SAME_PAGE, {**{r[0]: SAME for r in TWO_SPELLINGS_SAME_PAGE[1:]}, ts("2024-03-01"): COPY}),
    "three spellings": (THREE_SPELLINGS_SAME_PAGE, THREE_SPELLINGS_SAME_PAGE_TARGETS),
    "last spelling moved": (LAST_SPELLING_MOVED, {**THREE_SPELLINGS_SAME_PAGE_TARGETS, ts("2026-01-01"): "https://example.org/new-place"}),
    "four spellings": (FOUR_SPELLINGS_SAME_PAGE, {r[0]: SAME for r in FOUR_SPELLINGS_SAME_PAGE}),
    "five spellings": (FIVE_SPELLINGS_SAME_PAGE, {**{r[0]: SAME for r in FIVE_SPELLINGS_SAME_PAGE[1:]}, ts("2024-03-01"): COPY}),
    "other spelling home": (OTHER_SPELLING_HOME, {ts("2026-01-01"): SAME, ts("2025-01-01"): "https://example.org/"}),
}
ROUTE_LISTS = {**ROUND2_ROUTE_LISTS, **ROUND3_LISTS}


@pytest.mark.parametrize("name", sorted(ROUTE_LISTS))
def test_the_state_and_the_requests_of_every_list_are_the_same_in_thirty_random_orders(name):
    rows, targets = ROUTE_LISTS[name]
    rng, rows = random.Random(30), list(rows)
    want_state = repr(state(rows))
    got, urls = run_archive(rows, targets)
    want = (got.status, got.error, got.headers, got.raw, urls[1:])
    for _ in range(30):
        rng.shuffle(rows)
        assert repr(state(rows)) == want_state
        got, urls = run_archive(rows, targets)
        assert (got.status, got.error, got.headers, got.raw, urls[1:]) == want
