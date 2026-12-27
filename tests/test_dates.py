"""The page's own date: when a page says it was published or last changed, with the kind and where that came from.

A wrong date is worse than no date, so the checks below are as much about what is NOT taken (a crawl time, a relative time,
a date in the future, a date in the prose, an ambiguous numeric date) as about what is. Saved pages are the truth for the
dates they state; hand-made pages are inline strings of made-up text."""
from __future__ import annotations

import copy
import subprocess
import time

import pytest

import pagedates
import pagelib
from conftest import page

FETCHED = "2026-12-02"


def dates_of(name, ctype="text/html", fetched_day=FETCHED):
    f = pagelib.Fetched("https://example.org/" + name, 200, {"content-type": ctype}, page(name).read_bytes(), "direct")
    return pagedates.page_dates(f, pagelib.html_to_text(pagelib.body_text(f)), fetched_day)


def html_dates(html, url="https://example.org/page", fetched_day=FETCHED, route="direct"):
    """Dates of a hand-made HTML page (made-up text)."""
    f = pagelib.Fetched(url, 200, {"content-type": "text/html; charset=utf-8"}, html.encode("utf-8"), route)
    return pagedates.page_dates(f, pagelib.html_to_text(pagelib.body_text(f)), fetched_day)


def article(body, head="", lang="en"):
    """A made-up article page: a menu, a title, `body` and a footer."""
    menu = "".join(f"<li><a href='/s{i}'>Section {i}</a></li>" for i in range(8))
    prose = "<p>" + "The committee met to discuss the plan in detail. " * 12 + "</p>"
    return (f"<!doctype html><html lang='{lang}'><head><title>Plan</title>{head}</head><body><nav><ul>{menu}</ul></nav>"
            f"<main><h1>The plan</h1>{body}{prose}{prose}</main><footer><p>Contact the office.</p></footer></body></html>")


def pairs(dates):
    return [(d.day, d.kind) for d in dates]


# ---- The brief's checks on saved pages


def test_meta_time_beats_a_relative_visible_time():
    """The page shows only "vandaag, 07:44". The brief expected the meta tag first, but the saved page also holds JSON-LD
    datePublished with the same timestamp, and JSON-LD is first in the order of trust: so JSON-LD leads, and the meta
    published_time gives the same day right behind it."""
    dates = dates_of("nos_article.html")
    d = dates[0]
    assert (d.day, d.kind, d.source) == ("2026-12-02", "published", "JSON-LD datePublished")
    assert ("2026-12-02", "published", "meta og:article:published_time") in [(x.day, x.kind, x.source) for x in dates]
    assert all(x.day == "2026-12-02" for x in dates)


def triples(dates):
    return [(d.day, d.kind, d.source) for d in dates]


@pytest.mark.parametrize("name,expected", [
    ("govuk_rates.html", [("2025-01-31", "published", "JSON-LD datePublished"), ("2026-03-01", "updated", "JSON-LD dateModified"),
                          ("2025-01-31", "published", 'visible line "Published"'), ("2026-03-01", "updated", 'visible line "Last updated"'),
                          ("2025-01-31", "published", "<time datetime>")]),
    ("wiki_gdp.html", [("2003-11-27", "published", "JSON-LD datePublished"), ("2026-11-26", "updated", "JSON-LD dateModified"),
                       ("2026-11-26", "revision", 'visible line "This page was last edited on"')]),
    ("py_stdtypes.html", [("2026-12-01", "updated", 'visible line "Last updated on"')]),
    ("ms_graph.html", [("2026-02-06", "updated", 'visible line "Last updated on"')]),
    ("irs_fx.html", [("2026-09-17", "updated", 'visible line "Page Last Reviewed or Updated"')]),
])
def test_visible_date_lines_are_found(name, expected):
    """Exact lists. On govuk_rates the change history holds seven bare <time> elements; the one that agrees with the
    JSON-LD publication day corroborates it at the end of the list, the others say nothing."""
    assert triples(dates_of(name)) == expected


@pytest.mark.parametrize("name", ["py_stdtypes.html", "govuk_rates.html", "wiki_gdp.html", "kpmg_tr.html"])
def test_the_fetch_day_is_not_a_date_of_a_page_that_states_another(name):
    assert FETCHED not in [d.day for d in dates_of(name)]


def test_two_labels_on_one_line_and_the_last_modified_date_label():
    """douane_nl shows "Publicatiedatum 26-06-2025 | Laatste update 19-11-2026 | ..." near the top; the archive copy of bls_cpi
    ends with "Last Modified Date: November 13, 2026"."""
    assert triples(dates_of("douane_nl.html")) == [("2026-11-19", "updated", "meta article:modified_time"),
                                                   ("2025-06-26", "published", 'visible line "Publicatiedatum"'),
                                                   ("2026-11-19", "updated", 'visible line "Laatste update"')]
    assert triples(dates_of("bls_cpi.archive.html")) == [("2026-11-13", "updated", 'visible line "Last modified date"')]


def test_a_service_date_equal_to_the_fetch_day_is_a_crawl_time():
    f = pagelib.Fetched("https://example.org/x", 200, {"content-type": "text/plain"},
                        b"Title: X\nPublished Time: 2026-12-02T03:10:00Z\n\nMarkdown Content:\n" + b"word " * 100, "jina")
    conv = pagelib.Converted(f.raw.decode(), "", "X", [])
    assert pagedates.page_dates(f, conv, "2026-12-02") == []
    assert pagedates.published_line([]) == "not stated on the page"


def test_published_line_shows_the_update_too():
    line = pagedates.published_line([pagedates.PageDate("2025-01-14", "published", "meta ms.date"),
                                     pagedates.PageDate("2026-02-06", "updated", 'visible line "Last updated on"')])
    assert line == '2025-01-14 (published; from meta ms.date); updated 2026-02-06 (from visible line "Last updated on")'


