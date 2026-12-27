"""One time budget for the whole read: before each route `read` checks the time left, gives the route the smaller of its own
limit and the time left, and skips the remaining routes when only a few seconds are left. The service and archive routes
take a `timeout` too; the archive's covers all of its requests together. Fake routes record the timeout they were given and
advance a fake clock; no test touches the network."""
from __future__ import annotations

import json
import subprocess
import time

import pytest

import pagelib
from test_chain import ARTICLE, Resp, _reply_refusals

URL = "https://example.org/x"


class Clock:
    """A fake monotonic clock that the fake routes advance."""

    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def timed(label, clock, spend=None, reply=None):
    """A fake route that records the timeout it was given, spends `spend` seconds (all of its timeout when None) on the
    fake clock, and gives `reply` (a failed fetch when None)."""
    def r(url, timeout=None):
        r.calls.append(timeout)
        clock.now += timeout if spend is None else spend
        return reply(url) if reply else pagelib.Fetched(url, 0, {}, b"", label, "timeout")
    r.calls = []
    return r


def budget(clock, seconds):
    start = clock()
    return lambda: start + seconds - clock()


def test_each_route_gets_the_smaller_of_its_limit_and_the_time_left_and_the_rest_is_skipped():
    clock = Clock()
    routes = {name: timed(name, clock) for name in ("direct", "parallel", "jina", "exa", "archive")}
    got = pagelib.read(URL, routes, time_left=budget(clock, 100))
    assert routes["direct"].calls == [60] and routes["parallel"].calls == [40]
    assert routes["jina"].calls == routes["exa"].calls == routes["archive"].calls == []
    assert got.route == "none" and got.tried == [("direct", "not fetched: timeout"), ("parallel", "not fetched: timeout"),
                                                ("jina", pagelib.SKIPPED), ("exa", pagelib.SKIPPED), ("archive", pagelib.SKIPPED)]


def test_a_route_is_skipped_when_only_a_few_seconds_are_left():
    clock = Clock()
    routes = {"direct": timed("direct", clock, spend=97), "parallel": timed("parallel", clock), "jina": timed("jina", clock),
              "exa": timed("exa", clock), "archive": timed("archive", clock)}
    got = pagelib.read(URL, routes, time_left=budget(clock, 100))
    assert [n for n, s in got.tried if s == pagelib.SKIPPED] == ["parallel", "jina", "exa", "archive"]
    assert all(routes[n].calls == [] for n in ("parallel", "jina", "exa", "archive"))


def test_a_budget_too_small_for_the_direct_route_reads_nothing():
    clock = Clock()
    routes = {name: timed(name, clock) for name in ("direct", "parallel", "jina", "exa", "archive")}
    got = pagelib.read(URL, routes, time_left=budget(clock, 2))
    assert got.route == "none" and got.tried == [("direct", pagelib.SKIPPED), ("archive", pagelib.SKIPPED)]
    assert all(r.calls == [] for r in routes.values())


def test_a_good_page_within_the_budget_is_read_once():
    clock = Clock()
    ok = timed("direct", clock, spend=3, reply=lambda url: pagelib.Fetched(url, 200, {"content-type": "text/html"}, ARTICLE, "direct"))
    got = pagelib.read(URL, {"direct": ok}, time_left=budget(clock, 100))
    assert got.route == "direct" and ok.calls == [60]


def test_a_move_is_read_within_the_same_budget():
    clock = Clock()
    moved = timed("archive", clock, spend=10, reply=lambda url: pagelib.Fetched(
        url, 0, {"location": "https://example.org/new", pagelib.MOVED_SINCE: "2026-01-02"}, b"", "archive", "moved"))
    routes = {"direct": timed("direct", clock, spend=30), "parallel": timed("parallel", clock, spend=30),
              "jina": timed("jina", clock, spend=10), "exa": timed("exa", clock, spend=10), "archive": moved}
    got = pagelib.read(URL, routes, time_left=budget(clock, 100))
    # 90 s spent before the move: the new address's direct read has 10 s, the rest of its routes are skipped
    assert routes["direct"].calls == [60, 10]
    assert ("parallel (new address)", pagelib.SKIPPED) in got.tried


def test_no_budget_calls_each_route_with_the_url_only():
    seen = []
    def plain(url): seen.append(url); return pagelib.Fetched(url, 200, {"content-type": "text/html"}, ARTICLE, "direct")
    assert pagelib.read(URL, {"direct": plain}).route == "direct" and seen == [URL]


def test_a_refusal_with_a_budget_still_calls_copy_routes_only():
    for name, reply in _reply_refusals():
        clock = Clock()
        called = []
        def recorder(label):
            def r(url, timeout=None): called.append(label); return pagelib.Fetched(url, 0, {}, b"", label, "timeout")
            return r
        routes = {n: recorder(n) for n in pagelib.ROUTES}
        routes["direct"] = lambda url, timeout=None, reply=reply: reply
        pagelib.read(URL, routes, time_left=budget(clock, 100))
        assert set(called) <= pagelib._COPY_ROUTES, name


def test_a_broken_clock_counts_as_no_time_left():
    def broken(): raise RuntimeError("clock")
    clock = Clock()
    routes = {name: timed(name, clock) for name in ("direct", "parallel", "jina", "exa", "archive")}
    got = pagelib.read(URL, routes, time_left=broken)
    assert got.route == "none" and all(r.calls == [] for r in routes.values())


# ---- the routes' own timeout parameter


def mcporter_run(reply):
    def run(cmd, **kw):
        run.calls.append((cmd, kw))
        return subprocess.CompletedProcess(cmd, 0, json.dumps(reply).encode(), b"")
    run.calls = []
    return run


@pytest.mark.parametrize("route,reply", [
    (pagelib.parallel, {"results": [{"url": URL, "full_content": "word " * 100}]}),
    (pagelib.exa, {"content": [{"type": "text", "text": "word " * 100}]}),
])
def test_the_service_routes_take_a_timeout(route, reply):
    run = mcporter_run(reply)
    route(URL, run=run, timeout=40)
    cmd, kw = run.calls[0]
    wait = int(cmd[cmd.index("--timeout") + 1])
    assert kw["timeout"] == 40 and 0 < wait < 40_000
    route(URL, run=run)
    cmd, kw = run.calls[1]
    assert kw["timeout"] == 180 and cmd[cmd.index("--timeout") + 1] == "150000"


def test_the_archive_timeout_covers_all_of_its_requests():
    seen = []
    def opener(req, timeout=0):
        seen.append(timeout)
        return Resp(ARTICLE, url=req.full_url)
    def slow_list(target):
        time.sleep(0.4)
        return [["timestamp", "original", "statuscode", "digest", "mimetype"], ["20261003120000", URL, "200", "D", "text/html"]]
    start = time.monotonic()
    got = pagelib.archive(URL, opener=opener, timeout=0.3, get_json=slow_list)
    assert got.status == 0 and got.error == "timeout" and seen == [] and time.monotonic() - start < 1
    got = pagelib.archive(URL, opener=opener, timeout=5, get_json=lambda t: slow_list(t)[:1] + slow_list(t)[1:])
    assert got.status == 200 and len(seen) == 1 and 0 < seen[0] <= 5
