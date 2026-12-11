<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = investigate, B = plain Claude. Neutral brief (CHECK-BRIEFS.md), run on 11 December 2026 around 22:40 UTC, a day after the answers; this is the check the tables count. -->

# Fact-check: do GPTBot and ClaudeBot read llms.txt? (Answer A vs Answer B)

I used 20 web calls. Every page I tried loaded; none refused me.

## 1. What the evidence actually shows

- **Ahrefs, the one large study ([page](https://ahrefs.com/blog/llmstxt-study/), published 2026-06-15):**
  - It covers 137,210 domains. 38,360 of them (28%) had a valid llms.txt. About 97% of those files got no requests at all in May 2026.
  - AI bots made 19.5% of all llms.txt requests:
    - agents 10.5%
    - training crawlers 5.3%
    - assistants 2.5%
    - retrieval bots 1.1%
  - GPTBot is the top AI bot. In the agent category, statespace-indexer is first and Claude-Code second.
  - Requests for a missing llms.txt came 98% from humans and 0% from AI bots.
  - Ahrefs' own caveats: a fetch is not proof the file was used, and the sample skews toward SEO-aware sites.
- **Single-site and small-panel log studies:**
  - **Rheinwunder and Richard Lemon:** zero ClaudeBot and GPTBot requests for llms.txt. Rheinwunder checked IP addresses.
  - **Saaslinks and LoudFace:** also zero, but they identified bots by user agent only and did not check IP addresses.
  - **EZY Research** ([page](https://www.ezy.ai/research/do-ai-bots-read-llms-txt)):
    - Across 83 sites over about 12 weeks, OpenAI's crawlers fetched llms.txt 7 times against 3,990 robots.txt fetches. ClaudeBot fetched it 9 times against 3,120.
    - Verification was only partial.
    - EZY sells llms.txt tools, so it has a stake in the result.
- **Studies that found some real fetches:**
  - A brand-new site ([dev.to](https://dev.to/censusadmin/do-ai-crawlers-read-llmstxt-what-three-days-of-server-logs-show-gpn)) logged 5 IP-verified llms-file fetches from Googlebot (3 for llms.txt, 2 for llms-full.txt) and 1 llms.txt fetch from ClaudeBot.
  - [seodima](https://seodima.com/notes/what-ai-crawlers-do-with-llms-txt/) (19 sites) split the IP-verified AI reads of llms.txt as follows:
    - Amazonbot 38%
    - Meta 32%
    - OpenAI bots 16%
    - Anthropic bots 4%
- **What the vendors say:**
  - Google's guide says Google Search doesn't use these files and that they "will neither harm nor help" your ranking.
  - Anthropic's crawler page doesn't mention llms.txt.
  - OpenAI's bots page describes control through robots.txt only. It does link to OpenAI's own llms.txt, but only as a documentation index.
  - Anthropic publishes [its own llms.txt](https://platform.claude.com/llms.txt) for its developer docs.
  - In 2025 John Mueller wrote that "none of them fetch the llms.txt file" ([SER](https://www.seroundtable.com/google-ai-llms-txt-39607.html)).

**Bottom line:** the major crawlers almost never fetch llms.txt, but "almost never" is more accurate than "never".

## 2. Claim by claim

### Answer A

| Claim | Verdict | Source |
|---|---|---|
| 137K sites, about 38K valid files, 97% got no requests in May 2026 | Confirmed | Ahrefs |
| Agents 10.5%, training crawlers 5.3%, AI search 1.1%; GPTBot leads training crawlers | Confirmed (A leaves out assistants at 2.5%) | Ahrefs |
| "Claude Code is the top named agent" | **Wrong**: statespace-indexer is first and Claude-Code second | Ahrefs |
| A fetch doesn't mean the file was used | Confirmed | Ahrefs |
| 404 requests: 98% humans, 0% AI bots | Confirmed | Ahrefs |
| Google quote ("doesn't use them… neither harm nor help") | Confirmed | Google guide |
| Google page "updated 2026-12-02"; Ahrefs "updated 2026-12-03" | Could not check (neither page shows a date) | — |
| OpenAI and Anthropic docs mention only robots.txt; Anthropic page updated 2026-11-04 | Confirmed (the OpenAI page links to its own llms.txt as a docs index only) | OpenAI, Anthropic |
| Rheinwunder: ClaudeBot 4,365 requests, 389 for robots.txt, 0 for llms.txt; GPTBot 532 requests, 0 for llms.txt; October 2026 | Confirmed | Rheinwunder |
| 4,365 of 10,521 "ClaudeBot" requests came from Anthropic's IP ranges | Confirmed | Rheinwunder |
| Richard Lemon: 13,533 ClaudeBot requests, 0 for llms.txt; 31 fetches in 15 days, 2 by an AI agent | Confirmed (the two were Claude-User and CCBot) | Lemon |
| 4,334 of 4,565 "GPTBot" requests came from a vulnerability scanner | Confirmed (the scanner label is the author's guess from the paths requested) | Lemon |
| Reddit: 24 llms.txt requests vs 284 for robots.txt, one week, none from OpenAI, Anthropic or Perplexity | 24 confirmed; 284 and "one week" could not check (not in the comments I could read); the Perplexity part confirmed, OpenAI and Anthropic only implied | Arctic Shift |
| Reddit argument about robots.txt, sitemap and JavaScript-only content | Confirmed | Arctic Shift (Seo_Dom) |
| The three HN quotes; 21 comments; dated 2026-11-20 | Confirmed (the page shows only "20 days ago") | HN |
| Mueller: "temporary crutch…" and, in 2025, "none of them fetch…" | Confirmed | Ahrefs, SER |
| A stale file is worse than none | Confirmed ("second sitemap" is A's own wording) | Rheinwunder |
| Ahrefs sample skews SEO-aware | Confirmed | Ahrefs |
| Coding agents read it "mostly when someone points them at the site" | Partly supported (HN comments only) | HN |
| "No vendor has said either way" about future use | Could not check | — |

**Totals for A:** about 22 confirmed, 1 wrong, 1 partly supported, 3 could not check.

### Answer B

| Claim | Verdict | Source |
|---|---|---|
| Ahrefs: 137k sites, 97% of files got no requests in a month | Confirmed | Ahrefs |
| Ahrefs period "May–June 2026" | **Slightly wrong**: the data is for May; June is the publication date | Ahrefs |
| Bots never asked for llms.txt on sites without one | Confirmed for AI bots; "bots" in general is too broad. B's cited source (the NoHacks podcast) doesn't contain this point. | Ahrefs, NoHacks |
| EZY: 83 sites; OpenAI 3,990 vs 7; ClaudeBot 3,120 vs 9 | Confirmed (B gives no link and doesn't mention EZY's commercial stake) | EZY |
| Saaslinks, Arrivl, Rheinwunder and LoudFace all found "zero **verified**" requests | **Overstated**: Saaslinks and LoudFace did no IP checks; Arrivl logged 22 GPTBot-labelled requests and found zero verified only in a 9-site window | All four pages |
| A new site saw a few verified Googlebot fetches and one from ClaudeBot | Confirmed | dev.to |
| Amazon and Meta crawlers read it more often (19 sites) | Confirmed. B leaves out that the same study counts verified OpenAI reads (16%). | seodima |
| 4,365 of 10,521 ClaudeBot requests verified | Confirmed | Rheinwunder |
| Google: you don't need it for Search, AI Overviews or AI Mode | Confirmed | Google guide |
| Mueller compared it to the meta keywords tag | Confirmed through secondary coverage (April 2025); I did not open the original Reddit post | Search results |
| OpenAI and Anthropic docs cover only robots.txt | Confirmed | OpenAI, Anthropic |
| Anthropic publishes llms.txt for its own docs | Confirmed | platform.claude.com/llms.txt |
| Coding agents (Cursor, Claude Code) load it on purpose | Claude Code partly supported by Ahrefs; Cursor unchecked | Ahrefs |
| "No known downside" | Unsupported; Rheinwunder says an outdated file is worse than none | Rheinwunder |
| No major AI company has said it uses the file | Could not check (it's a negative), but it matches the docs | — |

**Totals for B:** about 10 confirmed, 2 wrong or overstated, 2 unsupported or partly supported, 1 could not check.

## 3. How each answer handles the strength of the evidence

**Answer A** does this well:
- It cites the primary page for nearly every number and dates each one.
- It says that a fetch doesn't mean the content was used, and that the Ahrefs sample leans toward SEO-aware sites.
- It notes that most of the other studies cover one site each, and warns about spoofed bot names.
- Its "How sure" section is sensibly graded.

A's weaknesses:
- It leaves out the contrary data points: the verified fetches in seodima and on the new dev.to site, and EZY's small but non-zero counts. So "every log study I found" reads a little more uniform than the evidence is.
- It gets one Ahrefs detail wrong (the top named agent).

**Answer B** is open about its method: it says its figures come from search summaries and that it didn't open the companies' pages. Its "Exceptions" bullet gives fairer balance than A does. However:
- Inside the body it presents "zero verified" as a uniform fact, when two of the four studies it names did no IP verification.
- It cites Ahrefs through a podcast that doesn't carry the 404 claim.
- It gives no link for EZY and doesn't mention that EZY sells llms.txt tools.
- "No known downside" is stated as fact without a source.

## 4. Which answer I'd rather have received

I'd rather have received Answer A. Nearly all its claims hold up against the primary sources I opened. The numbers come with the date, the source and how each figure was measured, so a site owner can audit them. Its practical advice — add one for developer docs; don't expect more AI traffic or citations; check IP addresses before trusting log counts — follows directly from the evidence. It has one factual slip (Claude-Code is the second-ranked named agent, not the first) and it doesn't mention the few studies that found real fetches. Answer B reaches the same conclusion and deserves credit for mentioning those exceptions and Anthropic's own llms.txt. But it relies on secondhand summaries, mislabels unverified studies as "verified", and claims "no known downside" when a source it cites itself says otherwise. That makes it the less trustworthy of the two, even though its bottom line is about right.

## Left unchecked

- Answer B's Primores, Aria Shaw and yabado sources.
- Mueller's original 2025 Reddit post.
- Whether Cursor actually loads llms.txt.
- The Reddit post body (where the 284 figure probably is).
- Update dates for the Google and Ahrefs pages.
- Whether Lighthouse's llms.txt check is "new".
- The second half of Anthropic's llms.txt file. I read only the first ~100k characters, which was enough to confirm the file exists.