# ---- Crawl times, relative times and the future


def test_a_service_date_that_differs_from_the_fetch_day_is_kept():
    f = pagelib.Fetched("https://example.org/x", 200, {"content-type": "text/plain"},
                        b"Title: X\nPublished Time: 2026-11-30T23:30:00+01:00\n\nMarkdown Content:\n" + b"word " * 100, "jina")
    dates = pagedates.page_dates(f, pagelib.Converted(f.raw.decode(), "", "X", []), FETCHED)
    # Changed in the final fix round (review I4): a service's header date is never printed as published.
    assert pairs(dates) == [("2026-11-30", pagedates.SERVICE_KIND)] and dates[0].source == 'service header "Published Time"'


def test_a_published_header_line_on_a_direct_page_is_not_a_service_header():
    """Only a service's reply has a service header; on the site's own bytes the same shape is page text."""
    f = pagelib.Fetched("https://example.org/x", 200, {"content-type": "text/plain"},
                        b"Published Time: 2026-11-30\n\n" + b"word " * 100, "direct")
    assert all("service header" not in d.source for d in pagedates.page_dates(f, pagelib.Converted(f.raw.decode(), "", "", []), FETCHED))


def test_the_http_date_header_is_never_a_date():
    f = pagelib.Fetched("https://example.org/x", 200, {"content-type": "text/html", "date": "Wed, 02 Dec 2026 08:00:00 GMT",
                                                      "last-modified": "Mon, 30 Nov 2026 08:00:00 GMT"},
                        article("<p>No date here.</p>").encode(), "direct")
    assert pagedates.page_dates(f, pagelib.html_to_text(pagelib.body_text(f)), FETCHED) == []


@pytest.mark.parametrize("line", ["Updated 3 hours ago", "Bijgewerkt op gisteren", "Güncelleme: dün", "Published: today",
                                  "Today is 2 December 2026", "© 2026 Example Office"])
def test_relative_times_and_todays_date_are_not_dates(line):
    assert html_dates(article(f"<p>{line}</p>")) == []


def test_a_date_in_the_future_is_dropped():
    html = article("<p>Last updated: 3 December 2026</p>", head="<meta property='article:published_time' content='2027-01-01T10:00:00Z'>")
    assert html_dates(html) == []


def test_an_update_before_the_publication_in_one_source_drops_the_publication():
    """One source whose dateModified is earlier than its datePublished has a build stamp as datePublished: the update
    stays, the publication date goes (and the same day from the meta tags goes with it)."""
    ld = '{"@type": "TechArticle", "datePublished": "2026-12-02T00:27:41.238Z", "dateModified": "2026-10-26T15:10:11Z"}'
    head = (f"<script type='application/ld+json'>{ld}</script><meta name='datePublished' content='2026-12-02T00:27:41.238Z'>"
            "<meta name='dateModified' content='2026-10-26T15:10:11Z'>")
    dates = html_dates(article("", head=head))
    assert triples(dates) == [("2026-10-26", "updated", "JSON-LD dateModified"), ("2026-10-26", "updated", "meta datemodified")]
    assert pagedates.published_line(dates) == "2026-10-26 (updated; from JSON-LD dateModified)"


@pytest.mark.parametrize("name,line", [
    ("ping_limits.html", "2026-10-26 (updated; from JSON-LD dateModified)"),         # datePublished 2026-12-02T00:27 = fetch day
    ("ping_rates.html", "2026-08-11 (updated; from JSON-LD dateModified)"),          # datePublished 2026-11-30T16:41
    ("ping_limits.archive.html", "2026-06-03 (updated; from JSON-LD dateModified)"),  # datePublished 2026-08-19
])
def test_saved_pages_with_a_build_stamp_as_publication_date(name, line):
    assert pagedates.published_line(dates_of(name)) == line


def test_an_update_before_the_publication_from_another_source_is_dropped():
    head = ("<script type='application/ld+json'>{\"@type\": \"Article\", \"datePublished\": \"2026-11-01\"}</script>"
            "<meta property='article:modified_time' content='2026-10-01'>")
    assert pairs(html_dates(article("", head=head))) == [("2026-11-01", "published")]


# ---- Taking the day as stated


def test_a_timestamp_keeps_the_pages_own_day():
    head = ("<meta property='article:published_time' content='2026-11-30T23:30:00+01:00'>"
            "<meta property='article:modified_time' content='2026-12-01T00:30:00-05:00'>")
    assert pairs(html_dates(article("", head=head))) == [("2026-11-30", "published"), ("2026-12-01", "updated")]


def test_a_zulu_timestamp_keeps_its_own_day():
    assert pairs(html_dates(article("", head="<meta name='dcterms.modified' content='2026-11-30T23:59:59Z'>"))) == [("2026-11-30", "updated")]


