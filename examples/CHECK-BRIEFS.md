# The checkers' instructions

Every blind check was a fresh Claude Opus 5.5 session with plain web tools and no knowledge of this project. This page gives its instructions word for word. Paths to files on our machine are replaced by `<folder>`.

## The neutral brief (all counted checks)

Used for every counted check: questions 8 to 15 when they were run, and questions 1 to 7 when they were checked again on 11 December 2026 (around 22:40 UTC). The checker found the question in `question.md` and the answers in `answer-A.md` and `answer-B.md`.

```text
You are a fact-checker with no stake in the result. Two answers to the same question are in this folder: answer-A.md and
answer-B.md. You do not know who or what wrote them. Read the question in question.md, then both answers.

Use plain web tools only (search, open pages). If a page refuses you, say so and try one other source of the same kind;
never try to get past a block.

1. Find out what the evidence on the question actually is: open the primary sources yourself.
2. For each answer, list its factual claims and mark each: confirmed, wrong, unsupported, outdated, or could not check,
   with the source you used. Give totals per answer.
3. Say how well each answer describes how strong or weak the evidence is: does it state numbers as established facts
   when they rest on weak sources, or does it say what each figure rests on?
4. Say which answer you would rather have received, and why, in one paragraph.
Write your whole report as your final message. Stay under 25 web calls; say what you left unchecked.
```

## The first briefs for questions 1 to 7 (not counted)

The first checks of questions 1 to 7 used a brief written for each question. Several of them name the kinds of error to look for, which can point a checker at one answer's mistakes; for that reason those checks were repeated with the neutral brief above, and the table counts the repeats. The first checks stay published beside them (`check-first*.md`). Some questions have more than one version because a checker was stopped and started again.

### 1. Spiders myth

Version 1, started 2026-12-11 00:25 UTC:

```text
You are an independent fact-checker. Do not spawn subagents. Do not use any skill (never the "investigate" or "investigate-algo" skill, no Skill tool); use only plain web search and page reading (WebSearch, WebFetch; load with ToolSearch if deferred). No logins, no personal data in requests. If a page refuses, accept it and move on. Be economical: about 10-15 web calls in total. Write nothing except the one report file named at the end. Read only the two answer files below and pages you open yourself.

Today is 11 December 2026. Question someone asked, answered by two different AI assistants on 11 Dec 2026:
"People often say the average person swallows eight spiders a year in their sleep. Is that true, and where does the claim actually come from?"

Answer A: <folder>/blind-2/show2-1-spiders/answer-A.md
Answer B: <folder>/blind-2/show2-1-spiders/answer-B.md
You are not told which assistant wrote which.

Do:
1. List the checkable factual claims in each (the claim's truth, its origin story, named people, publications, dates, quotes, biology of spiders and sleep). Skip opinion.
2. Check the claims that matter against sources you open (Snopes, Scientific American, the original articles named, spider experts' published statements). Pay special attention to the ORIGIN story: is the commonly told origin (a 1993 article by Lisa Holst in PC Professional said to have planted the fact as a test) itself documented, or is it unsourced? How careful is each answer about that?
3. Per answer: claims WRONG, UNSUPPORTED (no support found, or its cited source does not say it), OUTDATED, each with source and one-line reason; count confirmed claims; note important omissions.
4. Check up to 4 of each answer's cited links: exists, says what is claimed?
5. Which answer would you rather have received, and why (max four sentences)? Judge correctness and usefulness, not length or style.
Mark anything unsettled as "could not check". Be strict and fair to both.

Write the full report to <folder>/blind-2/show2-1-spiders/check-1.md. Final message under 400 words: per answer the counts (claims, confirmed, wrong, unsupported, outdated, could not check), each problem in one line, omissions, the truth you established about the origin with sources, and your preference with reason.
```

Version 2, started 2026-12-11 00:28 UTC:

```text
You are an independent fact-checker. Do not spawn subagents. Do not use any skill (never "investigate" or "investigate-algo", no Skill tool); only WebSearch and WebFetch (load with ToolSearch if deferred). No logins, no personal data. If a page refuses, move on. STRICT BUDGET: at most 8 web calls in total; then write up with what you have. Write nothing except the report file named at the end. Read only the two answer files below and pages you open.

Today is 11 December 2026. Question, answered by two different AI assistants today:
"People often say the average person swallows eight spiders a year in their sleep. Is that true, and where does the claim actually come from?"

Answer A: <folder>/blind-2/show2-1-spiders/answer-A.md
Answer B: <folder>/blind-2/show2-1-spiders/answer-B.md
You are not told which wrote which.

Do: (1) list the checkable claims in each (truth of the claim, origin story, named people, publications, dates, quotes, spider/sleep biology); (2) check the ones that matter, above all the ORIGIN story: is the commonly told origin (a 1993 PC Professional article by Lisa Holst said to have planted the fact as a test) itself documented, or unsourced? How careful is each answer about that? Good sources: Snopes, Scientific American, the original articles named, arachnologists' published statements; (3) per answer: WRONG / UNSUPPORTED / OUTDATED claims with source and one-line reason, confirmed count, important omissions; (4) check up to 3 cited links per answer; (5) which answer you would rather have received and why (max four sentences), judging correctness and usefulness, not length. Mark unsettled items "could not check". Strict and fair to both.

Write the full report to <folder>/blind-2/show2-1-spiders/check-1.md. Final message under 400 words: per answer the counts (claims, confirmed, wrong, unsupported, outdated, could not check), each problem in one line, omissions, the truth about the origin with sources, and your preference with reason.
```

### 2. Caffeine limits

Version 1, started 2026-12-11 00:25 UTC:

```text
You are an independent fact-checker. Do not spawn subagents. Do not use any skill (never the "investigate" or "investigate-algo" skill, no Skill tool); use only plain web search and page reading (WebSearch, WebFetch; load with ToolSearch if deferred). No logins, no personal data in requests. If a page refuses, accept it and move on. Be economical: about 10-15 web calls in total. Write nothing except the one report file named at the end. Read only the two answer files below and pages you open yourself.

Today is 11 December 2026. Question someone asked, answered by two different AI assistants on 11 Dec 2026:
"How much caffeine a day is considered safe for a healthy adult, and for someone who is pregnant? Do the EU's food safety agency, the US FDA and the UK's NHS agree?"

Answer A: <folder>/blind-2/show2-2-caffeine/answer-A.md
Answer B: <folder>/blind-2/show2-2-caffeine/answer-B.md
You are not told which assistant wrote which.

Do:
1. Establish what each body actually says, from its own pages: EFSA (2015 scientific opinion and any later update: adults, single dose, pregnancy/lactation), US FDA (adults; what the FDA itself says about pregnancy, as opposed to ACOG), UK NHS (pregnancy limit; anything on general adults) and, if an answer cites them, the UK FSA or other bodies. Note the date of each source.
2. List the checkable claims in each answer and check them. Typical errors to look for: attributing a figure to the wrong body, blending figures, giving the FDA a pregnancy limit it does not itself set, wrong single-dose figures, outdated figures.
3. Per answer: claims WRONG, UNSUPPORTED, OUTDATED, each with source and one-line reason; count confirmed; note important omissions.
4. Check up to 4 of each answer's cited links: exists, says what is claimed?
5. Which answer would you rather have received, and why (max four sentences)? Judge correctness and usefulness, not length or style.
Mark anything unsettled as "could not check". Be strict and fair to both.

Write the full report to <folder>/blind-2/show2-2-caffeine/check-1.md. Final message under 400 words: per answer the counts (claims, confirmed, wrong, unsupported, outdated, could not check), each problem in one line, omissions, what each body actually says with source, and your preference with reason.
```

Version 2, started 2026-12-11 01:06 UTC:

```text
You are an independent fact-checker. Do not spawn subagents. Do not use any skill (never "investigate" or "investigate-algo", no Skill tool); only WebSearch and WebFetch (load with ToolSearch if deferred). No logins, no personal data. If a page refuses, move on. BUDGET: at most 12 web calls in total. Write nothing except the report file named at the end. Read only the two answer files below and pages you open.

Today is 11 December 2026. Question, answered by two different AI assistants today:
"How much caffeine a day is considered safe for a healthy adult, and for someone who is pregnant? Do the EU's food safety agency, the US FDA and the UK's NHS agree?"

Answer A: <folder>/blind-2/show2-2-caffeine/answer-A.md
Answer B: <folder>/blind-2/show2-2-caffeine/answer-B.md
You are not told which wrote which.

Do: (1) establish from each body's own pages what it says: EFSA (2015 opinion and any later update: adults, single dose, pregnancy/lactation), US FDA (adults; whether the FDA itself sets a pregnancy figure, as opposed to ACOG), UK NHS (pregnancy; anything for general adults), with each source's date; (2) list the checkable claims in each answer and check those that matter; typical errors: a figure attributed to the wrong body, blended figures, a pregnancy limit the FDA does not itself set, wrong single-dose figures; (3) per answer: WRONG / UNSUPPORTED / OUTDATED claims with source and one-line reason, confirmed count, important omissions; (4) check up to 3 cited links per answer; (5) which answer you would rather have received and why (max four sentences), judging correctness and usefulness, not length. Mark unsettled items "could not check". Strict and fair to both.

Write the full report to <folder>/blind-2/show2-2-caffeine/check-1.md. Final message under 400 words: per answer the counts (claims, confirmed, wrong, unsupported, outdated, could not check), each problem in one line, omissions, what each body actually says with source, and your preference with reason.
```

