# Changelog

## 1.1.0-preview.15 (2026-12-28)

- Reddit and Hacker News threads have their own reader, `thread.py`. It reads the whole comment tree, saves it, shows each comment's place in the discussion, and counts how many comments use a word, so an answer can say "14 of 212 comments" instead of "many". Reddit links, share links, `redd.it` links and Hacker News links all work.
- `reddit_find.py` finds Reddit threads: it lists a subreddit's posts of a date range through the Arctic Shift archive and prints the ones whose titles hold your words. The listing is saved, so asking again with other words sends no request. When the archive asks to slow down, both scripts pause instead of asking again. The archive had server trouble in the last week of December; while it is down, answers say "Reddit: not checked".
- Python 3.9 is enough now, the version of the `python3` that comes with Apple's developer tools on macOS. The scripts needed 3.11 before: on a Mac without a newer Python the reader did not start, and pages were read through the simpler fallback.
- Browser fallback: a page is no longer refused because one of its trackers is blocked by your network's DNS (an ad blocker or a VPN's filter). A blocked name was taken for a private address. Private and local addresses are still never loaded.
- Unattended runs (`claude -p`, scripts): a finished answer with sources may end on its closing offer. The stop hook used to take that for a question and made Claude write the answer again. A run that ends on a real question, or without any source link, is still asked once to finish.
- Page copies stay out of your project: in a project folder the skill now tells the readers to save into a temporary work folder.
- Tests: about 1,650, now run on Python 3.9 and the latest Python. SECURITY.md: the scanner table is updated for this release.

## 1.1.0-preview.14 (2026-12-13)

- Unattended runs end with an answer: a stop hook (`stop_guard.py`) asks Claude once to finish when a `claude -p` or scripted run would end with no answer, on a question, or waiting for a background task. It never blocks an interactive chat; `INVESTIGATE_UNATTENDED=0` turns it off.
- Reading service always on for plain refusals: a page that refuses automated reads with a bare HTTP 403 or 429, and matters to the answer, is read through the reading service (Jina) without a separate yes, and the answer labels that source. Pages with a bot check, captcha, login or paywall are still never sent there. README and PRIVACY updated to match.
- Browser fallback (optional, set up once): `browser_setup.py` installs Playwright and Chromium's headless shell (about 400 to 500 MB) into one cache folder after the user's yes. A page that shows a bot check then gets one plain load in that browser (its own user agent, no stealth, no clicks, no solvers, private addresses refused); if the wall is still there, the page stays "not checked". README, PRIVACY and setup updated.
- Reader safety: the page reader and the first-reply check refuse private and local network addresses, at the start and on every redirect, and connect only to the address they checked (no DNS rebinding). Direct reads use no environment or system proxy; the reading service and the archive still do, so on a proxy-only network those two keep working.
- Short pages: a very small page is held as a "short page" while the other routes are tried; its own text is used, with a warning, only if they all fail. Block, consent, error and maintenance pages fall back as before.
- Image alt text is kept in the page text as "[image: …]".
- The page converter no longer has a test-only option to load a converter from a file.
- SECURITY.md: the scanner table is updated for this release (ten HIGH findings in four kinds, each with the code it points at), and the test count is about 1,450.

## 1.1.0-preview.13 (2026-12-13)

- Tests: a looser time bound for one speed test (scanning an 8 MB page for dates), which took just over 4 seconds on Windows with Python 3.11. No change to the plugin itself.

## 1.1.0-preview.12 (2026-12-13)

- Windows: the page reader and the other shipped scripts now run on Windows. The worker that converts a page runs in its own process group there too and is stopped with its child processes when time or memory runs out; saved page files (`--file`) are read; output is written as UTF-8 so non-English pages do not fail on a Windows console.
- CI: the tests run on Windows as well as Linux and macOS, with Python 3.11 and the latest Python on each; every job stops after 5 minutes at most.
- README: the optional tools (Python 3.11+, pdftotext, gh, yt-dlp) are now marked as recommended for the best results, with what each one opens; DeepWiki, an Exa key and mcporter are listed as extras.
- README: on Windows, install Python with the Python install manager, which provides the `python3` command. The plugin as a whole has not been tried in Claude Code on Linux or Windows yet.

## 1.1.0-preview.11 (2026-12-12)

- Tests and CI: about 1,260 tests of the shipped scripts are now in the repository (`tests/`, run with `python -m pytest`) and run on Linux and macOS on every change, together with a check of the old-Python fallback and strict validation of the plugin and marketplace files. A Windows job shows what still breaks there without failing the run. The saved third-party pages some tests use are not published; those tests skip.
- Dependabot keeps the CI's pinned actions current.
- README: a CI badge and a "Check it before you install" section. SECURITY.md: GitHub code scanning (CodeQL) runs on every push.

## 1.1.0-preview.10 (2026-12-12)

- README: a plainer opening line with the headline result, and a "Questions people ask" section (what it is, how it differs from Claude Code's own web search, cost, data, safety, why it is not in Anthropic's directory, systems).

## 1.1.0-preview.9 (2026-12-12)