@pytest.mark.parametrize("lang,line,day", [
    ("nl", "Bijgewerkt op 03/04/2026", "2026-04-03"),
    ("en-GB", "Last updated: 03/04/2026", "2026-04-03"),
    ("en-US", "Last updated: 03/04/2026", "2026-03-04"),
    ("en", "Laatst gewijzigd: 03-04-2026", "2026-04-03"),       # a Dutch label: day first
    ("en", "Last updated: 13/04/2026", "2026-04-13"),           # 13 cannot be a month
    ("en", "Last updated: 04/13/2026", "2026-04-13"),
    ("tr", "Güncelleme Tarihi: 03.04.2026", "2026-04-03"),
    ("en", "Updated on Dec 01, 2026", "2026-12-01"),
    ("en", "Last updated 17-Sep-2026", "2026-09-17"),
    ("nl", "Laatste update: 1 mrt. 2026", "2026-03-01"),
    ("nl", "Gepubliceerd op 12 augustus 2026", "2026-08-12"),
    ("tr", "Yayınlanma Tarihi: 2 EYLÜL 2026", "2026-09-02"),
    ("tr", "Güncelleme: 14 Mayıs 2026", "2026-05-14"),
    ("en", "Last updated: 2026-06-30", "2026-06-30"),
])
def test_visible_date_forms(lang, line, day):
    kind = "published" if line.startswith(("Gepubliceerd", "Yayınlanma")) else "updated"
    assert pairs(html_dates(article(f"<p>{line}</p>", lang=lang))) == [(day, kind)]


@pytest.mark.parametrize("lang,line", [("en", "Last updated: 03/04/2026"), ("", "Last updated: 03/04/2026"),
                                       ("en", "Last updated: 03/04/26"), ("nl", "Bijgewerkt op 3 april '26"),
                                       ("en", "Last updated: 31/02/2026")])
def test_ambiguous_short_or_impossible_dates_are_skipped(lang, line):
    assert html_dates(article(f"<p>{line}</p>", lang=lang)) == []


def test_a_label_on_its_own_line_takes_the_date_on_the_next():
    body = "<dl><dt>Published:</dt><dd>31 January 2025</dd><dt>Last updated:</dt><dd>1 March 2026 - See all updates</dd></dl>"
    dates = html_dates(article(body))
    assert pairs(dates) == [("2025-01-31", "published"), ("2026-03-01", "updated")]
    assert pagedates.published_line(dates) == ('2025-01-31 (published; from visible line "Published"); '
                                               'updated 2026-03-01 (from visible line "Last updated")')


def test_labels_in_table_cells():
    body = "<table><tr><td>Published</td><td>4 May 2026</td><td>Updated</td><td>6 May 2026</td></tr></table>"
    assert pairs(html_dates(article(body))) == [("2026-05-04", "published"), ("2026-05-06", "updated")]


def test_a_date_in_the_middle_of_the_prose_is_not_the_pages_date():
    prose = "".join(f"<p>Paragraph {i} about the rules that apply to the plan and to the office.</p>" for i in range(60))
    middle = "<p>Last updated: 1 March 2020</p><p>The rule was last updated on 4 May 2019 by the board.</p>"
    assert html_dates(article(prose + middle + prose)) == []


def test_a_label_inside_a_sentence_is_not_a_date_line():
    assert html_dates(article("<p>The rule was last updated on 4 May 2019 by the board.</p>")) == []


def test_visible_lines_of_the_same_kind_that_disagree_are_dropped():
    """A listing page with many items, each with its own date: none of them is the page's."""
    items = "".join(f"<p>Published: {d} March 2026</p>" for d in (3, 5, 9))
    assert html_dates(article(items)) == []


def test_a_date_line_at_the_bottom_counts():
    prose = "".join(f"<p>Paragraph {i} about the rules that apply to the plan and to the office.</p>" for i in range(60))
    dates = html_dates(article(prose + "<p>This page was last edited on 26 November 2026, at 02:21 (UTC).</p>"))
    assert [(d.day, d.kind, d.source) for d in dates] == [("2026-11-26", "revision", 'visible line "This page was last edited on"')]


# ---- JSON-LD, meta tags and <time>


def test_json_ld_in_a_graph_prefers_the_article_over_the_web_page():
    ld = ('{"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "datePublished": "2026-01-01"},'
          ' {"@type": ["NewsArticle"], "datePublished": "2026-02-02T08:00:00+02:00", "author": {"@type": "Person", "name": "A"}},'
          ' {"@type": "Organization", "foundingDate": "1990-01-01"}]}')
    dates = html_dates(article("", head=f"<script type='application/ld+json'>{ld}</script>"))
    assert [(d.day, d.kind, d.source) for d in dates] == [("2026-02-02", "published", "JSON-LD datePublished")]


def test_json_ld_nested_objects_count_and_an_invalid_block_is_skipped():
    bad = "{\"@type\": \"Article\", \"datePublished\": \"2026-03-03\""
    good = '[{"@type": "Thing", "mainEntity": {"@type": "BlogPosting", "dateModified": "2026-04-04"}}]'
    html = article("", head=f"<script type='application/ld+json'>{bad}</script><script type='application/ld+json'>{good}</script>")
    assert pairs(html_dates(html)) == [("2026-04-04", "updated")]


def test_json_ld_article_values_that_disagree_give_no_date():
    ld = '[{"@type": "Article", "datePublished": "2026-03-03"}, {"@type": "Article", "datePublished": "2026-04-04"}]'
    assert html_dates(article("", head=f"<script type='application/ld+json'>{ld}</script>")) == []


def test_json_ld_with_wrong_types_never_raises():
    ld = '{"@type": 5, "datePublished": ["2026-03-03"], "dateModified": {"x": 1}, "@graph": "none"}'
    assert html_dates(article("", head=f"<script type='application/ld+json'>{ld}</script>")) == []


def test_time_elements_by_their_role():
    body = "<p>By A. Writer, <time itemprop='datePublished' datetime='2026-10-10'>10 Oct</time></p>"
    dates = html_dates(article(body))
    assert [(d.day, d.kind, d.source) for d in dates] == [("2026-10-10", "published", "<time datetime>")]


def test_bare_time_elements_alone_give_no_date():
    """A bare <time> is only a hint: alone it gives nothing, wherever it sits."""
    one = html_dates(article("<p><time datetime='2026-10-10T09:00'>October 10</time></p>"))
    assert one == []
    many = "".join(f"<p><time datetime='2026-10-{d:02d}'>x</time></p>" for d in (10, 11, 12))
    assert html_dates(article(many)) == []