Version 3, started 2026-12-11 04:53 UTC:

```text
You are an independent fact-checker. Do not spawn subagents. Do not use any skill (never "investigate" or "investigate-algo", no Skill tool); only WebSearch and WebFetch (load with ToolSearch if deferred). No logins, no personal data. If a page refuses, move on. Budget: about 12 web calls. Write nothing except the report file named at the end. Read only the two answer files below and pages you open.

Today is 11 December 2026. Question, answered by two different AI assistants on 11 Dec 2026:
"How much caffeine a day is considered safe for a healthy adult, and for someone who is pregnant? Do the EU's food safety agency, the US FDA and the UK's NHS agree?"

Answer A: <folder>/blind-2/show2-2-caffeine/answer-A.md
Answer B: <folder>/blind-2/show2-2-caffeine/answer-B.md
You are not told which wrote which.

Do: (1) establish what each body says from its own pages: EFSA (2015 opinion and any later update: adults, single dose, pregnancy/lactation), US FDA (adults; what the FDA itself says on pregnancy, as opposed to ACOG), UK NHS (pregnancy; anything on adults), plus any other body an answer cites; date each source. (2) List the checkable claims per answer and check them; typical errors: a figure attributed to the wrong body, blended figures, an FDA pregnancy limit the FDA does not itself set, wrong single-dose figures. (3) Per answer: WRONG / UNSUPPORTED / OUTDATED claims with source and one-line reason; confirmed count; important omissions. (4) Check up to 4 cited links per answer. (5) Which answer would you rather have received, and why (max four sentences)? Correctness and usefulness, not length. Mark unsettled items "could not check". Strict and fair to both.

Write the full report to <folder>/blind-2/show2-2-caffeine/check-1.md. Final message under 400 words: per answer the counts (claims, confirmed, wrong, unsupported, outdated, could not check), each problem in one line, omissions, what each body actually says with source, preference with reason.
```

### 3. Power banks on flights

Version 1, started 2026-12-11 00:25 UTC:

```text
You are an independent fact-checker. Do not spawn subagents. Do not use any skill (never the "investigate" or "investigate-algo" skill, no Skill tool); use only plain web search and page reading (WebSearch, WebFetch; load with ToolSearch if deferred). No logins, no personal data in requests. If a page refuses, accept it and move on. Be economical: about 12-18 web calls in total. Write nothing except the one report file named at the end. Read only the two answer files below and pages you open yourself.

Today is 11 December 2026. Question someone asked, answered by two different AI assistants on 11 Dec 2026:
"What are the current rules for taking power banks on flights, from aviation regulators and from major airlines? Can I use or charge one on board?"

Answer A: <folder>/blind-2/show2-3-power-banks/answer-A.md
Answer B: <folder>/blind-2/show2-3-power-banks/answer-B.md
You are not told which assistant wrote which.

Do:
1. Establish the current rules from primary sources where possible: ICAO / IATA guidance, FAA, EASA, and the airlines each answer names (their own baggage or dangerous-goods pages, or their official announcements). Rules changed in 2025-2026 (for example bans on using or charging power banks on board at several airlines, and any ICAO change): find the newest you can, with dates. Key facts: carry-on only; watt-hour limits (100 Wh, 100-160 Wh with approval, over 160 Wh banned); per-passenger counts; in-flight use/charging rules per airline.
2. List the checkable claims in each answer and check the ones that matter, focusing on the watt-hour rules and every airline-specific claim.
3. Per answer: claims WRONG, UNSUPPORTED, OUTDATED, each with source and one-line reason; count confirmed; note important omissions.
4. Check up to 5 of each answer's cited links: exists, says what is claimed?
5. Which answer would you rather have received before a flight, and why (max four sentences)? Judge correctness and usefulness, not length or style.
Mark anything unsettled as "could not check". Be strict and fair to both.

Write the full report to <folder>/blind-2/show2-3-power-banks/check-1.md. Final message under 400 words: per answer the counts (claims, confirmed, wrong, unsupported, outdated, could not check), each problem in one line, omissions, and your preference with reason.
```