- The reading-service read is its own script, `read_service.py`, outside the skill's pre-approved commands, so Claude Code asks you before it runs. It counts a page as read only on a plain `ok`; `ok WITH A WARNING` (for example a redirect to a login page) stays "not checked".
- Refusals stay refusals: a 403 or 429 whose page breaks off, or arrives too slowly, is no longer treated as a bare refusal or a timeout, and the reader never turns to a service on its own after a refusal. Slow challenge replies count as walls. A cut 404 or 410 now counts as gone instead of a timeout.
- On an old Python, Claude reads pages with its own WebFetch first; a refusal or wall there is treated as one.
- The Python version guard finds any `python3.N` of 3.11 or newer that really starts (Python 3.15 included; pyenv shims of an unselected version are skipped).
- Setup's fixes for Python and `yt-dlp` work on current Linux distributions; the tool check no longer counts a blocked reading service as working.
- The reader passes only the one environment variable it needs to its child process, instead of a copy of the whole environment.
- The Exa connector uses its fixed address, with the optional key sent as a header; plugin.json drops the unused `network` field.
- SECURITY.md also reports what Anthropic's plugin directory check says, and why the plugin is not listed there.

## 1.1.0-preview.8 (2026-12-12)

- Wording: the README says where the plugin is tested (macOS), that Linux should work but is untested and Windows is not supported yet; that the optional tools make answers more complete, and that the 15 side-by-side examples were produced with them present.
- SECURITY.md no longer promises fixed response times: this is a one-person side project, and reports are answered as soon as possible.

## 1.1.0-preview.7 (2026-12-12)

- DeepWiki is no longer bundled: setup offers to connect it, and connects it only on your yes. Exa search stays bundled.
- The README inside the plugin folder, which is what an install gets, now says what the plugin runs, sends and fetches, where it works (Claude Code on macOS and Linux), three example prompts, and its context cost.
- Setup's optional allow rules now cover only the plugin's own two reading scripts. The earlier examples for `curl` and `gh` matched any extra flags, which could write or upload files or act with your GitHub login.
- New [SECURITY.md](SECURITY.md): how to report a security problem privately, and what a skill security scanner reports about the plugin, finding by finding.

## 1.1.0-preview.6 (2026-12-12)

- Wording only: the README, the plugin description and the marketplace description call investigate a plugin throughout, and the README says what the plugin contains (a skill, a page reader and two connectors) and what the Routes line at the end of an answer means.

## 1.1.0-preview.5 (2026-12-12)

- Optional reading service for a page that refused automated reads with a bare HTTP 403 or 429: when the answer depends on it, the skill offers to try it through Jina and does so only on your yes, with a new reader mode (`read_url.py --service jina`) that checks the service's reply for the site's own errors, captchas and walls before anything is used. This partly reverses preview.4's "no reading service after a refusal". Never for bot checks, captchas, login walls or paywalls, and never in unattended runs or runs started by another agent.
- The page reader now treats any 403 or 429 reply that carries a page as a wall, not as a plain refusal.
- Examples: fifteen questions now, with a results table in the README and on the examples page. Questions 1 to 7 were checked again with the same neutral instructions as the new ones; the tables count those checks, and the first checks and every checker's instructions stay published. The first checks of questions 1 to 7 were renamed (`check.md` became `check-first.md`, `check-1.md` and `check-2.md` became `check-first-1.md` and `check-first-2.md`); `check.md` now holds the counted re-check.

## 1.1.0-preview.4 (2026-12-11)

- Side-by-side examples: seven questions answered by the plugin and by plain Claude Code, with the full answers and blind check reports ([examples/](examples/)), and one worked example in the README.
- Removed, to keep the plugin a general research tool with no logins and nothing installed behind your back: the stock-price connector and its `uv` helper, the US filings tool, the paid market-data route, the Jira route, the logged-in Reddit route and the third-party tool for logged-in platforms. YouTube now goes through `yt-dlp` directly.
- The skill no longer sends a page that refused through a reading service.
- The README marks deep mode as early stage.

## 1.1.0-preview.3 (2026-12-11)

- Answers no longer end with a pointer to the report command. It appeared whenever any route failed, which is most runs, and read as tooling text. The report command is described in the README.

## 1.1.0-preview.2 (2026-12-11)

- The tool check no longer reports the reading service as failed when the service only blocks its test page for a while.
- The comment on the report link's length limit now records the measurement behind it.

## 1.1.0-preview.1 (2026-12-10)

First public release, as a preview.

- New page reader (`scripts/read_url.py`): prints the read status first, saves the full page, tries fallback routes and an archive copy by itself, and searches the saved copy with `--find`. A failed read is recorded with its reason.
- New `scripts/first_reply.py`: says where a share link points with one request, without following the redirect.
- Reddit: threads are found and read through the Arctic Shift archive, with no login. No logged-in Reddit route is offered.
- A run that nobody can answer (started by a script or by another agent) never ends on a question.
- Deep-mode helpers: no personal data in any request, and never an attempt to get past a bot check.
- New report mode `/investigate:investigate report`: a local summary that you review and submit yourself as a public issue. The plugin sends nothing.
- The tool check reports when Python is older than the page reader needs, and whether `pdftotext` is present.

## 1.0.0 (2026-10-30)

First version, shared privately.

- Bundled keyless routes: Exa search and fetch, DeepWiki, yfinance. Optional Exa key through plugin options.
- Library docs through context7's keyless interface.
- Answers in the language of the question, kept as plain as the content allows.
- Country-agnostic everyday routes: place first, local-language plus English search, kinds of source that exist in every country.
- Setup mode with a tool check: installs only with your OK and guides the routes that need an account.