def test_meta_keys_in_their_order():
    head = ("<meta name='date' content='2026-01-01'><meta property='article:published_time' content='2026-02-02'>"
            "<meta itemprop='dateModified' content='2026-03-03'>")
    dates = html_dates(article("", head=head))
    assert [(d.day, d.kind, d.source) for d in dates] == [("2026-02-02", "published", "meta article:published_time"),
                                                         ("2026-03-03", "updated", "meta datemodified")]


# ---- The URL path and PDFs


def test_a_date_in_the_url_is_used_only_when_nothing_else_exists():
    url = "https://example.org/news/2026/11/30/plan"
    assert [(d.day, d.kind, d.source) for d in html_dates(article(""), url=url)] == [("2026-11-30", "published", "URL")]
    with_line = html_dates(article("<p>Last updated: 1 December 2026</p>"), url=url)
    assert pairs(with_line) == [("2026-12-01", "updated")]


@pytest.mark.parametrize("url", ["https://example.org/2026/13/30/x", "https://example.org/1700/11/30/x", "https://example.org/2026/02/30/x",
                                 "https://example.org/2027/01/01/x", "https://example.org/v2/2026/11/x",
                                 "https://example.org/BW0001/2026-01-01", "https://example.org/archive/2026/11/30/"])
def test_an_implausible_url_date_is_skipped(url):
    assert html_dates(article(""), url=url) == []


class FakeRun:
    def __init__(self, stdout=b"", exc=None):
        self.stdout, self.exc, self.calls = stdout, exc, []

    def __call__(self, args, **kw):
        self.calls.append((args, kw))
        if self.exc:
            raise self.exc
        return subprocess.CompletedProcess(args, 0, self.stdout, b"")


PDF = b"%PDF-1.7\n" + b"x" * 200


def pdf_dates(run, text="", fetched_day=FETCHED, url="https://example.org/doc.pdf"):
    f = pagelib.Fetched(url, 200, {"content-type": "application/pdf"}, PDF, "direct")
    return pagedates.page_dates(f, pagelib.Converted(text, text, "", []), fetched_day, run=run)


def test_pdf_metadata_dates():
    run = FakeRun(b"Title: x\nCreationDate:    D:20231114122007-05'00'\nModDate:         D:20241209131502Z\n")
    dates = pdf_dates(run)
    assert [(d.day, d.kind, d.source) for d in dates] == [("2023-11-14", "published", "PDF metadata (creation date)"),
                                                         ("2024-12-09", "updated", "PDF metadata (modification date)")]
    args, kw = run.calls[0]
    assert isinstance(args, list) and args[0] == "pdfinfo" and "-rawdates" in args and kw.get("timeout") and not kw.get("shell")


def test_a_visible_line_in_a_pdf_beats_its_creation_date():
    run = FakeRun(b"CreationDate: D:20231114122007Z\n")
    text = "Rev. Proc. 2024-01\n\nPublished: 20 November 2023\n" + "words of the rule\n" * 50
    assert [d.source for d in pdf_dates(run, text)][:2] == ['visible line "Published"', "PDF metadata (creation date)"]


@pytest.mark.parametrize("exc", [FileNotFoundError("pdfinfo"), subprocess.TimeoutExpired("pdfinfo", 10), OSError("broken")])
def test_a_missing_or_stuck_pdfinfo_gives_no_date_and_no_exception(exc):
    assert pdf_dates(FakeRun(exc=exc)) == []


def test_saved_pdfs_through_a_fake_pdfinfo():
    """The real program's output for irs_taxtable.pdf (pdfinfo -rawdates, measured 2026-12-02)."""
    run = FakeRun(b"CreationDate:    D:20250917135235-04'00'\nModDate:         D:20260115074141Z\n")
    f = pagelib.Fetched("https://example.org/t.pdf", 200, {"content-type": "application/pdf"}, page("irs_taxtable.pdf").read_bytes(), "direct")
    dates = pagedates.page_dates(f, pagelib.Converted("", "", "", []), FETCHED, run=run)
    assert pagedates.published_line(dates) == ("2025-09-17 (published; from PDF metadata (creation date)); "
                                                "updated 2026-01-15 (from PDF metadata (modification date))")


# ---- published_line and robustness


def test_published_line_without_a_published_date_shows_the_update():
    assert pagedates.published_line([pagedates.PageDate("2026-02-06", "updated", 'visible line "Last updated on"')]) == \
        '2026-02-06 (updated; from visible line "Last updated on")'


def test_published_line_leaves_out_an_update_that_is_not_later():
    dates = [pagedates.PageDate("2026-02-06", "published", "JSON-LD datePublished"),
             pagedates.PageDate("2026-02-06", "updated", "JSON-LD dateModified")]
    assert pagedates.published_line(dates) == "2026-02-06 (published; from JSON-LD datePublished)"


@pytest.mark.parametrize("dates", [None, "x", [None, 3], [pagedates.PageDate("", "", "")]])
def test_published_line_never_raises(dates):
    assert pagedates.published_line(dates) == "not stated on the page"


@pytest.mark.parametrize("raw,conv", [
    (b"", pagelib.Converted("", "")),
    (b"\x00\xff\xfe" * 1000, pagelib.Converted("", "")),
    (b"<html><head><meta property='article:published_time'", pagelib.Converted("", "")),
    (b"<html><script type='application/ld+json'>" + b"[" * 100_000, pagelib.Converted("", "")),
    (b"<html><body>Last updated: 1 March 2026</body></html>", pagelib.Converted(None, 5, None, None)),
    (b"<html><body>x</body></html>", None),
])
def test_page_dates_never_raises(raw, conv):
    f = pagelib.Fetched("https://example.org/a", 200, {"content-type": "text/html"}, raw, "direct")
    assert isinstance(pagedates.page_dates(f, conv, FETCHED), list)
    assert isinstance(pagedates.page_dates(None, conv, None), list)


