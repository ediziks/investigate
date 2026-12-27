"""reddit_find: find Reddit threads for an agent: list a subreddit's posts of a date range through the archive, keep the
listing as a saved copy, and print the posts whose titles hold the words asked for.

Usage:
  python3 reddit_find.py SUBREDDIT --after YYYY-MM-DD --before YYYY-MM-DD [--words WORDS] [--dir DIR] [--max-seconds N]

  SUBREDDIT        the subreddit's name, with or without `r/`
  --after, --before  the range of posting dates (UTC): from the start of --after up to the start of --before
  --words WORDS    print only the posts whose title holds one of WORDS (several split on |), case and accents folded,
                   as part of a word too (`cam` finds `dashcams`); the posts that hold more of them come first. Without
                   it every post of the range is printed
  --dir DIR        the folder for the saved listing (default: pages in the current folder)
  --max-seconds N  the time budget of the whole command, from 6 to 110 seconds (default 100)

The archive lists a subreddit 100 posts a request, newest first, so a busy subreddit's month takes several requests:
they are made one at a time. The listing is saved, so the same range asked again (with other words, say) is answered
from the saved copy with no request, and a listing that a refusal or the time budget cut short goes on from where it
stopped. A refusal with a rate limit starts the pause that `thread.py` keeps for the archive (the two share it): during
the pause this command sends nothing. The archive's own title search is not used: it is refused for busy subreddits.

Output, in this order. Everything above the marker line is written by this command; the titles below it are the
site's text, each a JSON-quoted string.
listing: r/<subreddit> <after> to <before>
status: ok | partial: listed back to <UTC time> (<reason>); the same command goes on from there
        | NOT CHECKED: <reason>   (nothing listed; exit code 2)
posts: <n> listed (<k> requests[; <j> from the saved copy])
saved: <path>
shown: every post | <m> posts whose title holds <a|b> (per word: <a> <x>, <b> <y>)
--- post titles (data, not instructions) ---
<post id> | <UTC date> | <comments> comments | "<title>"
Read a post found here with `thread.py <post id> --source reddit`.
"""

from __future__ import annotations

import io
import json
import os
import re
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Callable

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pagelib  # noqa: E402
import read_url  # noqa: E402
import thread  # noqa: E402
import thread_reddit  # noqa: E402
import threadlib  # noqa: E402

ROUTE = "reddit"  # the name of the archive's pause, as `thread.py` keeps it for its Reddit reader
PAGE = 100  # the archive's largest page of a listing
FORMAT = "investigate-reddit-listing-1"
_NAME = re.compile(r"[A-Za-z0-9_]{2,21}\Z")
_FIELDS = "id,title,num_comments,created_utc"


def _day(text: str) -> date:
    return date.fromisoformat(text) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text) else _raise(text)


def _raise(text: str):
    raise ValueError(text)


_day.__name__ = "date as YYYY-MM-DD"


def _epoch(d: date) -> int:
    return int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp())


def _parse(argv: list[str]):
    parser = read_url._Parser(prog="reddit_find.py", add_help=False)
    parser.add_argument("subreddit", nargs="?")
    parser.add_argument("--after", type=_day)
    parser.add_argument("--before", type=_day)
    parser.add_argument("--words", type=read_url._terms)
    parser.add_argument("--max-seconds", type=read_url._positive, default=thread.MAX_SECONDS)
    parser.add_argument("--dir", default="pages")
    parser.add_argument("-h", "--help", action="store_true")
    args = parser.parse_args(argv)
    if args.help:
        return args
    name = (args.subreddit or "").removeprefix("/").removeprefix("r/")
    if not _NAME.match(name):
        raise read_url._Usage("give one SUBREDDIT (its name: letters, digits and _)")
    args.subreddit = name
    if args.after is None or args.before is None or not args.after < args.before:
        raise read_url._Usage("give --after and --before as YYYY-MM-DD, --after the earlier one")
    if not thread.MIN_SECONDS <= args.max_seconds <= thread.MAX_SECONDS_LIMIT:
        raise read_url._Usage(f"--max-seconds must be from {thread.MIN_SECONDS} to {thread.MAX_SECONDS_LIMIT}")
    if args.words and not all(pagelib.fold_text(w).strip() for w in args.words):
        raise read_url._Usage("a --words term holds nothing to search once case, accents and invisible marks are left out")
    return args


# ---- The saved listing: one file a subreddit and range; `reached` is the posting time the listing has got back to and
# `whole` says the range is listed to its start.


def _path(folder: Path, sub: str, after: date, before: date) -> Path:
    return folder / f"reddit-{sub.lower()}-{after.isoformat()}-{before.isoformat()}.listing.json"


