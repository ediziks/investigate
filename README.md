# investigate

**A research skill for Claude Code.** It investigates a question across several sources, checks claims against the pages it opened, reads what people report in community threads, and tells you how sure it is and what it could not check.

> Preview release (1.1.0 previews). It works, it is measured, and it has known limits. They are listed below.



## What you get

- **Sourced answers.** Every number, quote and date comes from a page that was opened in that run, with the link and the page's own date.
- **Four kinds of answer:** a report, a fact check, a comparison, or a plain-words explanation.
- **Any country, any language.** It works out which place the question is about, looks for that country's official sources and local communities, and answers in the language of the question.
- **Honest gaps.** "Not found", "could not be checked" and "does not exist" are three different statements. Each answer ends with the routes it used and the ones that failed.
- **A page reader that says what it read.** Tables, dates and PDFs are kept; a refused page is reported as refused, never as empty; an archive copy is labelled as old.

## Install

In Claude Code:

```text
/plugin marketplace add ediziks/investigate
/plugin install investigate@investigate-tools
```

Or from a terminal:

```sh
claude plugin marketplace add ediziks/investigate
claude plugin install investigate@investigate-tools
```

Or run [`install.sh`](install.sh), which does the same two steps.

Restart Claude Code, then run `/investigate:investigate setup`. Setup checks which tools are present, asks before every install, and changes nothing without your OK.

The command reads `/investigate:investigate` because Claude Code names a plugin's skill as `plugin:skill`.

**Needs:** Claude Code on macOS or Linux. Python 3.11 or newer for the page reader. The Python that comes with macOS is older: install a newer one, for example `brew install python`. With an older Python the skill still works and reads pages through a fallback route. For PDFs: `pdftotext` (the poppler package); without it a PDF is reported as not read. Everything else is optional.

## Use

```text
/investigate:investigate is it true that <claim>?
/investigate:investigate <product A> or <product B> for <your use>?
/investigate:investigate quick <question>        short answer, best source per part
/investigate:investigate deep <question>         early stage: several researchers and an independent checker; takes much longer
/investigate:investigate setup                   check and connect tools
/investigate:investigate report                  build a problem report you can review and send
```

Claude also starts it by itself when you ask it to research, fact-check, compare or explain something in depth.

## Side by side: one example

**The question:** "People often say the average person swallows eight spiders a year in their sleep. Is that true, and where does the claim actually come from?"

Both answers said it is false, and both said the usual story of where it came from is probably invented. They differ on who showed that.

**Plain Claude Code** (14 seconds, no sources):

> **That origin story appears to be invented too.** In 2014 a writer for *Scientific American* tried to track it down and found:
> - no evidence of the Holst article or of Lisa Holst herself;
> - that the 1954 book (*Insect Facts and Folklore*) doesn't contain the spider claim.

**investigate** (76 seconds, four sources):

> Mental Floss found no trace of the columnist, the column or the magazine outside retellings of this story. When a blogger asked the Library of Congress, it had no record of the magazine. "The story about how the story got made up may itself be made up."