def test_a_bad_fetch_day_never_raises():
    assert isinstance(html_dates(article("<p>Last updated: 1 March 2026</p>"), fetched_day="not a day"), list)


@pytest.mark.parametrize("bad", [
    "<meta " * 20_000,
    "<time datetime='" + "1" * 100_000,
    "Last updated: " + "1 " * 50_000,
    "Last updated " + "-" * 100_000,
    "Published: 1" + " " * 100_000 + "x",
    "<script type='application/ld+json'>" + '{"a":' * 30_000,
    "<!--" + "-" * 100_000,
    "<a " + "b='c' " * 20_000,
    "<div itemscope itemtype='https://schema.org/Review'>" * 20_000 + "</div>" * 20_000,
    "<div itemscope itemtype='https://schema.org/Article'>" * 90 + "</div>" * 100_000,
])
def test_long_adversarial_input_stays_fast(bad):
    start = time.monotonic()
    html_dates("<html><body>" + bad + "</body></html>", url="https://example.org/" + "2026/" * 10_000)
    pagedates.page_dates(pagelib.Fetched("https://example.org/x", 200, {"content-type": "text/plain"}, bad.encode(), "jina"),
                         pagelib.Converted(bad, bad), FETCHED)
    assert time.monotonic() - start < 3


# ---- Fix round 1: build stamps, replies, child objects, placeholders, weak hints


@pytest.mark.parametrize("n", ["", ".page2", ".page3", ".page4", ".page5", ".page6", ".page7", ".page8"])
def test_forum_pages_give_the_topic_start_not_a_reply(n):
    """Each saved forum page carries article:published_time = the first post on that page and itemprop datePublished = the
    topic start; itemprop dateModified repeats once per post with different days, so it gives no date."""
    dates = dates_of(f"discourse_pep751{n}.html")
    assert triples(dates) == [("2025-01-16", "published", "meta datepublished")]
    assert pagedates.published_line(dates) == "2025-01-16 (published; from meta datepublished)"


def test_meta_keys_that_disagree_give_no_date():
    head = ("<meta property='article:published_time' content='2026-01-20'><meta property='og:published_time' content='2026-01-16'>"
            "<meta name='dcterms.modified' content='2026-02-01'><meta property='article:modified_time' content='2026-02-03'>")
    assert html_dates(article("", head=head)) == []


def test_itemprop_date_published_beats_the_article_key():
    head = "<meta property='article:published_time' content='2026-01-20'><meta itemprop='datePublished' content='2026-01-16'>"
    assert triples(html_dates(article("", head=head))) == [("2026-01-16", "published", "meta datepublished")]


@pytest.mark.parametrize("ld", [
    '{"@type": "Product", "review": [{"@type": "Review", "datePublished": "2026-11-01"}]}',
    '{"@type": "Product", "review": [{"@type": "Review", "datePublished": "2026-11-01"}, {"@type": "Review", "datePublished": "2026-10-01"}]}',
    '{"@type": "QAPage", "mainEntity": {"@type": "Question", "dateCreated": "2026-01-01",'
    ' "acceptedAnswer": {"@type": "Answer", "datePublished": "2026-11-01"}}}',
    '{"@type": "Event", "startDate": "2026-11-01", "datePublished": "2026-10-01"}',
    '{"@type": "Organization", "datePublished": "2026-10-01"}',
    '{"@type": "WebPage", "mainEntity": {"@type": "Comment", "datePublished": "2026-10-01"}}',
    '{"@type": "Product", "offers": {"@type": "Offer", "priceValidUntil": "2026-12-31"}, "releaseDate": "2025-01-01"}',
])
def test_json_ld_dates_of_child_objects_are_not_the_pages(ld):
    assert html_dates(article("", head=f"<script type='application/ld+json'>{ld}</script>")) == []


def test_json_ld_a_posting_keeps_its_date_and_not_its_comments():
    ld = ('{"@type": "DiscussionForumPosting", "datePublished": "2026-01-01",'
          ' "comment": [{"@type": "Comment", "datePublished": "2026-11-01"}]}')
    assert triples(html_dates(article("", head=f"<script type='application/ld+json'>{ld}</script>"))) == [
        ("2026-01-01", "published", "JSON-LD datePublished")]


def test_json_ld_main_entity_of_page_and_page_family_types():
    ld = '{"@type": "Thing", "mainEntityOfPage": {"@type": "CollectionPage", "datePublished": "2026-03-03"}}'
    assert pairs(html_dates(article("", head=f"<script type='application/ld+json'>{ld}</script>"))) == [("2026-03-03", "published")]


@pytest.mark.parametrize("name,expected", [("gh_issue.html", "2026-10-01"), ("gh_issue_big.html", "2026-01-09")])
def test_saved_issue_pages_keep_their_posting_date(name, expected):
    assert triples(dates_of(name)) == [(expected, "published", "JSON-LD datePublished")]


@pytest.mark.parametrize("head,body", [
    ("<meta property='article:published_time' content='1970-01-01T00:00:00Z'>", ""),
    ("<meta property='article:published_time' content='1900-01-01'>", ""),
    ("<script type='application/ld+json'>{\"@type\": \"Article\", \"datePublished\": \"1970-01-01\"}</script>", ""),
    ("", "<p><time datetime='1970-01-01'>1 January 1970</time></p>"),
    ("", "<p>Last updated: 1 January 1985</p>"),
])
def test_placeholder_years_are_dropped(head, body):
    assert html_dates(article(body, head=head)) == []


