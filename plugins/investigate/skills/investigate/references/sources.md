# Sources and tools

Use the specialized route first. General web search fills the gaps. `<skill folder>` is the path given in SKILL.md.

## Which route for which question

| Need | First route | Fallback |
|---|---|---|
| General web: news, articles, blogs | WebSearch (if it is deferred, load it with ToolSearch `select:WebSearch,WebFetch`) or the plugin's Exa search, `mcp__plugin_investigate_exa__web_search_exa` with `query` and `numResults: 8` | the other one |
| Read one page in full | `python3 <skill folder>/scripts/read_url.py "<URL>"` (a page the user saved: `--file PATH`). It prints the read status first, then the page text; it saves the full page (paths on the `size:` line) and tries the fallback routes and an archive copy itself; `--find "WORDS"` searches the saved full copy (for several alternatives, put a vertical bar between them inside the quotes). Read the header first: `status: ok` is a clean read; `ok WITH A WARNING` adds a `warning:` line, so check the text answers your need before citing it; `NOT CHECKED:` means not fetched and names each route's reason (a wall such as `wall: bot check`, or a refusal such as `HTTP 403`); `route: ARCHIVE COPY captured <day>` is an archive copy, never a current fact | for when the script itself fails to start or says it needs a newer Python: WebFetch first (it returns a model summary, not the raw text). If WebFetch reports HTTP 403 or 429, or shows a bot check, login or paywall, treat the page as refused or walled: SKILL.md step 3 applies, and it is never read another way without the user's yes. Only when WebFetch fails for another reason (a timeout, no text) may the Jina reader `curl -s "https://r.jina.ai/<URL>"` (full text) be tried, as the script's own fallback would |
| Library, framework, or API docs | context7, no key needed: `curl -s "https://context7.com/api/v2/libs/search?libraryName=NAME&query=TOPIC"` for the library ID, then `curl -sL "https://context7.com/api/v2/context?libraryId=ID&query=TOPIC&tokens=4000"`. If the user has the context7 MCP, it works too | the official docs page |
| Claude, Claude Code, Anthropic API | official docs as raw markdown: `curl -sL https://code.claude.com/docs/en/<page>.md`; platform.claude.com/docs; the claude-api skill if installed | - |
| GitHub repo facts | `gh api repos/OWNER/REPO` (stars, pushed_at), `gh release list -R OWNER/REPO`, `gh release view TAG -R OWNER/REPO` (release notes, breaking changes), `gh search issues "..." -R OWNER/REPO` (open and closed; `--state` takes only `open` or `closed`), `gh issue view N -R OWNER/REPO`. Needs `gh auth login` | `curl -s https://api.github.com/repos/OWNER/REPO` (no login, 60 requests an hour); the DeepWiki MCP for "how does this repo work", if the user connected it in setup (its tools are named `mcp__deepwiki__*`) |
| Hacker News | `python3 <skill folder>/scripts/hn.py search "..." [--comments] [--since YYYY-MM-DD] [--sort date]`, then read the thread (thread row): `python3 <skill folder>/scripts/thread.py <item URL or ID> [--find WORDS] [--count WORDS]` (WORDS: several split on a vertical bar; the whole tree, saved; a comment ID reads its story) | Exa search with `news.ycombinator.com` in the query |
| Reddit (checked 2026-12) | Find threads: `python3 <skill folder>/scripts/reddit_find.py <subreddit> --after YYYY-MM-DD --before YYYY-MM-DD --words WORDS` (WORDS: several split on a vertical bar; lists the subreddit's posts of the date range through the Arctic Shift archive, one request at a time, saves the listing, and prints the posts whose titles hold one of the words; the same range asked again with other words is answered from the saved copy with no request, so change the words before the dates; after a `partial:` status the same command goes on from where it stopped). Do not list or search the archive with curl: its title search is refused for busy subreddits. Read a thread (thread row): `python3 <skill folder>/scripts/thread.py <thread URL, share link or redd.it link> [--find WORDS] [--count WORDS]` (WORDS: several split on a vertical bar; the whole comment tree through the Arctic Shift archive, saved; it waits and retries once when the archive says to slow down). A `NOT CHECKED: the archive refused (rate limit)` line means the archive did not answer, not that there are no comments. A share link (`reddit.com/r/<sub>/s/<id>`) goes straight to `thread.py`, which finds the post it points to with one request. If it says `share link not resolved`, that is the site's reply: say so, do not call the link blocked, and ask the user for the thread address | none: write "Reddit: not checked" on the Routes line and give the user the thread link |
| YouTube (what a video says, who published it and when) | Needs `yt-dlp`, no login. Find: `yt-dlp "ytsearch5:<words>" --flat-playlist --print "%(id)s - %(title)s - %(channel)s - %(duration)s"`. One video, its facts and subtitles saved as a file: `yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs en --sub-format vtt --no-simulate --print "%(title)s - %(upload_date)s - %(channel)s" -o "%(id)s.%(ext)s" "<video URL>"`, then read the saved `.vtt` file. Use the video's own language code in place of `en` when it is not in English, and never a pattern such as `en.*`: asking for translated tracks is refused (HTTP 429). Automatic captions contain mistakes: say "auto captions" when you quote them. Run it in the task's work folder. Never pass cookies or a browser login: if YouTube asks to sign in or to prove you are not a bot, that video is not checked | a web search for a transcript or a write-up of the video; else "YouTube: not checked" |
| X, LinkedIn, Bilibili, Xiaohongshu, podcasts and other platforms that show little without a login | No route of its own. If the user already has a tool or connector for the platform, you may use it within its own rules. Otherwise search the web with the site name and read the public pages with `read_url.py` | "<platform>: not checked" on the Routes line; never a login |
| Company filings and reported results | the company's investor-relations page and the regulator's filing page, read with `read_url.py` (for a US company: the filing index on sec.gov) | if the regulator's site refuses, the press release or results page on the company's own site, labelled as the company's own statement; else "filings: not checked" |
| Stock prices, company figures | the exchange's or the issuer's own quote page or investor page, read with `read_url.py`, with the price's as-of time stated (it may be delayed) | a major financial data page, named, with its as-of time; else "price: not checked" |
| PyPI downloads | `curl -s https://pypistats.org/api/packages/NAME/recent` | - |
| Local code | Grep, Read, LSP; the graphify skill for a whole-repo map, if installed | - |

## Everyday life, in any country

**Place first.** Work out which country or city the question is about: the place the user names, else where the user said they live or are, else ask in one line when the answer depends on it (law, prices, health services, visas, rents, taxes). Never infer the place from the language of the question: a Turkish question may be about Dubai, an English one about Germany. Say in the answer which place the facts apply to.

**Search in the local language and in English.** Local sources are often only in the local language (Turkish, Arabic, German, ...). Run one search in the local language and one in English, and answer in the language of the question.

**Route by kind of source, not by site.** Every country has the same kinds of source. Find that country's instance with a search such as `<country> official legislation portal`, prefer the official one, and say which one you used.

| Need | First route (find the country's instance) | Fallback |
|---|---|---|
| Law, rules, rights | the official legislation or gazette portal; the relevant ministry or regulator page | a law firm or government explainer page, labeled secondary; the date of the rule matters |
| Official statistics (prices, inflation, rents, population) | the national or city statistics office, latest release | the central bank or ministry that republishes it; never a news article's figure alone |
| Health | the health ministry or public health service, then WHO, NHS or MedlinePlus for general medical facts | none for personal medical decisions: say to ask a doctor or pharmacist |
| Government services, visas, residency | the official government portal and the embassy or consulate page of the country being entered | official airline or travel-advisory pages |
| Consumer complaints, company reputation | the country's complaint platform or consumer body; Trustpilot for international companies | community threads |
| Prices and product comparison | the country's main price-comparison sites and the large local shops | the manufacturer's local store page |
| Local experiences and opinions | the country's main forums and communities, the city's subreddit (Reddit route above), expat forums for expats | Exa search with the place name and topic |
| Travel and places | official tourism and transport sites for facts; forums and reviews for experiences | Exa search |

**Reading pages that block scripts.** Many local sites sit behind a bot check (Cloudflare "Just a moment", captcha). Read the page with `read_url.py` first; it tries the fallback routes and an archive copy itself. If it reports a wall, use another source of the same kind; for a page you need behind `wall: bot check`, SKILL.md step 3 allows one try with the plugin's own plain browser (`read_browser.py`, set up by the user, used only on plain `ok`), and nothing else: no stealth, proxies, solvers or spoofed clients. If it reports a refusal of a page you need, follow SKILL.md step 3: read it through the reading service. Never try to get past the check itself.

**Examples of official sources** (checked 2026-10-30; examples of the pattern, not a complete list). Read them with `read_url.py`; if one refuses, use another source of the same kind and say so.

| Kind | Example instances |
|---|---|
| Law | legislation.gov.uk (UK), eur-lex.europa.eu (EU), uaelegislation.gov.ae (UAE), mevzuat.gov.tr (Turkey) |
| Statistics | ons.gov.uk (UK), destatis.de (Germany), Eurostat (EU), bls.gov (US); Turkish price data is also republished on sbb.gov.tr |
| Health | saglik.gov.tr (Turkey), dha.gov.ae (Dubai), nhs.uk, medlineplus.gov, who.int |
| Government services | u.ae (UAE), gov.uk, turkiye.gov.tr, auswaertiges-amt.de (Germany) |
| Complaints | sikayetvar.com (Turkey), citizensadvice.org.uk (UK), consumerfinance.gov (US), trustpilot.com |
| Prices | akakce.com and cimri.com (Turkey), idealo.de (Germany) |
| Communities | forum.donanimhaber.com, technopat.net/sosyal and eksisozluk.com (Turkey), expatwoman.com (UAE), r/dubai via the Reddit route |

## Known blocks and fixes (checked 2026-10)

- Reddit (checked 2026-12): the login-free route works: the Arctic Shift post search finds threads and its comment tree reads them, as in the table. Exa search no longer returns reddit.com results (0 of 12 searches on 2026-11-27, 0 Reddit URLs in 109 result lists on 2026-12-02), Exa fetch of Reddit threads is dead (SOURCE_NOT_AVAILABLE on 3 of 3 on 2026-12-02), and WebSearch cannot search reddit.com. Direct access is blocked: scripts without a login get 403 on `.json`, RSS and Jina; old.reddit redirects to a login. Reddit stops new public API requests on 2026-10-31, ends RSS on 2026-11-13, and ends public API access in March 2027, so this route may degrade.
- Arctic Shift (measured 2026-12-01): the listing of a subreddit by date range works, about 100 posts a request (`reddit_find.py`); the archive's own title-word search answers "Timeout. Maybe slow down a bit" for busy subreddits (8 of 9 tries, 2026-12-17), which its notes call not supported there, so the finder does not use it; searches without a subreddit fail. Its comment tree works. Scores of posts newer than about a day and a half are not final. PullPush refuses agents, Redlib mirrors need a browser proof-of-work check, and the Wayback Machine rarely has a thread: don't use them.
- Exa without a key has a rate limit. If Exa answers with a rate-limit error, switch to WebSearch for searches, say so on the Routes line, and tell the user in one line that a free Exa key (set with `/investigate:investigate setup`) lifts the limit.
- Save long command output to a file and read the file. Cutting it with `head` hides results, and re-running costs another slow call. `read_url.py` already saves the full copy: read the saved file or use `--find` instead of cutting.
- `thread.py` given a Hacker News comment ID reads its whole story and names the comment's place.
- Search engines mix up words with several meanings. Add a context word ("python poetry", not "poetry").
- sec.gov refuses plain fetches ("Undeclared Automated Tool"). When `read_url.py` reports that refusal, use the company's own results release, labelled as the company's statement, or write "filings: not checked" (the reader reports it as a wall, so the reading-service offer in SKILL.md step 3 does not apply). Never put the user's name or email in a User-Agent to get in.
- WebSearch can't search reddit.com, reuters.com, apnews.com, ft.com, wsj.com, or barrons.com (domain error). For independent news confirmation, search without a domain filter (CNBC and others come through), or read a known article URL with `read_url.py`; if the site refuses, use another outlet.
- HN Algolia needs URL-encoded parameters. hn.py does this. Percent-encode non-ASCII letters (ş, ğ, İ, é, Arabic script) in any URL you build by hand (Python's `urllib.parse.quote` does it).
- Unix time to a date: `date -r SECONDS +%F` on macOS, `date -d @SECONDS +%F` on Linux.
- Shells: macOS has no `timeout` command. In zsh an unquoted word that starts with `=` fails (write `echo '---'`) and an unquoted `$var` is not split into words (use an array, or one value per variable). If `ls` or `grep` are aliased to other tools, write `command ls` and `command grep`.

## Source quality

Primary (official docs, filings, release notes, the person's own post) > reputable secondary (major press, known experts) > forums and blogs (good for experience, weak for facts) > SEO pages, AI summaries, and undated pages (use these only to find the primary source).

For community opinion, say how many threads or comments you read and which way the sample leans. HN and Reddit lean toward enthusiasts, and a vendor's case study may come from a partner.
