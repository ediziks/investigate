# Changelog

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
