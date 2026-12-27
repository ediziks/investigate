"""`thread_hn`: the Hacker News reader behind `thread.py` (the official API walked in the site's order, one request at a
time; the Algolia tree as the labelled fallback). Every test injects `fetch`, `sleep` and `time_left`: no network."""

from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

pytest.importorskip("threadlib", reason="the thread tool is not shipped in the plugin yet")

import thread
import thread_hn as th
import threadlib
from threadlib import HttpReply, NotRead, status

MADE = Path(__file__).parent / "fixtures" / "made" / "threads"
ITEMS = json.loads((MADE / "hn_items.json").read_text(encoding="utf-8"))
ALGOLIA = (MADE / "hn_algolia_tree.json").read_bytes()


def no_sleep(seconds: float) -> None:
    raise AssertionError("no wait expected")


class Fake:
    """A `Fetch` over the made items; `fail` maps an URL part to the reply given in its place; `budget` lowers the time
    left by one second per request."""

    def __init__(self, fail: dict[str, list[HttpReply]] | None = None, budget: float = 60.0):
        self.asked: list[str] = []
        self.fail = {k: list(v) for k, v in (fail or {}).items()}
        self.left = budget

    def time_left(self) -> float:
        return self.left

    def __call__(self, url: str) -> HttpReply:
        self.asked.append(url)
        self.left -= 1.0
        for part, queue in self.fail.items():
            if part in url and queue:
                return queue.pop(0)
        if url.startswith(th.ALGOLIA):
            return HttpReply(200, {}, ALGOLIA)
        item = url.rsplit("/", 1)[1].removesuffix(".json")
        return HttpReply(200, {}, json.dumps(ITEMS.get(item)).encode())


def test_kids_order_is_site_order_at_every_level():
    f = Fake()
    t = th.read("100", f, no_sleep, f.time_left)
    assert [c.id for c in t.comments] == ["101", "104", "105", "106", "102", "103"]
    assert (t.order, t.site_ordered, t.stated_count, t.route) == ("site", 6, 6, th.ROUTE)
    assert all(u.startswith(th.API) for u in f.asked) and len(f.asked) == 7
    labels = threadlib.labels(t)
    assert labels["101"] == "[top 1 of 3]" and labels["103"] == "[top 2 of 3]"
    assert labels["102"] == "[top 3 of 3]"  # a dead comment ranks after the live ones (threadlib's rule)
    assert labels["104"] == "[reply 1 of 2 to a, depth 1]"


def test_html_text_is_plain_text():
    f = Fake()
    t = th.read("100", f, no_sleep, f.time_left)
    assert next(c for c in t.comments if c.id == "101").text == "First reply & best\nsecond paragraph"
    assert (t.title, t.author, t.body, t.score, t.created) == ("A made-up story", "pg", "Made-up & plain", 50,
                                                               "2026-01-05T10:00Z")


def test_deleted_and_dead_items_are_placeholders_with_replies_kept():
    f = Fake()
    cs = {c.id: c for c in th.read("100", f, no_sleep, f.time_left).comments}
    assert (cs["105"].state, cs["105"].author, cs["105"].text) == ("deleted", "", "")
    assert cs["106"].parent_id == "105" and cs["106"].state == "live"
    assert (cs["102"].state, cs["102"].text) == ("dead", "Dead text.")


def test_budget_cut_falls_back_to_algolia_as_mixed_order():
    f = Fake(budget=2 * th.pagelib._MIN_ROUTE_SECONDS + 3)  # the story and three comments, then the cut
    t = th.read("100", f, no_sleep, f.time_left)
    assert t.order == "mixed" and t.site_ordered == 3
    assert [c.id for c in t.comments[:3]] == ["101", "104", "105"]
    assert {c.id for c in t.comments} == {"101", "104", "105", "106", "103"}  # Algolia holds no dead comment
    assert f.asked[-1] == f"{th.ALGOLIA}/items/100"
    assert any("Algolia" in n for n in t.notes) and not t.failed_routes


def test_algolia_failure_after_cut_is_partial_with_both_routes():
    f = Fake(fail={"algolia": [HttpReply(503, {}, b"")]}, budget=2 * th.pagelib._MIN_ROUTE_SECONDS + 3)
    t = th.read("100", f, no_sleep, f.time_left)
    assert t.cut_by_budget and status(t).startswith("partial:")
    assert len(t.failed_routes) == 2 and t.failed_routes[0].startswith("hn official API: time budget used after 3")
    assert t.failed_routes[1] == "hn Algolia archive: answered HTTP 503"


def test_official_api_refused_at_the_start_reads_algolia_in_posting_order():
    f = Fake(fail={"item/100": [HttpReply(403, {}, b"")]})
    t = th.read("100", f, no_sleep, f.time_left)
    assert t.order == "posting" and t.route == th.ALGOLIA_ROUTE
    assert t.failed_routes == ["hn official API: refused this client (HTTP 403)"]
    assert {c.id for c in t.comments} == {"101", "104", "105", "106", "103"}


def test_both_routes_failing_is_not_read():
    f = Fake(fail={"item/100": [HttpReply(0, {}, b"", "timeout")], "algolia": [HttpReply(0, {}, b"", "timeout")]})
    with pytest.raises(NotRead, match="no reply"):
        th.read("100", f, no_sleep, f.time_left)


def test_comment_id_reads_its_story():
    f = Fake()
    t = th.read("104", f, no_sleep, f.time_left)
    assert t.post_id == "100" and t.url == "https://news.ycombinator.com/item?id=100"
    assert any(n == "asked for comment 104: [reply 1 of 2 to a, depth 1] at #1.1" for n in t.notes)


def test_polite_pace_uses_injected_sleep():
    slept: list[float] = []
    f = Fake(fail={"item/101": [HttpReply(429, {"retry-after": "2"}, b"")]})
    t = th.read("100", f, slept.append, f.time_left)
    assert slept == [2.0] and len(t.comments) == 6


def test_parse_algolia_keeps_the_tree():
    cs = th.parse_algolia(json.loads(ALGOLIA))
    assert {c.id: c.parent_id for c in cs} == {"103": None, "101": None, "104": "101", "105": "101", "106": "105"}
    assert next(c for c in cs if c.id == "105").state == "deleted"


@pytest.mark.parametrize("address,want", [("100", "100"), ("https://news.ycombinator.com/item?id=100", "100"),
                                          ("https://news.ycombinator.com/item?id=x", None)])
def test_item_id_from(address, want):
    assert th.item_id_from(address) == want


def test_cli_reads_an_hn_item(tmp_path):
    f = Fake()
    out = io.StringIO()
    code = thread.main(["100", "--dir", str(tmp_path), "--count", "fee"], out=out, now=lambda: "2026-12-13T08:00Z",
                       env={}, fetch=f, sleep=no_sleep)
    text = out.getvalue()
    assert code == 0, text
    assert "source: hn official API" in text and "size: 6 comments read (the post says 6)" in text
    assert text.splitlines()[-1].startswith("counted (whole words): 2 of 5 comments with text mention fee (whole thread: 6 comments loaded, "
                                            "1 without text")
