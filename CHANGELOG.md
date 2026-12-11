# Changelog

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
