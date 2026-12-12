# Side by side: investigate against plain Claude Code

Fifteen questions, each answered once by the plugin and once by plain Claude Code. **This is a showcase, not a measurement:** one run per side, and the questions were chosen to show where the method should help. The measured results are in the [main README](../README.md#what-we-measured).

## All 15 questions

**Accuracy** is the share of the claims the checker could check that it confirmed (claims it marked "could not check" are left out; anything wrong, outdated, unsupported or only partly confirmed counts against it). **Wrong claims** are the claims it marked wrong. The counts are the checker's own totals from its report; where a report's rows and its totals differ slightly (questions 2, 4, 9, 11 and the second check of 12), we use the totals, and question 6's totals are given by its checker as approximate. Two rows depart from the totals to follow the definitions above: on question 7 one claim the totals count as confirmed is only partly confirmed, and on question 6 plain Claude's "wrong or overstated" counts as one wrong claim, not two. Question 12 pools its two counted checks. Sorted by the accuracy difference, largest first.

<!-- table:full:start -->
| # | Question | Checker preferred | Accuracy investigate | Accuracy plain | Wrong claims (inv. / plain) | Claims counted (inv. / plain) | Time (inv. / plain) | Cost (inv. / plain) | Plugin |
|---|---|---|---|---|---|---|---|---|---|
| 9 | [How long a robot vacuum lasts](9-robot-vacuum/compare.md) | investigate | 100% (15/15) | 50% (7/14) | 0 / 0 | 20 / 15 | 65 s / 11 s | $0.68 / $0.19 | 1.1.0-preview.5 |
| 4 | [Tesla Model 3 battery loss](4-tesla-battery-loss/compare.md) | investigate | 92% (22/24) | 56% (10/18) | 0 / 2 | 27 / 19 | 324 s / 36 s | $1.78 / $0.42 | 1.1.0-preview.2 |
| 6 | [Do AI crawlers read llms.txt?](6-llms-txt/compare.md) | investigate | 92% (22/24) | 71% (10/14) | 1 / 1 | 27 / 15 | 103 s / 35 s | $1.10 / $0.55 | 1.1.0-preview.2 |
| 8 | [How often people check their phones](8-phone-checks/compare.md) | investigate | 100% (18/18) | 79% (19/24) | 0 / 1 | 20 / 24 | 123 s / 29 s | $1.31 / $0.22 | 1.1.0-preview.5 |
| 15 | [EV charging cost in the Netherlands](15-ev-charging-netherlands/compare.md) | investigate | 94% (15/16) | 77% (17/22) | 0 / 1 | 17 / 23 | 81 s / 33 s | $1.04 / $0.46 | 1.1.0-preview.5 |
| 5 | [How HTTPS certificates work](5-https-certificates/compare.md) | investigate | 100% (15/15) | 85% (11/13) | 0 / 0 | 19 / 22 | 66 s / 23 s | $0.56 / $0.19 | 1.1.0-preview.2 |
| 13 | [Highest US state minimum wages](13-us-minimum-wage/compare.md) | investigate | 100% (17/17) | 85% (22/26) | 0 / 1 | 17 / 26 | 56 s / 33 s | $0.88 / $0.34 | 1.1.0-preview.5 |
| 1 | [Do we swallow eight spiders a year?](1-spiders-myth/compare.md) | investigate | 83% (15/18) | 73% (8/11) | 0 / 2 | 20 / 12 | 76 s / 14 s | $0.82 / $0.17 | 1.1.0-preview.2 |
| 3 | [Power banks on flights](3-power-banks-on-flights/compare.md) | investigate | 92% (23/25) | 84% (21/25) | 1 / 0 | 28 / 28 | 345 s / 35 s | $2.70 / $0.54 | 1.1.0-preview.2 |
| 11 | [Let's Encrypt certificate lifetime](11-letsencrypt-lifetime/compare.md) | investigate | 100% (18/18) | 94% (17/18) | 0 / 0 | 19 / 18 | 45 s / 31 s | $0.52 / $0.34 | 1.1.0-preview.5 |
| 10 | [Does creatine cause hair loss?](10-creatine-hair-loss/compare.md) | investigate | 96% (22/23) | 94% (16/17) | 0 / 0 | 24 / 20 | 94 s / 21 s | $0.96 / $0.21 | 1.1.0-preview.5 |
| 2 | [Safe caffeine limits (EFSA, FDA, NHS)](2-caffeine-limits/compare.md) | investigate | 89% (16/18) | 92% (22/24) | 1 / 1 | 19 / 26 | 76 s / 16 s | $0.89 / $0.18 | 1.1.0-preview.2 |
| 7 | [Euro-area inflation now](7-euro-inflation/compare.md) | investigate; neither had a wrong claim | 95% (20/21) | 100% (15/15) | 0 / 0 | 22 / 16 | 64 s / 30 s | $0.66 / $0.37 | 1.1.0-preview.2 |
| 14 | [Framework Laptop 13 reliability](14-framework-reliability/compare.md) | investigate, narrowly | 78% (21/27) | 88% (23/26) | 1 / 0 | 29 / 27 | 226 s / 37 s | $1.46 / $0.43 | 1.1.0-preview.5 |
| 12 | [Fastest-growing languages (GitHub Octoverse)](12-octoverse-languages/compare.md) | split: plain Claude in one check, investigate in the other | 88% (36/41, 2 checks) | 100% (25/25, 2 checks) | 1 / 0 | 27 + 20 / 13 + 12 | 57 s / 39 s | $0.66 / $0.34 | 1.1.0-preview.5 |

**Across all 15:** the checker preferred investigate on 14 and plain Claude on none; the checks split on 1. Investigate's accuracy was higher on 11, equal on 0 and lower on 4. Wrong claims: 5 in investigate's answers, 9 in plain Claude's. Cost: $16.02 against $4.95 (about 3.2 times); time: 30 minutes against 7 (about 4.3 times).
<!-- table:full:end -->

Read the table with these in mind:
- **The checker's instructions favour sourcing.** All counted checks used the same [neutral brief](CHECK-BRIEFS.md). It asks how well each answer says what its figures rest on, which is what the plugin is built for.
- **Better explained is not the same as better sourced.** On question 5 (HTTPS) plain Claude gave the smoother lesson. The first check, with a brief that asked about explanation quality, preferred it; the counted check preferred the plugin's sourced answer.
- **One run per side, and one counted check per question except 12.** A second run or check can change a verdict. Question 12 shows this: its first counted check preferred plain Claude, against the earlier check that had seen only part of the question, so we ran a third; it preferred the plugin. No other question got an extra check. The table pools the two counted checks of question 12.
- **Accuracy does not measure coverage.** On question 14 the plugin's accuracy was lower, and the checker still preferred it, narrowly, for covering more of what owners report.

## The fifteen pairs

Each block is our short summary. The full answers and the checks are linked under it, unedited, so you can check the summary yourself. Figures for each pair are on its compare page.

### 1. Do people swallow eight spiders a year in their sleep, and where does the claim come from?
Both answers said no. Plain Claude credited the search for the origin story to a 2014 *Scientific American* article that never discusses it, got the 1954 book's title wrong, and gave no sources. The plugin named the right source for each step. The checker found it too cautious on the origin: it calls the anagram joke its own inference, which the checker says Snopes admitted in 2021.
**[Compare side by side](1-spiders-myth/compare.md)** · [question](1-spiders-myth/question.md) · [investigate](1-spiders-myth/investigate.md) · [plain Claude](1-spiders-myth/plain-claude.md) · [check](1-spiders-myth/check.md) · [first check](1-spiders-myth/check-first.md)

### 2. How much caffeine a day is safe for a healthy adult and in pregnancy, and do EFSA, the FDA and the NHS agree?
Both had the main figures right. Plain Claude said the FDA points to ACOG for pregnancy, which the FDA's page never mentions, and gave no sources; it added useful extras the plugin lacked, such as the UK food agency's 400 mg figure and drug interactions. The plugin tied every figure to a dated page from each agency, but quoted an older NHS wording on the risk in pregnancy and gave page dates the pages do not show. Plain Claude's accuracy was slightly higher; the checker preferred the plugin because a reader can check it.
**[Compare side by side](2-caffeine-limits/compare.md)** · [question](2-caffeine-limits/question.md) · [investigate](2-caffeine-limits/investigate.md) · [plain Claude](2-caffeine-limits/plain-claude.md) · [check](2-caffeine-limits/check.md) · [first check 1](2-caffeine-limits/check-first-1.md) · [first check 2](2-caffeine-limits/check-first-2.md)

### 3. What are the current rules for taking power banks on flights? Can I use or charge one on board?
Plain Claude relied on travel guides, put an airline rule under the aviation body ICAO, and called the rule change due on 1 January 2027 unconfirmed. The plugin quoted the regulators' own documents, reported that change, and said which rows rest on a news report. It overstated Japan: one Japanese airline asks passengers to refrain from charging rather than banning it. Plain Claude covered more European airlines.
**[Compare side by side](3-power-banks-on-flights/compare.md)** · [question](3-power-banks-on-flights/question.md) · [investigate](3-power-banks-on-flights/investigate.md) · [plain Claude](3-power-banks-on-flights/plain-claude.md) · [check](3-power-banks-on-flights/check.md) · [first check 1](3-power-banks-on-flights/check-first-1.md) · [first check 2](3-power-banks-on-flights/check-first-2.md)

### 4. How much battery capacity do Tesla Model 3 owners report losing after 150,000 km, and how does that compare with Tesla's own figures?
Plain Claude gave the wrong warranty mileage for the Model 3, explained away its worst data point with a battery replacement its source does not report, and its headline figure was contradicted by its own examples. The plugin brought in independent fleet data and explained why owners' posts look worse than the maker's curve; its errors were small overstatements.
**[Compare side by side](4-tesla-battery-loss/compare.md)** · [question](4-tesla-battery-loss/question.md) · [investigate](4-tesla-battery-loss/investigate.md) · [plain Claude](4-tesla-battery-loss/plain-claude.md) · [check](4-tesla-battery-loss/check.md) · [first check](4-tesla-battery-loss/check-first.md)

### 5. How do HTTPS certificates work? What actually happens when my browser shows the padlock?
Neither answer had a wrong claim. Plain Claude gave the smoother lesson, with the full handshake in order, forward secrecy, and company proxies that read traffic behind a padlock. It gave no sources and made two unsupported claims about how long certificates usually last. The plugin sourced each point and noted that Chrome no longer shows a padlock, but left out the key exchange. The counted check preferred the plugin; the first check, which asked about explanation quality, preferred plain Claude.
**[Compare side by side](5-https-certificates/compare.md)** · [question](5-https-certificates/question.md) · [investigate](5-https-certificates/investigate.md) · [plain Claude](5-https-certificates/plain-claude.md) · [check](5-https-certificates/check.md) · [first check](5-https-certificates/check-first.md)

### 6. Do AI crawlers such as GPTBot and ClaudeBot actually read llms.txt files?
Both reached the same conclusion. The plugin gave dated figures with how each was measured; it had one slip (it put Claude Code first among named agents in a ranking where it is second). Plain Claude relied on second-hand summaries and overstated what four studies found, but it mentioned the studies that did see real fetches, which the plugin left out.
**[Compare side by side](6-llms-txt/compare.md)** · [question](6-llms-txt/question.md) · [investigate](6-llms-txt/investigate.md) · [plain Claude](6-llms-txt/plain-claude.md) · [check](6-llms-txt/check.md) · [first check](6-llms-txt/check-first.md)

### 7. What is euro area annual inflation right now, and which country has the highest rate and which the lowest?
Both answers were correct. The plugin separated the final ranking of the previous month from the early estimate, and said how much weight each figure can bear.
**[Compare side by side](7-euro-inflation/compare.md)** · [question](7-euro-inflation/question.md) · [investigate](7-euro-inflation/investigate.md) · [plain Claude](7-euro-inflation/plain-claude.md) · [check](7-euro-inflation/check.md) · [first check](7-euro-inflation/check-first.md)

### 8. People say we check our phones 96 times a day. How often do people really, and how reliable are the numbers?
Both called the 96 weak. Plain Claude answered from memory and said so; it gave an older survey figure as the latest and misread a 2021 review (it said only a small minority of people guessed their use well; the review counted study comparisons, not people). The plugin traced the 96 to a 2019 company survey of self-estimates, found the same company's 2022 figure of 352, and set both against two logging studies of about 85 pickups a day.
**[Compare side by side](8-phone-checks/compare.md)** · [question](8-phone-checks/question.md) · [investigate](8-phone-checks/investigate.md) · [plain Claude](8-phone-checks/plain-claude.md) · [check](8-phone-checks/check.md)

### 9. How many years does a robot vacuum typically last before it needs replacing?
Both said 4 to 6 years, with the battery failing first. Plain Claude gave that range, battery prices and repair rules as plain facts, without sources; the checker could trace several of its figures only to guide sites that disagree with each other, or not at all. The plugin said that 4 to 6 years is the makers' own estimate, that no independent lifespan figure exists, and used Consumer Reports' owner survey for what goes wrong.
**[Compare side by side](9-robot-vacuum/compare.md)** · [question](9-robot-vacuum/question.md) · [investigate](9-robot-vacuum/investigate.md) · [plain Claude](9-robot-vacuum/plain-claude.md) · [check](9-robot-vacuum/check.md)

### 10. Does creatine cause hair loss? What does the evidence actually say?
Both said there is no good evidence that it does, and both described the 2009 rugby study correctly. Plain Claude wrote from memory, said so, and cited nothing. The plugin added what changes how far to trust the reassurance: the authors of both reassuring papers have ties to the supplement industry, the two groups in the 2009 study started with different hormone levels, and a larger six-month trial was withdrawn before anyone enrolled.
**[Compare side by side](10-creatine-hair-loss/compare.md)** · [question](10-creatine-hair-loss/question.md) · [investigate](10-creatine-hair-loss/investigate.md) · [plain Claude](10-creatine-hair-loss/plain-claude.md) · [check](10-creatine-hair-loss/check.md)

### 11. How long is a Let's Encrypt certificate valid now, and why did that change?
Plain Claude searched the web too, and both had the dates right: 90 days now, 64 days from 10 February 2027, 45 days from 16 February 2028. The plugin also used Let's Encrypt's October 2026 update, quoted its stated reason, and kept the industry vote's reasons apart from Let's Encrypt's own. Plain Claude gave post-quantum readiness as a reason, which the checker found only partly supported.
**[Compare side by side](11-letsencrypt-lifetime/compare.md)** · [question](11-letsencrypt-lifetime/question.md) · [investigate](11-letsencrypt-lifetime/investigate.md) · [plain Claude](11-letsencrypt-lifetime/plain-claude.md) · [check](11-letsencrypt-lifetime/check.md)

### 12. Which programming languages are growing fastest according to GitHub's latest Octoverse report?
Both reported the 2026 report's main figures correctly. Plain Claude's short answer had no errors. The plugin added useful warnings (the 2026 figures cannot be compared with 2025's) but wrongly said the headline percentages are not in GitHub's own post, and took four languages' figures from a single blog. The two checks split: one preferred plain Claude for being accurate and direct, the other the plugin for its warnings.
**[Compare side by side](12-octoverse-languages/compare.md)** · [question](12-octoverse-languages/question.md) · [investigate](12-octoverse-languages/investigate.md) · [plain Claude](12-octoverse-languages/plain-claude.md) · [check 1](12-octoverse-languages/check-1.md) · [check 2](12-octoverse-languages/check-2.md) · [not counted](12-octoverse-languages/check-cut-question.md)

### 13. Which US states have the highest minimum wage right now, and what are the rates?
Both had the current rates right (Washington highest among the states at $17.13; Washington, DC at $18.40). Plain Claude used the Labor Department's table plus aggregator sites, left New York's 2027 rate as "sources disagree", and showed no change for Colorado and Arizona, which both rise on 1 January. The plugin took every figure from official pages and settled New York's 2027 rate: it stays where it is. Plain Claude covered more, including Rhode Island's rise to $17.00, which the plugin missed.
**[Compare side by side](13-us-minimum-wage/compare.md)** · [question](13-us-minimum-wage/question.md) · [investigate](13-us-minimum-wage/investigate.md) · [plain Claude](13-us-minimum-wage/plain-claude.md) · [check](13-us-minimum-wage/check.md) · [not counted](13-us-minimum-wage/check-cut-question.md)

### 14. What do Framework Laptop 13 owners report about its reliability?
Both drew on owners' posts. Plain Claude had no wrong claim, but called sleep and battery drain "the most frequent" complaint without anyone having counted. The plugin covered more (hinge and clock-battery issues, a defect the maker confirmed, Reddit threads), but had one wrong claim about an owner's board replacement and quotes that are not in the sources it gave. The checker preferred the plugin, narrowly.
**[Compare side by side](14-framework-reliability/compare.md)** · [question](14-framework-reliability/question.md) · [investigate](14-framework-reliability/investigate.md) · [plain Claude](14-framework-reliability/plain-claude.md) · [check](14-framework-reliability/check.md)

### 15. How much does it cost to charge an electric car at home versus at a public fast charger in the Netherlands right now?
Both had home electricity prices about right. For fast charging, plain Claude used a September snapshot: its national average and Tesla's prices were outdated, and it said Fastned's €5.99 subscription offer had probably ended, while Fastned's page runs it until 31 January 2027. The plugin used current prices from the operators' own pages and averages a price site computes from the national charging data, dated December 2026. Its home figure, an average over all contracts, understates what a new contract costs; plain Claude's range is the better guide there.
**[Compare side by side](15-ev-charging-netherlands/compare.md)** · [question](15-ev-charging-netherlands/question.md) · [investigate](15-ev-charging-netherlands/investigate.md) · [plain Claude](15-ev-charging-netherlands/plain-claude.md) · [check](15-ev-charging-netherlands/check.md) · [not counted](15-ev-charging-netherlands/check-cut-question.md)

## What the pairs show

- **Where plain Claude went wrong, it was usually a confident detail,** in an answer that otherwise read well: a misattributed source, an outdated offer, a wrong warranty figure.
- **The plugin's answers could be checked:** dated sources and links that open, mostly to primary documents; but not always (in 12 four figures came from one blog).
- **Plain Claude searched the web too** on most questions (3, 4, 6, 7 and 11 to 15). It still made wrong claims on some of them (4, 6, 13 and 15); on others (11 and 12) its facts were right and the difference was in sourcing and in details.
- **The plugin was not better at explaining.** For a well-known topic you want explained, you do not need it.
- **Plain Claude often found things the plugin missed** (questions 2, 3, 5, 6, 8, 13, 14 and 15): for example forward secrecy (5), the December price spike (15), and the AMD sleep and battery-drain complaints (14).
- **The plugin made mistakes too:** a wrong claim about where GitHub's figures appear (12), a board replacement that did not happen and quotes not in the sources it gave (14), a crawler ranking (6), an outdated health-service quote and page dates the pages do not show (2), an overstated rule for Japan and a blanket overhead-bin rule (3), and a wrong citation (9).
- **It costs.** The plugin took about 4 times as long and cost about 3 times as much.

## How it was done

- **How the questions were chosen.** Questions 6 and 7 ran first, as an honest test; they made a weak showcase, so questions 1 to 5 were chosen next to show the method's strengths (one planned question, about a Claude Code feature, was dropped before it ran). Questions 8 to 15 were added later the same day to find clearer examples. So the set leans toward the plugin's strengths. Every pair that ran is published here, whatever it showed.
- **Expectations.** Written in our plan files before each run (not published). For 1 to 7 we expected the plugin to be better on 1, 3, 4 and 6, better or equal on 2 and 7, and no better on 5; all held except 5, where the counted check preferred the plugin. For 8 to 15 the expectations held on 9, 10 and 15 and partly on 8, and did not hold on 11 to 14: we expected plain Claude to answer from memory with older facts, and instead it searched the web and was mostly current.
- **Optional tools present.** Both sides ran on a machine with `gh` (logged in), `pdftotext`, `yt-dlp` and `mcporter` (configured for Exa and Parallel) installed; plain Claude could use them through its own shell too. At the time, DeepWiki was bundled with the plugin; since 1.1.0-preview.7 it is optional.
- **One run per side, no re-rolls.** One exception: the plugin's run of question 6 was in flight when the first batch was restarted; it was stopped unread and run again. Same model (Claude Opus 5.5, medium effort), same Claude Code version (2.1.337), no logged-in routes apart from the GitHub command line. Both sides ran in the same everyday Claude Code setup, with the same other plugins and skills installed; the plugin side differed by this plugin and by one other, third-party skill that it did not use. Plugin code: 1.1.0-preview.2 for questions 1 to 7, the code released as 1.1.0-preview.5 for 8 to 15.
- **Blind checks.** For each question a fresh Claude Opus 5.5 session, with no knowledge of this project, received the two answers as "A" and "B" in an order set by a recorded [coin flip](COIN-FLIPS.md). It opened sources itself with plain web tools, marked each claim confirmed, wrong, unsupported, outdated or could not check, and said which answer it would rather have received. Its reports are published unedited; the first line of each records which answer was which. The blinding is imperfect: the plugin's answers carry a routes line and a source list, so a checker can often guess which is which.
- **The same instructions for every counted check.** The first checks of questions 1 to 7 used instructions written for each question, and some of them named the kinds of error to look for. Because that can point a checker at one side's mistakes, we checked 1 to 7 again with the neutral brief used for 8 to 15. The tables count those re-checks; the first checks stay published as "first check". All instructions are in [CHECK-BRIEFS.md](CHECK-BRIEFS.md).
- **A second look at corrections.** Another fresh checker re-checked ten of the corrections the first summaries of questions 1 to 5 rested on ([RECHECK.md](RECHECK.md)) and confirmed eight; of the other two, one page refused it and one PDF opened but its text could not be read. We also compared four quotes with the live pages ourselves.
- **Dates.** Answers 1 to 7 were produced between 23:28 UTC on 10 December and 04:43 UTC on 11 December 2026, answers 8 to 15 finished between 19:25 and 22:11 UTC on 11 December. Answers about current facts go stale.
- **Cost** is Claude Code's own API-equivalent figure for the run, not a bill.

## Known flaws in these runs

- Four of the plugin's answers to questions 1 to 7 end their routes line with "(to tell the maintainer: /investigate:investigate report)". That pointer read as tooling text and was removed in 1.1.0-preview.3. The answers are published as they were produced.
- In question 5 the plugin read one page through a reading service after a direct read failed. Version 1.1.0-preview.4 no longer does that.
- The re-checks of 1 to 7 ran a day after the answers, so a few facts may have moved on in between.
- For questions 12, 13 and 15 a fault in our script first gave the checker only the first line of the question. Those checks are published as "not counted", and the checks were run again with the whole question.
- Questions 2 and 3 have two first checks each: checkers that were stopped during the night finished anyway.
