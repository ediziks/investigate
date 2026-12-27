"""thread_hn: read one Hacker News thread whole, in the site's order, for `thread.py`.

Sections:
  - Addresses    `item_id_from` (an `item?id=` link or bare digits)
  - Parsing      `parse_items` (the official API's items, walked in `kids` order), `parse_algolia` (the Algolia tree)
  - The read     `read` (the official API walked one request at a time under the time budget; the Algolia tree as the
                 labelled fallback for what the walk did not reach), `read_address` (what `thread.py` calls)

Both are documented public APIs (https://github.com/HackerNews/API, https://hn.algolia.com/api), asked one request at a
time with the reader's generic client name, with one retry after a rate limit (`threadlib.get_json`). The official API
gives each item's `kids` in the site's own ranking, so a walked thread is in site order; the Algolia tree has no
ranking, so its comments are in posting order, and the `order:` line says which part is which.

Standard library only, plus the reader's modules.
"""

from __future__ import annotations

import html
import re
import urllib.parse
from datetime import datetime, timezone

import pagelib
import threadlib
from threadlib import Comment, Fetch, NotRead, Sleep, Thread, TimeLeft

API = "https://hacker-news.firebaseio.com/v0"
ALGOLIA = "https://hn.algolia.com/api/v1"
ROUTE = "hn official API"
ALGOLIA_ROUTE = "hn Algolia archive"
ROUTE_KEY = "hn"  # the route name in the saved copies' key and index row
# The walk stops while this much of the time budget is left: one route's least time (`pagelib._MIN_ROUTE_SECONDS`) for
# the Algolia fallback, one for saving and printing.
WALK_RESERVE = 2 * pagelib._MIN_ROUTE_SECONDS
_TAG = re.compile(r"<[^>]*>")
_PARAGRAPH = re.compile(r"<p\b[^>]*>", re.I)


# ---- Addresses


def item_id_from(address: str) -> str | None:
    """The item id of bare digits or a `news.ycombinator.com/item?id=<n>` link; None otherwise."""
    a = address.strip()
    if re.fullmatch(r"[0-9]+", a):
        return a
    try:
        parts = urllib.parse.urlsplit(a)
    except ValueError:
        return None
    ids = urllib.parse.parse_qs(parts.query).get("id", [])
    if (parts.hostname or "").lower() == "news.ycombinator.com" and parts.path == "/item" and len(ids) == 1 \
            and ids[0].isdigit():
        return ids[0]
    return None


# ---- Parsing


def plain(text: object) -> str:
    """HN's HTML comment text as plain text: a paragraph tag is a line break, other tags are dropped, entities read."""
    if not isinstance(text, str):
        return ""
    return html.unescape(_TAG.sub("", _PARAGRAPH.sub("\n", text))).strip()