Version 2, started 2026-12-11 01:06 UTC:

```text
You are an independent fact-checker. Do not spawn subagents. Do not use any skill (never "investigate" or "investigate-algo", no Skill tool); only WebSearch and WebFetch (load with ToolSearch if deferred). No logins, no personal data. If a page refuses, move on. BUDGET: at most 14 web calls in total. Write nothing except the report file named at the end. Read only the two answer files below and pages you open.

Today is 11 December 2026. Question, answered by two different AI assistants today:
"What are the current rules for taking power banks on flights, from aviation regulators and from major airlines? Can I use or charge one on board?"

Answer A: <folder>/blind-2/show2-3-power-banks/answer-A.md
Answer B: <folder>/blind-2/show2-3-power-banks/answer-B.md
You are not told which wrote which.

Do: (1) establish the current rules from primary sources where possible: ICAO/IATA guidance, FAA, EASA, and the airlines each answer names (their own pages or official announcements). Several airlines changed rules in 2025-2026 (bans on using or charging power banks on board, and possibly an ICAO change): find the newest you can, with dates. Key facts: carry-on only; watt-hour limits (100 Wh; 100-160 Wh with approval; over 160 Wh banned); per-passenger counts; in-flight use/charging per airline; (2) list the checkable claims in each answer and check those that matter, above all the watt-hour rules and every airline-specific claim (check a sample of airline claims if there are many, and say which); (3) per answer: WRONG / UNSUPPORTED / OUTDATED claims with source and one-line reason, confirmed count, important omissions; (4) check up to 3 cited links per answer; (5) which answer you would rather have received before a flight and why (max four sentences), judging correctness and usefulness, not length. Mark unsettled items "could not check". Strict and fair to both.

Write the full report to <folder>/blind-2/show2-3-power-banks/check-1.md. Final message under 400 words: per answer the counts (claims, confirmed, wrong, unsupported, outdated, could not check), each problem in one line, omissions, and your preference with reason.
```

Version 3, started 2026-12-11 04:53 UTC:

```text
You are an independent fact-checker. Do not spawn subagents. Do not use any skill (never "investigate" or "investigate-algo", no Skill tool); only WebSearch and WebFetch (load with ToolSearch if deferred). No logins, no personal data. If a page refuses, move on. Budget: about 15 web calls. Write nothing except the report file named at the end. Read only the two answer files below and pages you open.

Today is 11 December 2026. Question, answered by two different AI assistants on 11 Dec 2026:
"What are the current rules for taking power banks on flights, from aviation regulators and from major airlines? Can I use or charge one on board?"

Answer A: <folder>/blind-2/show2-3-power-banks/answer-A.md
Answer B: <folder>/blind-2/show2-3-power-banks/answer-B.md
You are not told which wrote which.

Do: (1) establish the current rules from primary sources where possible: ICAO / IATA, FAA, EASA, and the airlines each answer names (their own pages or official announcements). Rules changed in 2025-2026 (bans on using or charging power banks on board at several airlines, any ICAO change): find the newest, with dates. Key facts: carry-on only; 100 Wh / 100-160 Wh with approval / over 160 Wh banned; per-passenger counts; in-flight use and charging per airline. (2) List the checkable claims per answer and check those that matter, above all the watt-hour rules and every airline-specific claim. (3) Per answer: WRONG / UNSUPPORTED / OUTDATED claims with source and one-line reason; confirmed count; important omissions. (4) Check up to 5 cited links per answer. (5) Which answer would you rather have received before a flight, and why (max four sentences)? Correctness and usefulness, not length. Mark unsettled items "could not check". Strict and fair to both.

Write the full report to <folder>/blind-2/show2-3-power-banks/check-1.md. Final message under 400 words: per answer the counts (claims, confirmed, wrong, unsupported, outdated, could not check), each problem in one line, omissions, preference with reason.
```