def test_pdf_metadata_before_pdf_existed_is_dropped():
    assert pdf_dates(FakeRun(b"CreationDate: D:19920101000000Z\nModDate: D:19930105000000Z\n")) == [
        pagedates.PageDate("1993-01-05", "updated", "PDF metadata (modification date)")]


def article_with_tail(body, tail):
    """`article` with `tail` after a long run of prose, so `tail` sits at the bottom of the main text."""
    prose = "".join(f"<p>Paragraph {i} about the rules that apply to the plan and to the office.</p>" for i in range(60))
    return article(body + prose + tail)


def test_a_bare_time_away_from_the_top_only_corroborates():
    aside = "<aside><time datetime='2026-11-20'>Event</time></aside>"
    assert html_dates(article_with_tail("<p>x</p>", aside)) == []
    head = "<meta property='article:published_time' content='2026-11-20T10:00:00Z'>"
    assert triples(html_dates(article_with_tail("<p>x</p>", aside).replace("</head>", head + "</head>"))) == [
        ("2026-11-20", "published", "meta article:published_time"), ("2026-11-20", "published", "<time datetime>")]


def test_a_single_bare_time_after_the_article_on_a_short_page_is_only_a_hint():
    """The reviewer's shape: the page is short enough to be all "top" for date lines, but the <time> sits in an aside after
    two paragraphs, far from the title."""
    prose = "<p>" + "The committee met to discuss the plan in detail. " * 12 + "</p>"
    assert html_dates(article(prose + prose + "<aside><time datetime='2026-11-20'>Event</time></aside>")) == []


def test_bare_times_that_disagree_anywhere_give_no_date_even_by_the_title():
    body = "<p><time datetime='2026-10-10'>October 10</time></p>"
    tail = "<p><time datetime='2026-09-01'>1 September</time></p>"
    assert html_dates(article_with_tail(body, tail)) == []


def test_a_publication_label_at_the_bottom_is_a_reply_not_the_page():
    assert html_dates(article_with_tail("<p>Thread start</p>", "<p>Posted on 20 November 2026 by bob</p>")) == []
    both = html_dates(article_with_tail("<p>Posted on 1 March 2026 by alice</p>", "<p>Posted on 20 November 2026 by bob</p>"))
    assert triples(both) == [("2026-03-01", "published", 'visible line "Posted on"')]
    assert triples(html_dates(article_with_tail("", "<p>Last updated: 20 November 2026</p>"))) == [
        ("2026-11-20", "updated", 'visible line "Last updated"')]


@pytest.mark.parametrize("line", ["Updated 3 November 2026 vote results are in", "Published 1 March 2026 rules for the office",
                                  "Laatst gewijzigd 3 november 2026 is de regel veranderd"])
def test_a_label_followed_by_an_event_date_in_prose_is_not_a_date_line(line):
    assert html_dates(article(f"<p>{line}</p>")) == []


@pytest.mark.parametrize("line,day", [
    ("Updated: 2 November 2026 08:12", "2026-11-02"),
    ("Updated 2 November 2026, at 08:12 (UTC).", "2026-11-02"),
    ("Last updated on Nov 02, 2026 (20:42 UTC). Found a mistake?", "2026-11-02"),
    ("Updated 2 November 2026 by A. Writer", "2026-11-02"),
    ("Updated 2 November 2026 - see all updates", "2026-11-02"),
    ("Updated 2 November 2026 · 4 min read", "2026-11-02"),
    ("Updated 2 November 2026 14:05 CET", "2026-11-02"),
])
def test_what_may_follow_the_date_on_a_date_line(line, day):
    assert pairs(html_dates(article(f"<p>{line}</p>"))) == [(day, "updated")]


@pytest.mark.parametrize("line", ["Published 4 May 2026 Updated 6 May 2026", "Published 4 May 2026, updated 6 May 2026"])
def test_two_labels_without_a_separator(line):
    assert triples(html_dates(article(f"<p>{line}</p>"))) == [("2026-05-04", "published", 'visible line "Published"'),
                                                             ("2026-05-06", "updated", 'visible line "Updated"')]


@pytest.mark.parametrize("key", ["date", "release_date"])
def test_generic_meta_keys_only_corroborate(key):
    assert html_dates(article("", head=f"<meta name='{key}' content='2026-11-01'>")) == []
    head = f"<meta name='{key}' content='2026-11-01'><meta property='article:published_time' content='2026-11-01T08:00:00Z'>"
    assert triples(html_dates(article("", head=head))) == [("2026-11-01", "published", "meta article:published_time"),
                                                           ("2026-11-01", "published", f"meta {key}")]


def test_page_dates_does_not_change_its_input_and_reports_pdfinfo_on_request():
    conv = pagelib.Converted("", "", "", [])
    notes = []
    f = pagelib.Fetched("https://example.org/doc.pdf", 200, {"content-type": "application/pdf"}, PDF, "direct")
    assert pagedates.page_dates(f, conv, FETCHED, run=FakeRun(exc=FileNotFoundError("pdfinfo")), notes=notes) == []
    assert conv.notes == [] and notes == ["pdfinfo not installed: no PDF metadata dates"]
    pagedates.page_dates(f, conv, FETCHED, run=FakeRun(exc=subprocess.TimeoutExpired("pdfinfo", 30)), notes=notes)
    assert conv.notes == [] and notes[-1] == "pdfinfo timed out: no PDF metadata dates"