def _when(value: object) -> str:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return ""
    try:
        return datetime.fromtimestamp(value, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    except (OverflowError, OSError, ValueError):
        return ""


def _int(value: object) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def _kids(item: dict) -> list[str]:
    return [str(k) for k in item.get("kids") or [] if _int(k) is not None]


def _from_item(item: dict, root: str) -> Comment:
    parent = str(item.get("parent", ""))
    state = "deleted" if item.get("deleted") else ("dead" if item.get("dead") else "live")
    by = item.get("by") if isinstance(item.get("by"), str) and state != "deleted" else ""
    return Comment(id=str(item.get("id")), parent_id=None if parent == root else (parent or None), author=by, score=None,
                   created=_when(item.get("time")), text="" if state == "deleted" else plain(item.get("text")),
                   state=state)


def parse_items(items: dict[str, dict], root: str) -> list[Comment]:
    """The comments under `root` in the official API's `kids` order, depth first (each comment, then its replies): the
    site's order at every level. `deleted` becomes a placeholder of that state (its replies kept under it); `dead` keeps
    its text, marked dead. A kid not in `items` (not fetched, or null) becomes a `missing` placeholder."""
    out: list[Comment] = []
    seen: set[str] = set()
    stack = [(k, root) for k in reversed(_kids(items.get(root) or {}))]
    while stack:
        kid, parent = stack.pop()
        if kid in seen:
            continue
        seen.add(kid)
        item = items.get(kid)
        if not isinstance(item, dict):
            out.append(Comment(kid, None if parent == root else parent, "", None, "", "", "missing"))
            continue
        out.append(_from_item(item, root))
        stack.extend((k, kid) for k in reversed(_kids(item)))
    return out


def parse_algolia(payload: object) -> list[Comment]:
    """Every comment of an Algolia `items/<id>` tree (nested `children`), depth first. An item without author and text
    is a deleted comment (a placeholder, its replies kept); comments have no score there."""
    if not isinstance(payload, dict):
        raise NotRead(f"{ALGOLIA_ROUTE}'s reply is not an item tree")
    root = str(payload.get("id"))
    out: list[Comment] = []
    seen: set[str] = set()
    stack = [c for c in reversed(payload.get("children") or []) if isinstance(c, dict)]
    while stack:
        c = stack.pop()
        cid = str(c.get("id"))
        if cid in seen:
            continue
        seen.add(cid)
        parent = str(c.get("parent_id", ""))
        deleted = not c.get("author") and not c.get("text")
        out.append(Comment(cid, None if parent == root else (parent or None),
                           "" if deleted or not isinstance(c.get("author"), str) else c["author"], None,
                           _when(c.get("created_at_i")), "" if deleted else plain(c.get("text")),
                           "deleted" if deleted else "live"))
        stack.extend(k for k in reversed(c.get("children") or []) if isinstance(k, dict))
    return out


# ---- The read


def _failure(route: str, reason: str) -> str:
    """A `failed routes:` entry: `<route>: <what happened>`."""
    return f"{route}: {reason[len(route) + 1:]}" if reason.startswith(route + " ") else f"{route}: {reason}"


def _thread(story: dict, comments: list[Comment], **kw: object) -> Thread:
    sid = str(story.get("id"))
    return Thread(source="hn", url=f"https://news.ycombinator.com/item?id={sid}", post_id=sid,
                  title=story.get("title") if isinstance(story.get("title"), str) else "",
                  author=story.get("by") or story.get("author") or "", created=_when(story.get("time", story.get("created_at_i"))),
                  score=_int(story.get("score", story.get("points"))), body=plain(story.get("text")),
                  stated_count=_int(story.get("descendants")), comments=comments, score_kind="none", **kw)


def read(item_id: str, fetch: Fetch, sleep: Sleep, time_left: TimeLeft) -> Thread:
    """The thread of `item_id` (a story, or a comment: then its story, with a note naming the comment's place). The
    official API is walked in `kids` order, one item per request, while more than `WALK_RESERVE` seconds are left. A walk
    cut short (time, or an item that failed) takes the rest from the Algolia tree: `order` `mixed`, `site_ordered` the
    comments walked; when Algolia fails too, the read is partial (`cut_by_budget`) and both routes are in
    `failed_routes`. When the official API fails at the start, the Algolia tree is read alone (posting order). NotRead
    when neither gives the thread."""
    get = lambda url, who: threadlib.get_json(url, fetch, sleep, time_left, who)  # noqa: E731
    items: dict[str, dict] = {}
    asked_for, failed = item_id, []
    try:
        item = get(f"{API}/item/{item_id}.json", ROUTE)
        while isinstance(item, dict) and item.get("type") == "comment" and _int(item.get("parent")) is not None:
            items[str(item.get("id"))] = item
            item = get(f"{API}/item/{item['parent']}.json", ROUTE)
        if not isinstance(item, dict) or item.get("id") is None:
            raise NotRead(f"{ROUTE} holds no item {item_id}")
    except NotRead as e:
        return _algolia_only(item_id, asked_for, [_failure(ROUTE, e.reason)], get)
    root = str(item["id"])
    items[root] = item
    walked, cut_reason = 0, ""
    stack = list(reversed(_kids(item)))
    while stack:
        kid = stack.pop()
        if not threadlib._seconds(time_left) >= WALK_RESERVE:
            cut_reason = f"time budget used after {threadlib.plural(walked, 'comment')}"
            break
        if kid not in items:
            try:
                got = get(f"{API}/item/{kid}.json", ROUTE)
            except NotRead as e:
                cut_reason = f"{e.reason} after {threadlib.plural(walked, 'comment')}"
                break
            if isinstance(got, dict):
                items[kid] = got
        walked += 1
        stack.extend(reversed(_kids(items.get(kid) or {})))
    comments = parse_items(items, root)
    if not cut_reason:
        t = _thread(item, comments, order="site", site_ordered=len(comments), route=ROUTE)
        return _named(t, asked_for)
    done = [c for c in comments if c.state != "missing"]
    try:
        rest = parse_algolia(get(f"{ALGOLIA}/items/{root}", ALGOLIA_ROUTE))
    except NotRead as e:
        failed = [_failure(ROUTE, cut_reason), _failure(ALGOLIA_ROUTE, e.reason)]
        t = _thread(item, comments, order="site", site_ordered=len(comments), route=ROUTE, failed_routes=failed,
                    cut_by_budget=True, notes=[f"the walk stopped: {cut_reason}; the Algolia archive did not give the rest"])
        return _named(t, asked_for)
    have = {c.id for c in done}
    extra = [c for c in rest if c.id not in have]
    t = _thread(item, done + extra, order="mixed", site_ordered=len(done), route=f"{ROUTE}, then the Algolia archive",
                notes=[f"the walk stopped ({cut_reason}); the other {threadlib.plural(len(extra), 'comment')} came from "
                       "the Algolia archive, in posting order"])
    return _named(t, asked_for)


def _algolia_only(item_id: str, asked_for: str, failed: list[str], get) -> Thread:
    try:
        payload = get(f"{ALGOLIA}/items/{item_id}", ALGOLIA_ROUTE)
        if isinstance(payload, dict) and payload.get("story_id") not in (None, payload.get("id")):
            payload = get(f"{ALGOLIA}/items/{payload['story_id']}", ALGOLIA_ROUTE)
        comments = parse_algolia(payload)
    except NotRead as e:
        raise NotRead("; ".join(failed + [_failure(ALGOLIA_ROUTE, e.reason)])) from None
    t = _thread(payload, comments, order="posting", route=ALGOLIA_ROUTE, failed_routes=failed,
                notes=["read from the Algolia archive alone: posting order, no dead comments"])
    return _named(t, asked_for)


def _named(t: Thread, asked_for: str) -> Thread:
    """`t` with a note naming the comment asked for, when the address named a comment, not the story."""
    if asked_for != t.post_id:
        full = threadlib.with_placeholders(t)
        c = next((c for c in full.comments if c.id == asked_for), None)
        if c is not None:
            t.notes.insert(0, f"asked for comment {asked_for}: {threadlib.labels(full)[c.id]} at "
                              f"{threadlib.tree_facts(full)[c.id].path}")
        else:
            t.notes.insert(0, f"asked for comment {asked_for}: not in the comments read")
    return t


def read_address(address: str, fetch: Fetch, sleep: Sleep, time_left: TimeLeft, ask=None) -> Thread:
    item_id = item_id_from(address)
    if item_id is None:
        raise NotRead("not a Hacker News item address")
    return read(item_id, fetch, sleep, time_left)