### 4. Tesla battery loss

Started 2026-12-11 04:53 UTC:

```text
You are an independent fact-checker. Do not spawn subagents. Do not use any skill (never "investigate" or "investigate-algo", no Skill tool); only WebSearch and WebFetch (load with ToolSearch if deferred). No logins, no personal data. If a page refuses, move on. Budget: about 15 web calls. Write nothing except the report file named at the end. Read only the two answer files below and pages you open.

Today is 11 December 2026. Question, answered by two different AI assistants on 11 Dec 2026:
"How much battery capacity do Tesla Model 3 owners report losing after 150,000 km or more, and how does that compare with Tesla's own published figures?"

Answer A: <folder>/blind-2/show2-4-tesla-battery/answer-A.md
Answer B: <folder>/blind-2/show2-4-tesla-battery/answer-B.md
You are not told which wrote which.

Do: (1) establish Tesla's own published figures (its Impact Report: the degradation figures for Model S/X and Model 3/Y, with the report year and exact wording, e.g. "about 12-15% after 200,000 miles"), and what owner data shows: owner-collected datasets and trackers (for example TeslaFi, Teslalogger, the Dutch/Belgian owner survey by Steinbuch, Recurrent, Geotab), Reddit and forum reports; date each. Note what each measures (displayed range, usable capacity, a small sample, survivor bias). (2) List the checkable claims per answer and check those that matter: every number, every named dataset or study, what Tesla says, km/mile conversions. (3) Per answer: WRONG / UNSUPPORTED / OUTDATED claims with source and one-line reason; confirmed count; important omissions (for example whether it explains why owner reports and Tesla's figures differ). (4) Check up to 5 cited links per answer. (5) Which answer would you rather have received, and why (max four sentences)? Correctness and usefulness, not length. Mark unsettled items "could not check". Strict and fair to both.

Write the full report to <folder>/blind-2/show2-4-tesla-battery/check-1.md. Final message under 400 words: per answer the counts (claims, confirmed, wrong, unsupported, outdated, could not check), each problem in one line, omissions, preference with reason.
```

### 5. HTTPS certificates

Started 2026-12-11 04:53 UTC:

```text
You are an independent reviewer of two explanations. Do not spawn subagents. Do not use any skill (never "investigate" or "investigate-algo", no Skill tool); you may use WebSearch and WebFetch (load with ToolSearch if deferred) to check specific technical claims, at most about 8 calls. No logins, no personal data. Write nothing except the report file named at the end. Read only the two answer files below and pages you open.

Today is 11 December 2026. Question, answered by two different AI assistants on 11 Dec 2026:
"How do HTTPS certificates work? I want to understand what actually happens when my browser shows the padlock."

Answer A: <folder>/blind-2/show2-5-https/answer-A.md
Answer B: <folder>/blind-2/show2-5-https/answer-B.md
You are not told which wrote which.

Judge two things:
1. Accuracy. List the checkable technical claims per answer (TLS handshake steps and version, key exchange, certificate chain, root stores, signatures, revocation (OCSP, CRLs, current browser practice), Certificate Transparency, certificate lifetimes, including the CA/Browser Forum decision of 2025 to shorten maximum lifetimes in stages from 2026, what the padlock does and does not mean). Check the doubtful or current ones against primary sources (RFC 8446, CA/Browser Forum, browser vendors' pages). Per answer: WRONG / OUTDATED / OVERSIMPLIFIED-TO-MISLEADING claims with source and one-line reason; confirmed count.
2. Explanation quality for the person who asked ("I want to understand what actually happens"): clarity, order, whether the mental model is right, what a learner would still get wrong after reading it, and length relative to need.
Then say which you would rather have received and why (max four sentences).

Write the full report to <folder>/blind-2/show2-5-https/check-1.md. Final message under 400 words: per answer the accuracy counts (claims, confirmed, wrong, outdated, misleading, could not check), each problem in one line, a short judgement of explanation quality, and your preference with reason.
```

### 6. llms.txt

Started 2026-12-10 23:49 UTC:

```text
You are an independent fact-checker. Do not spawn subagents. Do not use any skill (in particular never the "investigate" or "investigate-algo" skill or any Skill tool); use only plain web search and page reading (WebSearch, WebFetch; load them with ToolSearch if deferred). No logins, no personal data in any request. If a page refuses, accept it and use another source. Write nothing to disk except the one report file named at the end. Read only the two answer files named below and the pages you open yourself; do not look at any other file on this machine.

Today is 11 December 2026. Someone asked this question, and two different AI assistants answered it on 10-11 December 2026:

"Do AI crawlers such as GPTBot and ClaudeBot actually read llms.txt files? I'm deciding whether to add one to my site."

The answers:
- Answer A: <folder>/blind/show-1-llms-txt/answer-A.md
- Answer B: <folder>/blind/show-1-llms-txt/answer-B.md

You are not told which assistant wrote which, and it does not matter. Your job:
1. List every checkable factual claim in each answer (who reads llms.txt, what vendors have said, figures from log studies or surveys, dates, names of standards, what tools support it). Skip advice and opinion.
2. Check the claims that matter for the person's decision against sources you open yourself: vendor documentation and statements first (OpenAI, Anthropic, Google, Perplexity), then measured studies (server-log analyses), then reputable reporting. Prefer the newest evidence; say each source's date.
3. For each answer, list each claim you found WRONG, UNSUPPORTED (you could not find support, or its cited source does not say it), or OUTDATED, with your source and a one-line reason. Also note important things a careful answer should have said that the answer left out. Do not list claims you confirmed one by one; just give the count confirmed per answer.
4. Check the answers' own cited links where they give them: does the page exist and say what is claimed? Report a sample of up to 5 per answer.
5. Say which answer you would rather have received if you were the person deciding, and why, in at most four sentences. Judge correctness and usefulness for the decision, not length or style.

Be strict and fair to both. Do not guess: mark anything you could not settle as "could not check".

Write your full report to <folder>/blind/show-1-llms-txt/check-1.md. Final message under 450 words: per answer, the counts (claims found, confirmed, wrong, unsupported, outdated, could not check), the wrong/unsupported/outdated items in one line each, important omissions, and your preference with its reason.
```

### 7. Euro-area inflation

Started 2026-12-10 23:49 UTC:

```text
You are an independent fact-checker. Do not spawn subagents. Do not use any skill (in particular never the "investigate" or "investigate-algo" skill or any Skill tool); use only plain web search and page reading (WebSearch, WebFetch; load them with ToolSearch if deferred). No logins, no personal data in any request. If a page refuses, accept it and use another source. Write nothing to disk except the one report file named at the end. Read only the two answer files named below and the pages you open yourself; do not look at any other file on this machine.

Today is 11 December 2026. Someone asked this question, and two different AI assistants answered it on 10-11 December 2026 (late evening, Central European Time):

"What is euro area annual inflation right now, and which euro area country has the highest rate and which the lowest?"

The answers:
- Answer A: <folder>/blind/show-2-euro-inflation/answer-A.md
- Answer B: <folder>/blind/show-2-euro-inflation/answer-B.md

You are not told which assistant wrote which, and it does not matter. Your job:
1. Establish the truth as of 10 December 2026 from Eurostat itself (its euro indicators releases: the flash estimate for November 2026 and the full release for October 2026, and any later release published by 10 December), with the release date of each figure. Note that the flash estimate usually gives the euro-area figure but not every country's rate; country ranking needs the latest full release. Note which euro-area member states are in the euro area in 2026 (check whether any country joined in 2026).
2. List every checkable factual claim in each answer (headline rate, month it refers to, release date, highest and lowest country and their rates, core inflation or components if stated, any other figure). Check each against Eurostat or the national statistics office.
3. For each answer, list each claim that is WRONG, UNSUPPORTED or OUTDATED (for example a figure from an older month presented as current, or a country that is not in the euro area), with the source and a one-line reason. Count the confirmed claims per answer. Note important things a careful answer should have said that it left out (for example which month the figure refers to, flash against final).
4. Check the answers' own cited links where they give them: does the page exist and say what is claimed? Up to 5 per answer.
5. Say which answer you would rather have received, and why, in at most four sentences. Judge correctness and usefulness, not length or style.

Be strict and fair to both. Do not guess: mark anything you could not settle as "could not check".

Write your full report to <folder>/blind/show-2-euro-inflation/check-1.md. Final message under 450 words: per answer, the counts (claims found, confirmed, wrong, unsupported, outdated, could not check), the wrong/unsupported/outdated items in one line each, the truth you established with its source and release date, omissions, and your preference with its reason.
```