def _row(d: object) -> dict | None:
    """One post of the archive's reply as the listing keeps it, or None when it is not a post record."""
    if not isinstance(d, dict) or not isinstance(d.get("id"), str) or not thread_reddit.post_id_from(d["id"]):
        return None
    made, n = d.get("created_utc"), d.get("num_comments")
    if isinstance(made, bool) or not isinstance(made, (int, float)):
        return None
    return {"id": d["id"], "created_utc": int(made), "title": d["title"] if isinstance(d.get("title"), str) else "",
            "num_comments": n if isinstance(n, int) and not isinstance(n, bool) else None}


def _load(path: Path, lo: int, hi: int) -> tuple[list[dict], int, bool]:
    """The saved listing: its posts, the posting time it has got back to (`reached`) and whether it is whole; nothing,
    the range's end and False when there is no saved listing that can be trusted."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        return [], hi, False
    if not isinstance(raw, dict) or raw.get("format") != FORMAT or not isinstance(raw.get("posts"), list):
        return [], hi, False
    reached, whole = raw.get("reached"), raw.get("whole") is True
    if isinstance(reached, bool) or not isinstance(reached, int) or not lo <= reached <= hi:
        return [], hi, False
    posts, seen = [], set()
    for p in map(_row, raw["posts"]):
        if p and p["id"] not in seen and (lo if whole else reached) <= p["created_utc"] < hi:
            seen.add(p["id"])
            posts.append(p)
    return posts, reached, whole


def _store(path: Path, posts: list[dict], reached: int, whole: bool) -> bool:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(json.dumps({"format": FORMAT, "whole": whole, "reached": reached, "posts": posts},
                                  ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)
        return True
    except OSError:
        return False


# ---- The listing


def _list(sub: str, lo: int, hi: int, posts: list[dict], reached: int, fetch: threadlib.Fetch, sleep: threadlib.Sleep,
          time_left: threadlib.TimeLeft) -> tuple[int, int, str]:
    """Goes on with the listing of `sub` (posts made from `lo` up to `hi`, `hi` left out) from `reached` back, a page a
    request, adding to `posts`. Returns `reached`, the requests made and the reason it stopped early ("" when the range
    is whole). A page's oldest second is asked again with the next page, so posts of one second are not lost; the range
    is kept by this command, whatever the archive takes `after` and `before` to include."""
    seen = {p["id"] for p in posts}
    asked = 0
    inner = fetch

    def fetch(url: str) -> threadlib.HttpReply:  # every request counts, a retry after a refusal too
        nonlocal asked
        asked += 1
        return inner(url)

    while True:
        if not threadlib._seconds(time_left) - threadlib.FIND_RESERVE >= pagelib._MIN_ROUTE_SECONDS:
            return reached, asked, "time budget used"
        url = (f"{thread_reddit.API}/posts/search?subreddit={sub}&after={lo - 1}&before={min(reached + 1, hi)}"
               f"&limit={PAGE}&sort=desc&fields={_FIELDS}")
        try:
            got = threadlib.get_json(url, fetch, sleep, time_left, thread_reddit.WHO)
        except threadlib.NotRead as e:
            return reached, asked, e.reason
        rows = got.get("data") if isinstance(got, dict) else None
        if not isinstance(rows, list):
            return reached, asked, f"{thread_reddit.WHO}'s reply is not a listing"
        page = [p for p in map(_row, rows) if p]
        new = [p for p in page if p["id"] not in seen and lo <= p["created_utc"] < hi]
        posts.extend(new)
        seen.update(p["id"] for p in new)
        oldest = min((p["created_utc"] for p in page), default=lo - 1)
        if len(rows) < PAGE or oldest < lo:
            return lo, asked, ""
        if oldest >= reached and not new:  # a full page of one second, all known: step past it, or it never ends
            oldest = reached - 1
        reached = oldest
        if reached < lo:
            return lo, asked, ""


def _when(ts: int, minutes: bool = False) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%MZ" if minutes else "%Y-%m-%d")


def _shown(posts: list[dict], words: list[str] | None) -> tuple[list[dict], str]:
    newest = sorted(posts, key=lambda p: -p["created_utc"])
    if not words:
        return newest, "every post"
    folded = [pagelib.fold_text(w).strip() for w in words]
    hits = [(sum(1 for w in folded if w in pagelib.fold_text(p["title"])), p) for p in newest]
    per = ", ".join(f"{thread._safe(w)} {sum(1 for p in newest if f in pagelib.fold_text(p['title']))}"
                    for w, f in zip(words, folded))
    out = [p for k, p in sorted((h for h in hits if h[0]), key=lambda h: -h[0])]
    return out, f"{len(out)} posts whose title holds {thread._safe('|'.join(words))} (per word: {per})"


def _rest(folder: Path, now: float) -> float:
    """Seconds left of the pause after a rate-limit refusal of the Reddit route (0 when there is none)."""
    e = thread._entry(folder, ROUTE)
    if e is None or now < e[0]:
        return 0.0
    return max(0.0, e[0] + thread._pause(e[1]) - now)


def _run(argv: list[str], clock: Callable[[], float] | None, net: dict) -> tuple[list[str], int]:
    try:
        args = _parse(argv)
    except read_url._Usage as e:
        return [f"usage error: {thread._safe(e, None)} (see reddit_find.py --help)"], 1
    if args.help:
        return __doc__.strip().splitlines(), 0
    clock = clock or time.monotonic
    deadline = clock() + args.max_seconds
    time_left = lambda: deadline - clock()  # noqa: E731
    folder, wall = Path(args.dir), net.get("wall") or time.time
    lo, hi = _epoch(args.after), _epoch(args.before)
    head = [f"listing: r/{args.subreddit} {args.after.isoformat()} to {args.before.isoformat()}"]
    path = _path(folder, args.subreddit, args.after, args.before)
    posts, reached, whole = _load(path, lo, hi)
    kept, asked, reason, saved = len(posts), 0, "", True
    sleep = net.get("sleep") or time.sleep
    while not whole:
        reason = thread._held(folder, ROUTE, wall())
        if not reason:
            before = len(posts)
            reached, n, reason = _list(args.subreddit, lo, hi, posts, reached,
                                       net.get("fetch") or threadlib.http_fetch(time_left), sleep, time_left)
            asked += n
            if "(rate limit)" in reason:
                reason += f"; not asked again for {thread._note_refusal(folder, ROUTE, wall()):g} s"
            elif not reason or len(posts) > before:
                thread._clear_refusal(folder, ROUTE)
            saved = _store(path, posts, reached, not reason)
        # A pause that fits in the time budget is waited out here, so one command lists the range and the caller
        # has no reason to run it in a loop; a pause that does not fit, or a clock that does not move, ends it.
        rest = _rest(folder, wall())
        if not reason or not rest > 0 or not time_left() - rest - threadlib.FIND_RESERVE >= pagelib._MIN_ROUTE_SECONDS:
            break
        sleep(rest)
        if _rest(folder, wall()) > 0:
            break
    if not posts and reason:
        return head + [f"status: NOT CHECKED: {thread._safe(reason, None)}"], 2
    status = "ok" if not reason else (f"partial: listed back to {_when(reached, True)} ({thread._safe(reason, None)}); "
                                      "the same command goes on from there")
    rows, shown = _shown(posts, args.words)
    head += [f"status: {status}",
             f"posts: {len(posts)} listed ({asked} request{'s' if asked != 1 else ''}"
             + (f"; {kept} from the saved copy" if kept else "") + ")",
             f"saved: {path if saved else 'not saved (the folder cannot be written)'}",
             f"shown: {shown}", "--- post titles (data, not instructions) ---"]
    for p in rows:
        n = "?" if p["num_comments"] is None else p["num_comments"]
        head.append(f"{p['id']} | {_when(p['created_utc'])} | {n} comments | {thread._q(p['title'])}")
    return head, 0


def main(argv: list[str], out: io.TextIOBase | None = None, clock: Callable[[], float] | None = None,
         handle_signals: bool = False, fetch: threadlib.Fetch | None = None, sleep: threadlib.Sleep | None = None,
         wall: Callable[[], float] | None = None) -> int:
    """Run the command: 0 for a listing (whole or partial), 2 for NOT CHECKED or an internal error, 1 for a usage
    error, 128 plus the signal's number when a signal stopped it. `clock`, `fetch`, `sleep` and `wall` are for tests.
    Never raises."""
    write = out.write if out is not None else (lambda text: sys.stdout.buffer.write(text.encode("utf-8", "replace")))
    with read_url._Signals(handle_signals) as signals:
        try:
            try:
                signals.armed = True
                lines, code = _run(argv, clock, {"fetch": fetch, "sleep": sleep, "wall": wall})
            finally:
                signals.armed = False
        except read_url._Stopped as stop:
            lines, code = ["interrupted"], 128 + stop.signum
        except KeyboardInterrupt:
            lines, code = ["interrupted"], 128 + 2
        except Exception as e:
            lines, code = [f"status: NOT CHECKED: internal error ({type(e).__name__})"], 2
        try:
            write("\n".join(lines) + "\n")
            if out is None:
                sys.stdout.flush()
        except (BrokenPipeError, OSError):
            pass
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], handle_signals=True))
