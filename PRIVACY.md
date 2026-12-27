# Privacy

The investigate plugin has no analytics and no telemetry. Its authors receive nothing about you, your questions or your answers.

## What leaves your machine during a research run

Only what the research itself needs, and only to the services listed in the [README](README.md#what-the-plugin-runs-sends-and-fetches):

- search queries, to Claude Code's own web search and to the Exa search service that comes with the plugin;
- the addresses of pages it reads, to those sites, to the `r.jina.ai` reading service when a direct read fails or a page refuses automated reads with a bare HTTP 403 or 429 (automatically, without a separate question; never for a page that shows a bot check, captcha, login or paywall), and to the Internet Archive when it looks for an older copy;
- thread and repository lookups, to the Hacker News search API, the Arctic Shift archive of Reddit, GitHub, context7, pypistats and, if you connected it in setup, DeepWiki;
- YouTube searches and video addresses, to YouTube, when you have `yt-dlp` installed;
- page addresses, to the Parallel and Exa reading services, only if you have the `mcporter` tool set up for them yourself.
- nothing extra for the browser fallback, if you set it up: a page is loaded from your machine, so its address goes only to that site and the sites the page loads from. Setting it up downloads Playwright from PyPI and Chromium's headless shell from Playwright's download servers, once.

On your machine, the plugin's stop hook reads one field (`entrypoint`) of the current session's transcript to tell an unattended run from a chat. It reads nothing else from it, and nothing leaves your machine.

These services have their own privacy terms. By itself the plugin sends them no name, email address or account identifier of yours, and it never puts personal data in a request header.

One optional route that you set up yourself is different, and setup tells you so before you agree: the GitHub command line (`gh`) uses your GitHub login for GitHub requests.

## What stays on your machine

Pages and discussion threads the readers saved, their index of reads, and any report you build. They are plain files in the folder you worked in, or in a temporary work folder when you worked in a project. A deep run also keeps its notes in a folder under `~/research/`. Delete them whenever you like.

## Reports

`/investigate:investigate report` builds a text on your machine and shows it to you. It contains versions, which optional tools are present, and counts of page reads. It contains no question, no answer, no page address and no site name unless you add them. Nothing is sent by the plugin. If you choose to submit it, you do so yourself as a public GitHub issue, under GitHub's own terms.

## Contact

Open an issue in this repository.