**A blind checker,** who saw the two only as "A" and "B" (plain Claude's was B) and opened the sources itself:

> Answer B reaches the right overall conclusion, but it gets the origin evidence wrong: it credits the debunk to a Scientific American article that never mentions Holst. It also gives no sources, so a reader can't verify anything.

Plain Claude's answer reads well and is wrong in a way you would not notice without checking. That is the case this plugin is for.

It is not always better. Seven such pairs, with the full answers and the checkers' reports, are in [examples/](examples/). The checker preferred the plugin on six and plain Claude on one, an explanation of how HTTPS works. The plugin took 2 to 10 times as long. This is a showcase with one run per side, not a measurement; the measured results follow.

## What we measured

We publish the results that do not flatter the skill too.

| Test | Result | Notes |
|---|---|---|
| 60 questions of the kind it was built for (current facts, local rules, product details, community opinion), 3 runs each, against plain Claude Code | Coverage of what was asked: **+18.6 points** (95% interval 4.4 to 32.8). Short factual answers correct: **94% against 74%** (+20 points, 95% interval 6 to 34) | Cost about twice that of plain Claude Code. Measured November 2026 on version 1.0 |
| Answers with at least one wrong fact, same test | 28% against 39% | **Not a proven difference:** the interval includes zero |
| 16 broad, encyclopedia-style research questions from an outside benchmark (DRBench Pro) | **Plain Claude covered more** of the expected points; errors were about equal and rare for both | On topics the model already knows well, the skill spends effort on sources and writes shorter answers. December 2026 |
| Page reader on 40 saved real pages | 180 of 199 facts read exactly, against 169 for a plain read | December 2026 |

How these were measured: questions drawn from real use of the skill and from public question sets, answer keys written before the runs, graded by a separate model judge. The 60-question test ran on version 1.0, which still had some routes that are removed now. The 40 pages for the reader test were saved from earlier research runs.

What this means: use it for questions where being current, sourced and checked matters. For a broad overview of a well-known topic, plain Claude is as good or better today. Closing that gap is the next version's main goal.

## What the plugin runs, sends and fetches

**It has no analytics and no telemetry.** It sends nothing about you or your questions to its authors. A research run contacts only what the research needs:

- **Web search and pages:** Claude Code's own WebSearch and WebFetch, and the pages you ask about, fetched directly by the bundled reader.
- **Reading service:** `r.jina.ai` as a fallback for pages the direct fetch cannot read. The page address goes to that service.
- **Optional, only if you set it up:** the GitHub command line (`gh`), which uses your GitHub login for GitHub requests and raises the request limit. If you already have a tool or connector for some platform, the skill may use it. If the `mcporter` tool is on your machine with its own configuration, the reader can also ask the Parallel and Exa services for a page; otherwise those routes are skipped.
- **Archive copies:** the Internet Archive, when the live page cannot be read. The copy is labelled with its date.
- **Community threads:** the Hacker News search API (Algolia) and the Arctic Shift archive of Reddit. No Reddit login is used and none is asked for. X, LinkedIn and similar platforms have no route of their own: the skill reads what is public and says "not checked" for the rest. It never logs in anywhere for you.
- **YouTube:** search and subtitles through `yt-dlp`, if you have it installed. No login.
- **Developer facts:** the GitHub API (through `gh` if you are logged in, else anonymously), context7 for library docs, pypistats.
- **Bundled connectors:** Exa search (works without a key; a free key raises its limit) and DeepWiki (explanations of public GitHub repositories). Both are remote services; nothing is installed for them.
- **Code during a run:** to answer some questions the skill may run small programs or install a package inside a temporary work folder, and it says so in the answer. Anything outside that folder, global installs and settings changes need your yes.
- **Scripts it runs:** the Python and shell scripts in `plugins/investigate/skills/investigate/scripts/`. They are plain source; read them.

It never tries to get past a bot check, a captcha, a login wall or a paywall. A page that refuses is reported as "not checked".

More in [Privacy](PRIVACY.md).

## Reporting a problem

`/investigate:investigate report` builds a short report on your machine: versions, which optional tools are present, and counts of page reads by route and outcome. It contains **no question, no answer, no page address and no site name** unless you add them. It shows you the whole text and a link that opens a pre-filled GitHub issue. Nothing is sent until you press submit yourself, and a GitHub issue is public.

Reports are how the route table stays alive: sites change and routes break. Every report is read, and fixes that come from reports will be listed in the [changelog](CHANGELOG.md) with their issue numbers.

## Limits

- It costs more time and usage than a plain question: several searches and page reads per answer.
- Routes break. Reddit can be read only through a public archive that lags about an hour; some sites refuse every reader.
- It is not a doctor, a lawyer or a financial adviser. It shows sources and how sure it is; decisions are yours.
- iOS and the web version of Claude Code do not load plugins installed this way.

## Licence

MIT. See [LICENSE](LICENSE).
