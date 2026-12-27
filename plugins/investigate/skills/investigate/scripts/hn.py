#!/usr/bin/env python3
"""Hacker News search and thread reader for research (Algolia API, stdlib only).

  python3 hn.py search "uv poetry" [--comments] [--since 2026-01-01] [--sort date] [--limit 15]
  python3 hn.py thread 47438723 [--grep poetry] [--limit 40] [--chars 600]
  python3 hn.py --selftest
"""
import argparse
import datetime
import html
import json
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://hn.algolia.com/api/v1"


def get(path, params=None):
    # urlencode matters: an unencoded ">" in numericFilters makes Algolia return an HTML error page
    url = f"{API}/{path}" + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"User-Agent": "investigate-skill/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def clean(text):
    text = re.sub(r"<p>", "\n", text or "")
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"[ \t]+", " ", html.unescape(text)).strip()


def day(iso):
    return (iso or "")[:10]


def search(a):
    params = {"query": a.query, "tags": "comment" if a.comments else "story", "hitsPerPage": a.limit}
    if a.since:
        since = datetime.datetime.strptime(a.since, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc)
        params["numericFilters"] = f"created_at_i>{int(since.timestamp())}"
    data = get("search_by_date" if a.sort == "date" else "search", params)
    hits = data.get("hits", [])
    for h in hits:
        link = f"https://news.ycombinator.com/item?id={h['objectID']}"
        if a.comments:
            text = clean(h.get("comment_text"))[: a.chars]
            print(f"{day(h.get('created_at'))} | {h.get('author')} | on: {h.get('story_title')} | {text} | {link}")
        else:
            print(f"{h.get('points')} pts | {h.get('num_comments')} comments | {day(h.get('created_at'))} | "
                  f"{h.get('title')} | {link} | {h.get('url') or ''}")
    print(f"# {len(hits)} shown of {data.get('nbHits')} hits", file=sys.stderr)


def flatten(node, depth=0):
    # deleted comments have no text but can still have replies, so recurse either way
    for child in node.get("children") or []:
        if child.get("text"):
            yield depth, child
        yield from flatten(child, depth + 1)


def header(root, item_id, chars):
    link = f"https://news.ycombinator.com/item?id={item_id}"
    if root.get("title"):
        return f"{root.get('title')} | {root.get('points')} pts | {day(root.get('created_at'))} | {link}"
    # a comment ID: show the comment itself, then its replies
    return f"comment by {root.get('author')} {day(root.get('created_at'))} | {link}\n{clean(root.get('text'))[:chars]}"


def thread(a):
    root = get(f"items/{a.id}")
    print(header(root, a.id, a.chars))
    shown = total = 0
    for depth, c in flatten(root):
        total += 1
        text = clean(c["text"])
        if (a.grep and a.grep.lower() not in text.lower()) or shown >= a.limit:
            continue
        shown += 1
        print(f"{'  ' * min(depth, 4)}- {c.get('author')} {day(c.get('created_at'))} (id {c.get('id')}): {text[: a.chars]}")
    print(f"# {shown} shown of {total} comments", file=sys.stderr)


def selftest():
    sample = {"children": [
        {"id": 1, "author": "a", "created_at": "2026-01-02T00:00:00Z",
         "text": "I moved to <i>uv</i> &amp; it&#x27;s fast",
         "children": [{"id": 2, "author": "b", "created_at": "2026-01-03T00:00:00Z",
                       "text": "<p>Poetry still works", "children": []}]},
        {"id": 3, "text": None, "children": [{"id": 4, "text": "reply to a deleted comment", "children": []}]},
    ]}
    rows = [(d, c["id"]) for d, c in flatten(sample)]
    assert rows == [(0, 1), (1, 2), (1, 4)], rows
    assert clean(sample["children"][0]["text"]) == "I moved to uv & it's fast"
    assert clean("<p>Poetry still works") == "Poetry still works"
    assert day("2026-03-19T17:00:00.000Z") == "2026-03-19"
    assert header({"title": "T", "points": 5, "created_at": "2026-01-01T00:00:00Z"}, 1, 50).startswith("T | 5 pts | 2026-01-01")
    comment = header({"author": "x", "created_at": "2026-02-02T00:00:00Z", "text": "<p>hello &amp; bye"}, 2, 50)
    assert comment.endswith("\nhello & bye"), comment
    print("selftest ok")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--selftest", action="store_true")
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("search", help="search stories, or comments with --comments")
    s.add_argument("query")
    s.add_argument("--comments", action="store_true")
    s.add_argument("--since", help="YYYY-MM-DD")
    s.add_argument("--sort", choices=["relevance", "date"], default="relevance")
    s.add_argument("--limit", type=int, default=15)
    s.add_argument("--chars", type=int, default=300)
    t = sub.add_parser("thread", help="print one thread's comments, flattened")
    t.add_argument("id")
    t.add_argument("--grep", help="keep only comments containing this word")
    t.add_argument("--limit", type=int, default=40)
    t.add_argument("--chars", type=int, default=600)
    a = p.parse_args()
    if a.selftest:
        return selftest()
    if a.cmd == "search":
        return search(a)
    if a.cmd == "thread":
        return thread(a)
    p.print_help()


if __name__ == "__main__":
    for _stream in (sys.stdout, sys.stderr):  # UTF-8 output, also on Windows (see read_url.utf8_stdio)
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass
    try:
        main()
    except (urllib.error.URLError, TimeoutError, socket.timeout) as e:
        sys.exit(f"HN request failed: {e}. Fallback: Exa search with 'news.ycombinator.com' in the query.")
