# Investigate

A Claude Code plugin for research and fact-checking, with answers checked against their sources. Ask it to research, fact-check, compare or explain something: it investigates the question across several sources, checks claims against the pages it opened, reads what people report in community threads, and tells you how sure it is and what it could not check. Every number, quote and date in an answer comes from a page opened in that run, with the link and the page's own date.

**Works in Claude Code** (terminal, IDE and the desktop app's Code tab). Used daily on macOS; its scripts are tested on macOS, Linux and Windows, but the plugin as a whole has not been tried in Claude Code on Linux or Windows yet. On Windows, install Python with the Python install manager, which provides the `python3` command the plugin calls. The page reader needs Python 3.11 or newer; with an older Python it falls back to a simpler reader. It is not built for claude.ai chat or Cowork, where its scripts cannot run.

## Install

Install it from Claude Code's plugin manager: the steps are in the [main README](https://github.com/ediziks/investigate#install). Then run `/investigate:investigate setup` once: it checks which optional tools are present, asks before every install, and changes nothing without your yes. The plugin works without the optional tools, but they are recommended for the best results: Python 3.11 or newer for the full page reader, `pdftotext` for PDFs, `gh` (logged in) for GitHub at your own request limit, and `yt-dlp` for YouTube subtitles; without them those sources are marked "not checked" or read with tight limits. DeepWiki, an Exa key and a configured `mcporter` add further routes.

## Try it

```text
/investigate:investigate is it true that we swallow eight spiders a year in our sleep?
/investigate:investigate how long is a Let's Encrypt certificate valid now, and why did that change?
/investigate:investigate quick what do Framework Laptop 13 owners report about its reliability?
```

Claude also starts it on its own when you ask it to research or fact-check something in depth. `/investigate:investigate report` builds a problem report on your machine that you review and submit yourself.

## What it runs, sends and fetches

It has no analytics and no telemetry, and sends nothing about you or your questions to its authors. A research run contacts only what the research needs:

- **Web search and pages:** Claude Code's own WebSearch and WebFetch, and the pages a question needs, fetched directly by the bundled reader.
- **Reading service:** `r.jina.ai`, as a fallback for pages the direct fetch cannot read, and for a page that refuses automated reads with a bare HTTP 403 or 429 (never one that shows a bot check, captcha, login or paywall). The page address goes to that service, without a separate question each time; the answer labels such a source.
- **Browser fallback (optional):** only if you say yes in setup, Playwright and Chromium's headless shell (about 400 to 500 MB) go into one folder in your cache folder, nothing global. A page that shows a bot check then gets one plain load there, with the browser's own user agent and no stealth or solvers; if the wall is still there, it stays "not checked".
- **Archive copies:** the Internet Archive, when the live page cannot be read.
- **Community threads:** the Hacker News search API (Algolia) and the Arctic Shift archive of Reddit, with no login.
- **YouTube:** search and subtitles through `yt-dlp`, if you have it installed.
- **Developer facts:** the GitHub API (through `gh` if you are logged in, else anonymously), context7, pypistats.
- **Bundled connector:** Exa search, a remote service (works without a key; an optional key raises its limit). Setup can also connect DeepWiki, only if you say yes.
- **Optional, only if present:** `gh` with your GitHub login; the `mcporter` tool with its own configuration, through which the reader can also ask the Parallel and Exa services for a page.
- **Local programs it may start:** Python for its own scripts; `pdftotext` and `pdfinfo` for PDFs, `yt-dlp` for YouTube, `gh` and `mcporter` when you have them; `ps` to watch the page converter's memory; `claude --version` when you build a problem report; `curl` for some reads; and, after your yes, the install commands setup suggests.
- **Code during a run:** to answer some questions it may run small programs or install a package inside a temporary work folder, and says so in the answer. Anything outside that folder, global installs and settings changes need your yes.
- **Scripts:** the Python and shell scripts in `skills/investigate/scripts/`, plain source you can read.

It never tries to get past a bot check, a captcha, a login wall or a paywall.

**Context cost:** about 250 tokens in every session (the skill's name and description), and about 4,300 when the skill runs (measured with `claude plugin details`).

Full documentation, the side-by-side results against plain Claude Code and the known limits: https://github.com/ediziks/investigate. Privacy: https://github.com/ediziks/investigate/blob/main/PRIVACY.md. Security reports, and what security scanners say about this plugin: https://github.com/ediziks/investigate/blob/main/SECURITY.md.
