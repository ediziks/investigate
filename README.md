# investigate

[![CI](https://github.com/ediziks/investigate/actions/workflows/ci.yml/badge.svg)](https://github.com/ediziks/investigate/actions/workflows/ci.yml)

**A Claude Code plugin for research and fact-checking, with answers checked against their sources.** It investigates a question across several sources, checks each number, quote and date against the page it came from, reads what people report in community threads (Reddit, Hacker News), and tells you how sure it is and what it could not check.

In 15 questions answered side by side and checked blind, the checker preferred its answers over plain Claude Code's on 14 (the checks split on the 15th), and found 5 wrong claims in its answers against 9 in plain Claude's, at about 3 times the cost. [The results and every answer](#plugin-against-plain-claude-code-15-questions).

> Preview release (1.1.0 previews). It works, it is measured, and it has known limits. They are listed below.



## What you get

- **What you install:** one plugin with three parts. A skill (the research method Claude follows when you ask it to investigate something), a page reader (Python scripts that fetch and convert pages), and one connector (Exa search). Setup can also connect DeepWiki, if you want it. This README calls the whole package "the plugin".
- **Sourced answers.** Every number, quote and date comes from a page that was opened in that run, with the link and the page's own date.
- **Four kinds of answer:** a report, a fact check, a comparison, or a plain-words explanation.
- **Any country, any language.** It works out which place the question is about, looks for that country's official sources and local communities, and answers in the language of the question.
- **Honest gaps.** "Not found", "could not be checked" and "does not exist" are three different statements. Each answer ends with a Routes line: the ways it tried to reach sources (web search, a direct page read, an archive copy, a community archive and so on), which worked and which failed.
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

The command reads `/investigate:investigate` because Claude Code names a plugin's skill as `plugin:skill`, and here both are called investigate.

**Needs:** Claude Code. Used daily on macOS. The scripts' tests pass on macOS, Linux and Windows on every change, but the plugin as a whole has not been tried in Claude Code on Linux or Windows yet. On Windows, install Python with the Python install manager (python.org or the Microsoft Store): it provides the `python3` command the plugin calls, which the older python.org installer does not. Python 3.11 or newer for the page reader. The Python that comes with macOS is older: install a newer one, for example `brew install python`. With an older Python the plugin still works and reads pages through a fallback route. The tools below are optional: the plugin works without them.

**Recommended for the best results.** Each of these opens a kind of source that is otherwise marked "not checked" or read with tight limits; `setup` offers to install them and asks first:

- Python 3.11 or newer: the full page reader (older Python uses a simpler fallback).
- `pdftotext` (the poppler package): PDFs such as reports, filings and papers.
- `gh`, logged in: GitHub issues, pull requests and releases at your own request limit (without it: anonymous, 60 requests an hour).
- `yt-dlp`: YouTube subtitles.

**Extras:** the browser fallback (set up once, about 400 to 500 MB) gives a page that shows a bot check one plain load in a headless browser; DeepWiki explains how a GitHub project works; a free Exa key raises the search limit; `mcporter`, set up for Exa and Parallel, gives the page reader two more fallback services.

The 15 side-by-side examples below were produced with all of these present (gh logged in, pdftotext, yt-dlp, and mcporter configured for Exa and Parallel); we have not measured a run without them.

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

## Plugin against plain Claude Code: 15 questions

Each question was answered once by the plugin and once by plain Claude Code, with the same model and the same setup. A separate checker with no stake in the result then compared the two blind, as "A" and "B", and checked their claims against sources it opened itself. **Accuracy** is the share of the claims it could check that it confirmed. The questions were chosen to show where the plugin should help, so this is a showcase, not a measurement; the measured results are [further down](#what-we-measured).

<!-- table:short:start -->
| Question | Checker preferred | Accuracy (investigate / plain) | Wrong claims (inv. / plain) | Cost (inv. / plain) | Details |
|---|---|---|---|---|---|
| How long a robot vacuum lasts | investigate | 100% / 50% | 0 / 0 | $0.68 / $0.19 | [compare](examples/9-robot-vacuum/compare.md) |
| Tesla Model 3 battery loss | investigate | 92% / 56% | 0 / 2 | $1.78 / $0.42 | [compare](examples/4-tesla-battery-loss/compare.md) |
| Do AI crawlers read llms.txt? | investigate | 92% / 71% | 1 / 1 | $1.10 / $0.55 | [compare](examples/6-llms-txt/compare.md) |
| How often people check their phones | investigate | 100% / 79% | 0 / 1 | $1.31 / $0.22 | [compare](examples/8-phone-checks/compare.md) |
| EV charging cost in the Netherlands | investigate | 94% / 77% | 0 / 1 | $1.04 / $0.46 | [compare](examples/15-ev-charging-netherlands/compare.md) |
| How HTTPS certificates work | investigate | 100% / 85% | 0 / 0 | $0.56 / $0.19 | [compare](examples/5-https-certificates/compare.md) |
| Highest US state minimum wages | investigate | 100% / 85% | 0 / 1 | $0.88 / $0.34 | [compare](examples/13-us-minimum-wage/compare.md) |
| Do we swallow eight spiders a year? | investigate | 83% / 73% | 0 / 2 | $0.82 / $0.17 | [compare](examples/1-spiders-myth/compare.md) |
| Power banks on flights | investigate | 92% / 84% | 1 / 0 | $2.70 / $0.54 | [compare](examples/3-power-banks-on-flights/compare.md) |
| Let's Encrypt certificate lifetime | investigate | 100% / 94% | 0 / 0 | $0.52 / $0.34 | [compare](examples/11-letsencrypt-lifetime/compare.md) |
| Does creatine cause hair loss? | investigate | 96% / 94% | 0 / 0 | $0.96 / $0.21 | [compare](examples/10-creatine-hair-loss/compare.md) |
| Safe caffeine limits (EFSA, FDA, NHS) | investigate | 89% / 92% | 1 / 1 | $0.89 / $0.18 | [compare](examples/2-caffeine-limits/compare.md) |
| Euro-area inflation now | investigate; neither had a wrong claim | 95% / 100% | 0 / 0 | $0.66 / $0.37 | [compare](examples/7-euro-inflation/compare.md) |
| Framework Laptop 13 reliability | investigate, narrowly | 78% / 88% | 1 / 0 | $1.46 / $0.43 | [compare](examples/14-framework-reliability/compare.md) |
| Fastest-growing languages (GitHub Octoverse) | split: plain Claude in one check, investigate in the other | 88% / 100% | 1 / 0 | $0.66 / $0.34 | [compare](examples/12-octoverse-languages/compare.md) |

**Across all 15:** the checker preferred investigate on 14 and plain Claude on none; the checks split on 1. Investigate's accuracy was higher on 11, equal on 0 and lower on 4. Wrong claims: 5 in investigate's answers, 9 in plain Claude's. Cost: $16.02 against $4.95 (about 3.2 times); time: 30 minutes against 7 (about 4.3 times).
<!-- table:short:end -->

Read it with two things in mind. The checker's instructions ask how well each answer says what its figures rest on, and that is what the plugin is built for. And on explaining a topic (question 5, HTTPS), plain Claude gave the smoother lesson: a first check with a different brief preferred it. Every answer, every check and the checkers' instructions are in [examples/](examples/), with [the full table](examples/README.md#all-15-questions).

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

> Answer B reaches the same overall conclusion and reads more easily. But it credits its central origin evidence to a Scientific American article that never discusses the origin, gets the book's title wrong, and adds an unsourced sleep-lab argument.

The same checker on the plugin's answer (A):

> Answer A is accurate but out of date on the origin: it treats as "inference" and "disputed" things that Snopes itself appears to have settled in 2021.

Plain Claude's answer reads well and is wrong in a way you would not notice without checking. That is the case this plugin is for.

<details>
<summary>Full answer: plain Claude Code (303 words)</summary>

**No, it isn't true.** The story of where it came from turns out to be shaky as well.

### Why it doesn't happen
- **Spiders avoid sleeping people.** A sleeping person breathes, has a heartbeat, snores and moves. Spiders pick up vibrations very well and read all of that as a large animal, which they avoid.
- **A mouth isn't attractive to them.** It's warm, damp and has air moving in and out. That's nothing a spider wants to crawl toward.
- **Experts dismiss it.** Arachnologists such as Rod Crawford of the Burke Museum in Seattle say that swallowing a spider in your sleep is possible but very rare, nowhere near eight a year. If it were common, sleep labs and sleep researchers would see it, and they don't report it.

### Where the claim supposedly came from
The usual origin story, spread widely by Snopes and others from the early 2000s, goes like this:

- In 1993 a columnist named **Lisa Holst** wrote a *PC Professional* article about how easily people believe "facts" they read online.
- To prove her point, she listed made-up facts, including the eight spiders, and took them from a 1954 book on insect folklore.
- The made-up "fact" then spread exactly as she had predicted.

**That origin story appears to be invented too.** In 2014 a writer for *Scientific American* tried to track it down and found:
- no evidence of the Holst article or of Lisa Holst herself;
- that the 1954 book (*Insect Facts and Folklore*) doesn't contain the spider claim.

So the "proof of how misinformation spreads" seems to be a piece of misinformation itself.

**In short:** you almost certainly don't swallow spiders in your sleep. The claim's real origin is unknown, and the popular explanation for it is probably made up as well.

</details>

<details>
<summary>Full answer: investigate (724 words)</summary>

**Verdict: False.** No study, specimen or medical record shows that anyone swallows spiders in their sleep, let alone eight a year. The usual story about where the claim came from is also doubtful: it says a 1993 magazine columnist made the number up as a test of how easily people believe things. That columnist may never have existed. Where the number really started is unknown.

**The evidence**

| Point | What the source says | Source |
|---|---|---|
| No recorded case | Rod Crawford, the spider curator at Seattle's Burke Museum: "No such case is on formal record anywhere in scientific or medical literature." Millions of people have watched someone sleep, yet there is no eyewitness account of a spider entering a sleeper's mouth. | Burke Museum [1] |
| The number keeps changing | The Burke page gives the myth as four a year. Other versions say 20 in a lifetime, or a pound of spiders. Crawford: every teller gives a different number, so even if one version were right, "nearly all the tellers would still have to be lying." | [1], Mental Floss 2013 [2] |
| Spider behaviour makes it unlikely | A breathing, snoring person gives off vibrations that warn spiders away. "A sleeping person is not something a spider would willingly approach" (Crawford). Spiders treat people "much like they'd regard a big rock" (Bill Shear, a former president of the American Arachnological Society). | Scientific American, 15 Apr 2014 [3] |
| It's not strictly impossible | Experts say it could happen as "a strictly random event". People who say it happened to them never kept the evidence. | [3] |
| The usual origin story | Snopes (2001) says columnist Lisa Holst made up a list of fake "facts" in *PC Professional* (7 Jan 1993, p. 71) to show how gullible email readers were, and took the spider claim from a 1954 book on insect folklore. | Snopes [4] |
| That origin is doubtful | Mental Floss found no trace of the columnist, the column or the magazine outside retellings of this story. When a blogger asked the Library of Congress, it had no record of the magazine. "The story about how the story got made up may itself be made up." | Mental Floss [2] |

**Checks**
- **Latest:** The Snopes page I opened still tells the Holst story and still rates the claim False. It now quotes the 2014 Scientific American piece, so it has been revised since 2001 without dropping that story.
- **Like for like:** Not a counting question. Every version of the claim, from four a year to a pound in a lifetime, lacks evidence.
- **Origin:** Unknown. Holst's full name in Snopes's source list, "Lisa Birgit Holst", is an exact anagram of "This is a big troll". I checked the letters myself; that it was a deliberate joke is my inference. Whether the 1954 book (Lucy Clausen's *Insect Fact and Folklore*) contains the claim is disputed. Snopes cites its page 24. Search snippets from AOL (2017) and Tom's Guide say the claim isn't in it. I couldn't open either article to confirm.
- **Independence:** The debunking rests on spider experts (Crawford, Shear) and the lack of any recorded case. The origin story traces back to Snopes alone, and Mental Floss could not confirm it.

**How sure:** Very sure the claim is false: an arachnid curator's own page and two independent articles agree. Moderately sure the Holst origin story is fake: it rests on Mental Floss's failed search and the anagram, and no source shows the magazine existed. Routes: WebSearch, page reader (direct). Not checked: the Medium origin write-up (bot check) and the AOL 2017 article (HTTP 404, no archive copy). (to tell the maintainer: /investigate:investigate report)

**Sources**
1. Burke Museum, "Myth: You swallow spiders in your sleep" (Rod Crawford), undated: https://www.burkemuseum.org/collections-and-research/biology/arachnology-and-entomology/spider-myths/myth-you-swallow-spiders
2. Mental Floss, Matt Soniak, "How Many Spiders Do You Really Swallow in Your Sleep?", 6 Jun 2013: https://www.mentalfloss.com/article/50951/how-many-spiders-do-you-really-swallow-your-sleep
3. Scientific American, Annie Sneed, "Do People Really Swallow 8 Spiders a Year While They Sleep?", 15 Apr 2014: https://www.scientificamerican.com/article/fact-or-fiction-people-swallow-8-spiders-a-year-while-they-sleep1/
4. Snopes, David Mikkelson, "Do People Swallow Eight Spiders Per Year?", 22 Apr 2001: https://www.snopes.com/fact-check/swallow-spiders/

Want me to dig into whether the 1954 Clausen book actually contains the claim, or into the related myth that spiders drink from sleepers' mouths?

</details>

The investigate answer ends its Routes line with a pointer meant for the maintainer; versions from 1.1.0-preview.3 on no longer show it.



## What we measured

We publish the results that do not flatter the plugin too.

| Test | Result | Notes |
|---|---|---|
| 60 questions of the kind it was built for (current facts, local rules, product details, community opinion), 3 runs each, against plain Claude Code | Coverage of what was asked: **+18.6 points** (95% interval 4.4 to 32.8). Short factual answers correct: **94% against 74%** (+20 points, 95% interval 6 to 34) | Cost about twice that of plain Claude Code. Measured November 2026 on version 1.0 |
| Answers with at least one wrong fact, same test | 28% against 39% | **Not a proven difference:** the interval includes zero |
| 16 broad, encyclopedia-style research questions from an outside benchmark (DRBench Pro) | **Plain Claude covered more** of the expected points; errors were about equal and rare for both | On topics the model already knows well, the plugin spends effort on sources and writes shorter answers. December 2026 |
| Page reader on 40 saved real pages | 180 of 199 facts read exactly, against 169 for a plain read | December 2026 |

How these were measured: questions drawn from real use of /investigate and from public question sets, answer keys written before the runs, graded by a separate model judge. The 60-question test ran on version 1.0, which still had some routes that are removed now. The 40 pages for the reader test were saved from earlier research runs.

What this means: use it for questions where being current, sourced and checked matters. For a broad overview of a well-known topic, plain Claude is as good or better today. Closing that gap is the next version's main goal.

## Check it before you install

A plugin runs on your computer with your permissions, and fake Claude Code plugins that steal passwords have been found on GitHub. You can check this one in a few minutes:

- **What it contains:** one skill (Markdown instructions), Python and shell scripts in `plugins/investigate/skills/investigate/scripts/`, and one remote connector (Exa search). No hooks, no background programs, no compiled files, and nothing is downloaded or run when you install it. After installing, `claude plugin details investigate` lists the same parts.
- **What it pre-approves:** the skill lets Claude run its own reading and setup scripts without a prompt each time. Anything else, including the reading-service script and every install, asks you first.
- **Tests:** about 1,450 tests of the scripts run on Linux, macOS and Windows on every change ([CI](https://github.com/ediziks/investigate/actions/workflows/ci.yml)); you can run them yourself with `python -m pytest`.
- **Scans:** GitHub's code scanning (CodeQL) runs on every push. A skill security scanner flags some of the scripts; [Security](SECURITY.md) lists each finding and what the code does.

## What the plugin runs, sends and fetches

**It has no analytics and no telemetry.** It sends nothing about you or your questions to its authors. A research run contacts only what the research needs:

- **Web search and pages:** Claude Code's own WebSearch and WebFetch, and the pages you ask about, fetched directly by the bundled reader.
- **Reading service:** `r.jina.ai`, as a fallback for pages the direct fetch cannot read, and for a page that refuses automated reads with a bare HTTP 403 or 429 (see below). The page address goes to that service, without a separate question each time.
- **Browser fallback (optional, set up once):** only if you say yes in setup, it installs Playwright (a pinned, hash-checked version) and Chromium's headless shell, about 400 to 500 MB, into one folder (`~/.cache/investigate/browser`; on Windows `%LOCALAPPDATA%\investigate\browser`); nothing global, and deleting that folder undoes it. After that, a page that shows a bot check gets one plain load in that browser, with the browser's own user agent: no stealth, no clicks, no solvers. If the loaded page still shows a wall, it stays "not checked". The page is loaded from your machine, so its address goes only to that site and the sites the page itself loads from; local and private network addresses are refused. Tested on macOS, Linux and Windows. On a Linux system without Chromium's system libraries, the read ends as a browser error; setup does not install them, because that needs `sudo`.
- **Optional, only if you set it up:** the GitHub command line (`gh`), which uses your GitHub login for GitHub requests and raises the request limit. If you already have a tool or connector for some platform, the plugin may use it. If the `mcporter` tool is on your machine with its own configuration, the reader can also ask the Parallel and Exa services for a page; otherwise those routes are skipped.
- **Archive copies:** the Internet Archive, when the live page cannot be read. The copy is labelled with its date.
- **Community threads:** the Hacker News search API (Algolia) and the Arctic Shift archive of Reddit. No Reddit login is used and none is asked for. X, LinkedIn and similar platforms have no route of their own: the plugin reads what is public and says "not checked" for the rest. It never logs in anywhere for you.
- **YouTube:** search and subtitles through `yt-dlp`, if you have it installed. No login.
- **Developer facts:** the GitHub API (through `gh` if you are logged in, else anonymously), context7 for library docs, pypistats.
- **Bundled connector:** Exa search (works without a key; a free key raises its limit), a remote service; nothing is installed for it.
- **Optional connector:** DeepWiki (explanations of public GitHub repositories), a free remote service. Setup connects it only if you say yes.
- **Local programs it may start:** Python for its own scripts; `pdftotext` and `pdfinfo` for PDFs, `yt-dlp` for YouTube, `gh` and `mcporter` when you have them; `ps` to watch the page converter's memory; `claude --version` when you build a problem report; `curl` for some reads; and, after your yes, the install commands setup suggests.
- **Code during a run:** to answer some questions the plugin may run small programs or install a package inside a temporary work folder, and it says so in the answer. Anything outside that folder, global installs and settings changes need your yes.
- **Scripts it runs:** the Python and shell scripts in `plugins/investigate/skills/investigate/scripts/`. They are plain source; read them.
- **Stop hook (unattended runs only):** when Claude is about to stop, `stop_guard.py` checks whether the run is unattended (`claude -p`, a script, or `INVESTIGATE_UNATTENDED=1`). It finds that out from one field of the session's own transcript on your machine (`entrypoint`), and reads nothing else from it. In an unattended run it asks Claude once to finish the answer when it would otherwise end with no answer, on a question, or waiting for a background task nobody will see. In an interactive chat it never blocks, and `INVESTIGATE_UNATTENDED=0` turns it off. Any error lets the stop through.

It never tries to get past a bot check, a captcha, a login wall or a paywall. A page that refuses automated reads with a bare HTTP 403 or 429, and sends nothing else, is read through a reading service (Jina) when it matters to the answer, without asking each time; the answer labels that source "read through a reading service". If the service does not return the page cleanly, the page stays "not checked". Any page that shows a bot check, a captcha, a login or a paywall is never sent there. If you set up the browser fallback, a page with a bot check gets one plain load in it; if the wall is still there, or the page shows a captcha, a login or a paywall, it is reported as "not checked".

More in [Privacy](PRIVACY.md). What security scanners report about the plugin, and why, is in [Security](SECURITY.md).

## Reporting a problem

`/investigate:investigate report` builds a short report on your machine: versions, which optional tools are present, and counts of page reads by route and outcome. It contains **no question, no answer, no page address and no site name** unless you add them. It shows you the whole text and a link that opens a pre-filled GitHub issue. Nothing is sent until you press submit yourself, and a GitHub issue is public.

Reports are how the route table stays alive: sites change and routes break. Every report is read, and fixes that come from reports will be listed in the [changelog](CHANGELOG.md) with their issue numbers. A security problem goes privately to the maintainer instead, as [Security](SECURITY.md) describes.

## Questions people ask

**What is investigate?** A free, open-source (MIT) plugin for Claude Code that turns a research question into a sourced answer: it searches, opens the pages, checks the facts it cites against their text, and ends each answer with how sure it is, what it could not check, and the routes it used.

**How is it different from Claude Code's own web search?** Claude Code can already search and fetch pages; investigate uses those tools too. It adds a method and a page reader: the reader keeps a page's own text, tables and dates instead of a model's summary, reports a page that refused or showed a bot check as "not checked" instead of guessing, and falls back to a dated archive copy. The skill tells Claude to take every number, quote and date from the page it opened, to look for counter-evidence, and to say what it could not verify. The side-by-side examples show where that helps and where it does not.

**What does it cost?** In the 15 examples, about 3 times the usage of plain Claude Code and about 4 times the time. When it is not running it adds about 250 tokens to each session (its name and description).

**Can I run it from a script or `claude -p`?** Yes. An unattended run always ends with an answer: if Claude would stop on a question, with no answer, or waiting for a background task, a stop hook asks it once to finish with what it has and to say what it could not check. Set `INVESTIGATE_UNATTENDED=0` to turn that off.

**Does it send my questions or data anywhere?** No analytics, no telemetry, nothing to its authors. A research run contacts only the services that research needs, listed in [What the plugin runs, sends and fetches](#what-the-plugin-runs-sends-and-fetches) and in [Privacy](PRIVACY.md).

**Is it safe to install?** It is plain source you can read: Markdown instructions and Python and shell scripts. A skill security scanner flags some of that code; [Security](SECURITY.md) lists each finding and what the code does.

**Is it in Anthropic's plugin directory?** No. Since November 2026 the directory accepts plugins with scripts only from organizations Anthropic has marked Verified, and investigate's page reader is a script. Install it from this repository, as shown in [Install](#install).

**Which systems does it run on?** Claude Code on macOS, used daily. Its scripts are tested on macOS, Linux and Windows on every change; the whole plugin has not been tried in Claude Code on Linux or Windows yet, so reports from there are welcome.

## Limits

- It costs more time and usage than a plain question: several searches and page reads per answer.
- Routes break. Reddit can be read only through a public archive that lags about an hour; some sites refuse every reader.
- It is not a doctor, a lawyer or a financial adviser. It shows sources and how sure it is; decisions are yours.
- iOS and the web version of Claude Code do not load plugins installed this way.

## Licence

MIT. See [LICENSE](LICENSE).