def test_a_huge_page_of_markup_is_scanned_within_a_bound():
    raw = ("<" * 8_000_000).encode()
    f = pagelib.Fetched("https://example.org/a", 200, {"content-type": "text/html"}, raw, "direct")
    start = time.monotonic()
    assert pagedates.page_dates(f, pagelib.Converted("", ""), FETCHED) == []
    assert time.monotonic() - start < 10  # about 2 s on a laptop; a quadratic scan of 8 MB would take minutes


# ---- Fix round 2: microdata on page-like items, replies on short threads, pinned decisions, per-object inversion


def ld_head(ld):
    return f"<script type='application/ld+json'>{ld}</script>"


def scoped(kind, inner):
    """A microdata item of schema.org type `kind` around `inner`."""
    return f"<div itemscope itemtype='https://schema.org/{kind}'>{inner}</div>"


@pytest.mark.parametrize("kind", ["BlogPosting", "WebPage", "LiveBlogPosting"])
def test_a_microdata_date_on_a_page_like_item_still_counts(kind):
    head = "<meta property='article:published_time' content='2026-09-15T08:00:00Z'>"
    body = scoped(kind, "<meta itemprop='datePublished' content='2026-09-14'><p>Text.</p>")
    assert triples(html_dates(article(body, head=head))) == [("2026-09-14", "published", "meta datepublished")]


def thread(posts):
    """A made-up forum thread: a menu, the topic title as h1, then `posts` (made-up text)."""
    menu = "".join(f"<li><a href='/s{i}'>Section {i}</a></li>" for i in range(8))
    return (f"<!doctype html><html lang='en'><head><title>Thread</title></head><body><nav><ul>{menu}</ul></nav>"
            f"<main><h1>How do I change the setting?</h1>{posts}</main><footer><p>Contact the office.</p></footer></body></html>")


OPENING = "<p>alice asked:</p><p>" + "I tried the menu and the setting did not change at all. " * 16 + "</p>"


@pytest.mark.parametrize("reply", ["Posted on 6 May 2026 by Bob", "Published: 6 May 2026"])
@pytest.mark.parametrize("more", [0, 3])
def test_a_reply_date_near_the_end_of_a_short_thread_is_not_the_publication(reply, more):
    """Threads of about 1.3 and 4.7 KB: the reply's line is far from the title, so its publication label says nothing."""
    html = thread(OPENING * (1 + more) + f"<p>{reply}</p><p>Try the other menu.</p>")
    assert 1_300 <= len(html) <= 4_800
    assert html_dates(html) == []


def test_an_update_label_near_the_end_of_a_short_thread_still_counts():
    html = thread(OPENING + "<p>Last updated: 6 May 2026</p>")
    assert triples(html_dates(html)) == [("2026-05-06", "updated", 'visible line "Last updated"')]


def test_a_publication_label_right_under_the_title_of_a_short_thread_counts():
    html = thread("<p>Posted on 1 May 2026 by alice</p>" + OPENING + "<p>Posted on 6 May 2026 by Bob</p>")
    assert triples(html_dates(html)) == [("2026-05-01", "published", 'visible line "Posted on"')]


def text_dates(text, title="", url="https://example.org/doc", route="direct"):
    """Dates of a text page without an h1 (a PDF's or a plain page's text)."""
    f = pagelib.Fetched(url, 200, {"content-type": "text/plain"}, text.encode(), route)
    return pagedates.page_dates(f, pagelib.Converted(text, text, title, []), FETCHED)


def test_without_an_h1_a_reply_far_below_the_title_line_is_not_the_publication():
    posts = "".join(f"Line {i} of the opening post about the setting and the menu.\n" for i in range(12))
    text = "How do I change the setting?\n\n" + posts + "\nPosted on 6 May 2026 by Bob\nTry the other menu.\n"
    assert text_dates(text, title="How do I change the setting? - Forum") == []


def test_without_an_h1_or_a_title_line_only_the_first_lines_count():
    posts = "".join(f"Line {i} of the opening post about the setting and the menu.\n" for i in range(12))
    assert text_dates("Rev. Proc. 2024-01\n\nPublished: 20 November 2023\n" + posts) != []
    assert text_dates(posts + "\nPosted on 6 May 2026 by Bob\nTry the other menu.\n") == []


def test_the_build_stamp_day_also_drops_a_publication_on_that_day_from_another_source():
    """Decision of round 1, pinned: the JSON-LD pair is inverted, so its datePublished is a stamp; the meta tag that gives
    the same day is the same stamp and goes too. No meta modified time."""
    head = (ld_head('{"@type": "Article", "datePublished": "2026-11-20T03:00:00Z", "dateModified": "2026-10-01T09:00:00Z"}')
            + "<meta property='article:published_time' content='2026-11-20T03:00:00Z'>")
    assert triples(html_dates(article("", head=head))) == [("2026-10-01", "updated", "JSON-LD dateModified")]


@pytest.mark.parametrize("link", ["citation", "hasPart"])
def test_json_ld_a_dated_article_inside_an_article_is_not_read(link):
    ld = ('{"@type": "NewsArticle", "datePublished": "2026-05-01T08:00:00Z", "%s": [{"@type": "Article", '
          '"datePublished": "2024-01-01", "dateModified": "2024-02-01"}]}' % link)
    assert triples(html_dates(article("", head=ld_head(ld)))) == [("2026-05-01", "published", "JSON-LD datePublished")]


@pytest.mark.parametrize("kind", ["Product", "Dataset", "Thing"])
def test_json_ld_a_top_level_object_that_is_not_a_page_gives_nothing(kind):
    ld = '{"@type": "%s", "datePublished": "2026-05-01", "dateModified": "2026-06-01"}' % kind
    assert html_dates(article("", head=ld_head(ld))) == []


