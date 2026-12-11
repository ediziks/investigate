# Side by side: investigate against plain Claude Code

Seven questions, each answered once by the plugin and once by plain Claude Code. **This is a showcase, not a measurement:** one run per side, and the questions were chosen to show where the method should help. The measured results are in the [main README](../README.md#what-we-measured).

## The seven pairs

Each block is our short summary. The full answers and the checker's report are linked under it, unedited, so you can check the summary yourself.

### 1. Do people swallow eight spiders a year in their sleep, and where does the claim come from?
Both answers said no. Plain Claude credited the debunking of the origin story to a 2014 *Scientific American* article that never mentions it, stated as fact that a 1954 book does not contain the claim, and got the book's title wrong. It gave no sources. The plugin named the right source for each step and hedged on the disputed book.
**Checker preferred investigate.** Wrong claims: 0 against 3. Time: 76 s against 14 s. Cost: $0.82 against $0.17.
[question](1-spiders-myth/question.md) · [investigate](1-spiders-myth/investigate.md) · [plain Claude](1-spiders-myth/plain-claude.md) · [check](1-spiders-myth/check.md)

### 2. How much caffeine a day is safe for a healthy adult and in pregnancy, and do EFSA, the FDA and the NHS agree?
Both had the main figures right. Plain Claude said the FDA points to ACOG for pregnancy, which the FDA's page never mentions. (It also said only EFSA sets a per-dose limit; the first check calls that wrong, the second does not.) The plugin kept the agencies apart correctly and gave dated sources, but quoted an older NHS wording on the risk in pregnancy.
**Checker preferred investigate** (two independent checks agree). Wrong claims: 1 against 2. Time: 76 s against 16 s. Cost: $0.89 against $0.18.
[question](2-caffeine-limits/question.md) · [investigate](2-caffeine-limits/investigate.md) · [plain Claude](2-caffeine-limits/plain-claude.md) · [check 1](2-caffeine-limits/check-1.md) · [check 2](2-caffeine-limits/check-2.md)

### 3. What are the current rules for taking power banks on flights? Can I use or charge one on board?
Neither answer had a wrong claim. The plugin tied the rules to the aviation bodies' own documents and reported a rule change due on 1 January 2027. Plain Claude relied on blogs, put one airline's rule under the wrong body and doubted the coming change, but it covered more European airlines and one country's ban that the plugin skipped. One of the plugin's source links was dead.
**Checker preferred investigate** (two checks agree), on sourcing more than on correctness. Wrong claims: 0 against 0. Time: 345 s against 35 s. Cost: $2.70 against $0.54.
[question](3-power-banks-on-flights/question.md) · [investigate](3-power-banks-on-flights/investigate.md) · [plain Claude](3-power-banks-on-flights/plain-claude.md) · [check 1](3-power-banks-on-flights/check-1.md) · [check 2](3-power-banks-on-flights/check-2.md)

### 4. How much battery capacity do Tesla Model 3 owners report losing after 150,000 km, and how does that compare with Tesla's own figures?
Plain Claude's headline was roughly right, but it gave the wrong warranty mileage for the Model 3 and explained away its worst data point with a battery replacement that the source does not report for that car. The plugin brought in independent test data and explained why owners' posts look worse than the maker's curve.
**Checker preferred investigate.** Wrong claims: 0 against 3. Time: 324 s against 36 s. Cost: $1.78 against $0.42.
[question](4-tesla-battery-loss/question.md) · [investigate](4-tesla-battery-loss/investigate.md) · [plain Claude](4-tesla-battery-loss/plain-claude.md) · [check](4-tesla-battery-loss/check.md)

### 5. How do HTTPS certificates work? What actually happens when my browser shows the padlock?
This question was included as a case where we expected plain Claude to do as well, and it did better. It gave the full handshake in a logical order. The plugin was better sourced and more current, but it left out the key exchange at the heart of the question.
**Checker preferred plain Claude.** Wrong claims: 0 against 0. Time: 66 s against 23 s. Cost: $0.56 against $0.19.
[question](5-https-certificates/question.md) · [investigate](5-https-certificates/investigate.md) · [plain Claude](5-https-certificates/plain-claude.md) · [check](5-https-certificates/check.md)

### 6. Do AI crawlers such as GPTBot and ClaudeBot actually read llms.txt files?
A close one. The plugin gave dated, traceable figures and checked the vendors' own documentation. Plain Claude found a study and two crawlers that the plugin's answer left out. Each had one wrong claim.
**Checker preferred investigate, by a modest margin.** Wrong claims: 1 against 1. Time: 103 s against 35 s. Cost: $1.10 against $0.55.
[question](6-llms-txt/question.md) · [investigate](6-llms-txt/investigate.md) · [plain Claude](6-llms-txt/plain-claude.md) · [check](6-llms-txt/check.md)

### 7. What is euro area annual inflation right now, and which country has the highest rate and which the lowest?
Both answers were correct. The plugin added the final ranking for the previous month and working links to the primary data.
**Checker preferred investigate; both correct.** Wrong claims: 0 against 0. Time: 64 s against 30 s. Cost: $0.66 against $0.37.
[question](7-euro-inflation/question.md) · [investigate](7-euro-inflation/investigate.md) · [plain Claude](7-euro-inflation/plain-claude.md) · [check](7-euro-inflation/check.md)

## What the pairs show

- **Where plain Claude went wrong, it was a confident detail from memory,** in an answer that otherwise read well.
- **The plugin's answers could be checked:** dated sources, links that open, and the regulators' own documents instead of blog posts.
- **The plugin was not better at explaining.** For a well-known topic you want explained, you do not need it.
- **Plain Claude sometimes found things the plugin missed.**
- **It costs.** The plugin took 2 to 10 times as long and cost about 2 to 5 times as much.
- **The plugin made mistakes too:** one wrong claim about which crawler leads a ranking (question 6), an outdated quote from a health service page (2), an overstated rule for one country (3), an unsupported variant of the myth (1), and a dead link among its sources (3).

## How it was done

- **Questions fixed before any run.** Each question, and what we expected to see, was written down before either side answered: the plugin better on questions 1, 3, 4 and 6, better or equal on 2 and 7, and no better on 5. All of these held. All pairs are published, including the one plain Claude won.
- **One run per side, no re-rolls.** Same model (Claude Opus 5.5, medium effort), same Claude Code version (2.1.337), the same batch, no logged-in routes. Plugin version 1.1.0-preview.2.
- **Blind checks.** For each question a fresh checker, with no knowledge of this project, received the two answers as "A" and "B" in an order set by a recorded coin flip. It opened sources itself with plain web tools, listed every claim it found wrong, unsupported or outdated, and said which answer it would rather have received. Its reports are published here unedited. The blinding is imperfect: the plugin's answers carry a routes line and a source list, so a checker can often guess which is which.
- **A second check.** Another fresh checker re-checked ten of the corrections the blocks for questions 1 to 5 rest on ([RECHECK.md](RECHECK.md)). It confirmed eight: six at their own sources, one (the UK food agency's dose figure) from a search engine's copy of the page, and one (the AVILOO figure) from a news report. Two it could not check at their sources, because the pages refused it or could not be read: the airline rule change of 1 January 2027 (question 3) and the Model 3 warranty mileage (question 4); copies of those pages agree with the correction. We then compared four of its quotes with the live pages ourselves: the FDA, NHS and TorqueNews quotes match, and so does the Let's Encrypt one; the Chrome blog page gave our reader no article text.
- **Dates.** The fourteen answers were produced between 23:28 UTC on 10 December and 04:43 UTC on 11 December 2026, with the plugin's code as released in 1.1.0-preview.2. Answers about current facts go stale.
- **Cost** is Claude Code's own API-equivalent figure for the run, not a bill.

## Known flaws in these runs

- Four of the plugin's answers end their routes line with "(to tell the maintainer: /investigate:investigate report)". That pointer read as tooling text and was removed in 1.1.0-preview.3. The answers are published as they were produced.
- In question 5 the plugin read one page through a reading service after a direct read failed. Version 1.1.0-preview.4 no longer does that.
- Questions 2 and 3 have two blind checks each: checkers that were stopped during the night finished anyway. Both reports are published in the order they were written; they agree on the preference.
- The set has no question where the right answer is "there is no good evidence".