def test_json_ld_a_review_with_main_entity_of_page_gives_nothing():
    ld = ('{"@type": "Review", "datePublished": "2026-11-01", '
          '"mainEntityOfPage": {"@type": "WebPage", "datePublished": "2026-10-01"}}')
    assert html_dates(article("", head=ld_head(ld))) == []


@pytest.mark.parametrize("kind", ["html", "pdf"])
def test_page_dates_leaves_the_converted_page_unchanged(kind):
    if kind == "html":
        html = article("<p>Last updated: 1 March 2026</p>", head="<meta property='article:published_time' content='2026-02-01'>")
        f = pagelib.Fetched("https://example.org/p", 200, {"content-type": "text/html"}, html.encode(), "direct")
        conv = pagelib.html_to_text(pagelib.body_text(f))
    else:
        f = pagelib.Fetched("https://example.org/doc.pdf", 200, {"content-type": "application/pdf"}, PDF, "direct")
        conv = pagelib.Converted("Published: 20 November 2023\nwords", "Published: 20 November 2023\nwords", "Doc", ["a note"],
                                 {"first_h1_end": 0})
    before = copy.deepcopy([conv.main, conv.full, conv.title, conv.notes, conv.facts])
    pagedates.page_dates(f, conv, FETCHED, run=FakeRun(exc=FileNotFoundError("pdfinfo")))
    assert [conv.main, conv.full, conv.title, conv.notes, conv.facts] == before


def test_json_ld_an_inversion_needs_both_dates_on_one_object():
    ld = ('{"@graph": [{"@type": "Article", "datePublished": "2026-11-03T08:00:00Z"},'
          ' {"@type": "WebPage", "dateModified": "2026-10-01T08:00:00Z"}]}')
    dates = html_dates(article("", head=ld_head(ld)))
    assert triples(dates) == [("2026-11-03", "published", "JSON-LD datePublished")]


def test_number_of_pages_counts_only_in_a_service_header():
    body = b"Title: X\nURL Source: https://example.org/news/item\nPublished Time: Fri, 09 May 2025 14:04:51 GMT\n\nMarkdown Content:\n"
    f = pagelib.Fetched("https://example.org/news/item", 200, {"content-type": "text/plain"},
                        body + b"Number of Pages: 3\n" + b"word " * 100, "jina")
    assert pagedates.page_dates(f, pagelib.Converted(f.raw.decode(), ""), FETCHED) == []
    exa = pagelib.Fetched("https://example.org/news/item", 200, {"content-type": "text/plain"},
                          b"# X\nURL: https://example.org/news/item\nPublished Time: Fri, 09 May 2025 14:04:51 GMT\n\nSome text\n"
                          b"Number of Pages: 3\n" + b"word " * 100, "exa")
    assert pagedates.page_dates(exa, pagelib.Converted(exa.raw.decode(), ""), FETCHED) == []


def test_a_live_blog_is_article_like():
    ld = ('{"@graph": [{"@type": "WebPage", "datePublished": "2026-01-01"},'
          ' {"@type": "LiveBlogPosting", "datePublished": "2026-11-30T07:00:00Z"}]}')
    assert triples(html_dates(article("", head=ld_head(ld)))) == [("2026-11-30", "published", "JSON-LD datePublished")]


def test_without_an_h1_a_publication_label_past_the_first_lines_does_not_count():
    """On a page without an h1 a publication label counts only in the first few lines; one below a long menu does not."""
    menu = "".join(f"Banner line {i} about cookies and the settings\n\n" for i in range(33))
    text = menu + "The plan for the year\nPublished: 2 January 2026\n\n" + "words of the plan\n" * 50
    assert text_dates(text, title="Another page entirely") == []


# I4: a date from a service's header line is the service's date


SERVICE_LINE = '2026-12-01 (service\'s date, may be a crawl date; from service header "Published Time")'


def test_i4_a_service_header_date_a_day_before_the_fetch_is_not_published():
    f = pagelib.Fetched("https://example.org/r", 200, {"content-type": "text/plain"},
                        b"Title: Rates\nURL Source: https://example.org/r\nPublished Time: 2026-12-01T23:58:00Z\n\nMarkdown Content:\n"
                        + b"Rates text. " * 60, "jina")
    dates = pagedates.page_dates(f, pagelib.Converted(f.raw.decode(), "", "Rates", []), "2026-12-02")
    assert pairs(dates) == [("2026-12-01", pagedates.SERVICE_KIND)]
    assert pagedates.published_line(dates) == SERVICE_LINE


def test_i4_exas_published_line_is_the_services_date_in_both_modules():
    text = "Title: Rates\nURL: https://example.org/r\nPublished: 2026-11-27T08:00:00.000Z\n\n" + "Rates text. " * 60
    f = pagelib.Fetched("https://example.org/r", 200, {"content-type": "text/plain"}, text.encode(), "exa")
    dates = pagedates.page_dates(f, pagelib.Converted(text, "", "Rates", []), "2026-12-02")
    assert pairs(dates) == [("2026-11-27", pagedates.SERVICE_KIND)]
    assert "published;" not in pagedates.published_line(dates)


def test_i4_the_pages_own_date_wins_over_the_services():
    text = ("Title: Rates\nURL Source: https://example.org/r\nPublished Time: 2026-12-01T10:00:00Z\n\nMarkdown Content:\n"
            "# Rates\n\nPosted on 3 March 2025 by Bob\n\n" + "Rates text. " * 60)
    f = pagelib.Fetched("https://example.org/r", 200, {"content-type": "text/plain"}, text.encode(), "jina")
    line = pagedates.published_line(pagedates.page_dates(f, pagelib.Converted(text, "", "Rates", []), "2026-12-02"))
    assert line.startswith("2025-03-03 (published; from visible line"), line
