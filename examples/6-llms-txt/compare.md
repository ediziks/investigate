# Do AI crawlers such as GPTBot and ClaudeBot actually read llms.txt files? I'm deciding whether to add one to my site.

Checker preferred: **investigate** · Accuracy (investigate / plain): 92% / 71% · Wrong claims: 1 / 1 · Time: 103 s / 35 s · Cost: $1.10 / $0.55 · Plugin 1.1.0-preview.2

One run per side, checked blind. Generated from the files in this folder; nothing below is edited. [All examples](../README.md)

## The blind checker's verdict

The checker saw the answers only as A and B. Here A = investigate, B = plain Claude.

> I'd rather have received Answer A. Nearly all its claims hold up against the primary sources I opened. The numbers come with the date, the source and how each figure was measured, so a site owner can audit them. Its practical advice — add one for developer docs; don't expect more AI traffic or citations; check IP addresses before trusting log counts — follows directly from the evidence. It has one factual slip (Claude-Code is the second-ranked named agent, not the first) and it doesn't mention the few studies that found real fetches. Answer B reaches the same conclusion and deserves credit for mentioning those exceptions and Anthropic's own llms.txt. But it relies on secondhand summaries, mislabels unverified studies as "verified", and claims "no known downside" when a source it cites itself says otherwise. That makes it the less trustworthy of the two, even though its bottom line is about right.

The investigate answer ends its routes line with a pointer meant for the maintainer ("to tell the maintainer"); versions from 1.1.0-preview.3 on no longer show it.

## Full answers and checks

<details>
<summary>plain Claude (467 words)</summary>

Mostly no. Server-log studies from 2026 show that GPTBot, ClaudeBot and the other major AI crawlers fetch robots.txt and normal pages all the time but almost never request llms.txt. None of the major AI companies has said it uses the file for other people's sites.

**What the logs show**
- **Ahrefs, about 137k sites, May–June 2026:** 97% of published llms.txt files got no requests at all in a month. Bots also never asked for llms.txt on sites that didn't have one, so they aren't looking for it.
- **EZY Research, 83 sites:** OpenAI's crawlers fetched robots.txt 3,990 times and llms.txt 7 times. For ClaudeBot the numbers were 3,120 and 9.
- **Several smaller studies, Aug–Oct 2026** (Saaslinks, Arrivl, Rheinwunder, LoudFace): GPTBot, OAI-SearchBot and ClaudeBot made zero verified llms.txt requests.
- **Exceptions:** one new site saw a few IP-verified fetches from Googlebot and one from ClaudeBot. Amazon's and Meta's crawlers read it somewhat more often in one 19-site study.
- **Fake bots:** many requests that claim to be "ClaudeBot" or "GPTBot" come from other IP addresses. One study found only 4,365 of 10,521 "ClaudeBot" requests came from Anthropic's IP ranges. If you check your own logs, verify the IP before trusting the user agent.

**What the companies say**
- **Google:** you don't need llms.txt to appear in Search, AI Overviews or AI Mode. Google's John Mueller compared it to the old meta keywords tag.
- **OpenAI and Anthropic:** their crawler docs only cover robots.txt. Anthropic publishes llms.txt files for its own developer docs, which shows the format can be useful there. It doesn't mean ClaudeBot reads yours.

**Should you add one?**
- **Content site, blog or marketing site, hoping for AI visibility:** don't expect it to help. Spend the effort on fast pages with readable HTML and a robots.txt that allows the bots you want.
- **Developer docs or API references:** it's worth adding. People and coding agents (Cursor, Claude Code and similar) often load `llms.txt` or `llms-full.txt` on purpose to bring docs into a session. That use is real, even though the crawlers ignore it.
- **Either way:** it costs little and has no known downside, so add one if it's easy to generate. It just won't do what most SEO pitches claim.

These figures come from my web search summaries of SEO blogs and log studies. I didn't open the companies' own documentation pages.

Sources:
- [Ahrefs data via NoHacks: 137,000 domains' server logs](https://nohacks.co/episode/229-does-llmstxt-work-what-137000-domains-server-logs-show)
- [Rheinwunder: Who requests llms.txt?](https://rheinwunder.com/en/llm/who-requests-llms-txt/)
- [Arrivl: Does anything actually fetch your llms.txt?](https://arrivl.ai/blog/does-anything-fetch-your-llms-txt)
- [Saaslinks: 14-day server log study](https://saaslinks.net/blog/llms-txt-server-log-study)
- [LoudFace: Who actually reads llms.txt](https://www.loudface.co/blog/llms-txt)
- [seodima: Logs from 19 sites](https://seodima.com/notes/what-ai-crawlers-do-with-llms-txt/)
- [DEV Community: Three days of server logs](https://dev.to/censusadmin/do-ai-crawlers-read-llmstxt-what-three-days-of-server-logs-show-gpn)
- [Primores: Does llms.txt work in 2026](https://primores.org/blog/does-llms-txt-work/)
- [Aria Shaw: What the evidence shows in 2026](https://ariashaw.com/does-llms-txt-actually-work)
- [yabado: Whether it does anything yet](https://yabado.ai/zine/llms-txt-explained)

</details>

<details>
<summary>investigate (858 words)</summary>

**Short answer: mostly no.** Every log study I found shows GPTBot and ClaudeBot regularly fetching robots.txt and ordinary pages while almost never requesting llms.txt. In Ahrefs' study of 137K sites, 97% of llms.txt files got no requests at all in May 2026 [1]. Google says Google Search ignores the file [2]. OpenAI's and Anthropic's crawler docs only mention robots.txt [4][5]. The tools that do read llms.txt are coding agents such as Claude Code, and mostly when someone points them at the site.

- **Add one if** your site has developer docs or an API that people use with coding agents. The file is cheap to publish and those tools do read it [1].
- **Skip it, or don't put much time into it, if** you hope it will get you more visits from ChatGPT or Claude, or more citations in their answers. None of the evidence shows that it does.

## What the evidence says

| Finding | Evidence | Source, date |
|---|---|---|
| Almost no file is ever fetched | Of about 38,000 domains with a valid llms.txt, 97% saw no requests for it in May 2026 | Ahrefs [1], 2026-06-15 |
| Coding agents and training crawlers make most of the AI fetches; search bots barely do | On the 3% of files that got any requests: agents 10.5% (Claude Code is the top named agent), training crawlers 5.3% (GPTBot leads), AI search bots 1.1%. "Fetched" doesn't mean the bot used the content | Ahrefs [1] |
| AI bots don't look for the file on sites that don't have one | Requests for a missing llms.txt came 98% from humans and 0% from AI bots | Ahrefs [1] |
| Google ignores it | "Google Search itself doesn't use them… will neither harm nor help your site's visibility" | Google's AI guide [2], updated 2026-12-02 |
| OpenAI and Anthropic don't mention it | Both crawler pages describe control only through robots.txt and say nothing about llms.txt | OpenAI [4], Anthropic [5], updated 2026-11-04 |
| Single-site logs agree | Verified ClaudeBot: 4,365 requests, 389 of them for robots.txt, 0 for llms.txt. Verified GPTBot: 532 requests, 0 for llms.txt (Oct 2026) | Rheinwunder [6] |
| | ClaudeBot made 13,533 requests and none for llms.txt. The file was fetched 31 times in 15 days, twice by an AI agent | richardlemon.com [7], 2026-10-21 |
| | One week on a new site: 24 llms.txt requests vs 284 for robots.txt, none from OpenAI, Anthropic or Perplexity bots | r/TechSEO [8], 2026-12-08 |

## Voices

- "I've tried replicating a scenario where Claude/ChatGPT would look for this file, but without luck." (HN [9])
- A newsletter owner put instructions for agents in their llms.txt months ago and has not seen "a single one follow the rules in llms.txt yet." (HN [9])
- "AFAIK Claude doesn't look for this file, it needs to be explicitly instructed to." (HN [9])
- On the other side, Google's John Mueller calls it a "temporary crutch, perhaps to save some tokens" for coding tools that read developer docs (quoted by Ahrefs [1]). In 2025 he wrote that "none of them fetch the llms.txt file" [3].

## Risks

- **Effort better spent elsewhere.** One commenter argues the real wins are robots.txt rules that block GPTBot by accident, missing sitemap entries, and content that loads only through JavaScript [8].
- **Fake bot names in your logs.** In one site's logs, 4,334 of 4,565 "GPTBot" requests came from a vulnerability scanner using the name [7]. Only 4,365 of 10,521 "ClaudeBot" requests at Rheinwunder came from Anthropic's IP ranges [6]. Check IP addresses before you trust any count.
- **A stale file is worse than none.** It's a second sitemap you have to keep up to date [6].

**How sure:** High for "GPTBot and ClaudeBot rarely or never fetch it." One large study, several independent log checks, and the vendors' own docs all agree. Ahrefs' sample leans toward SEO-aware sites, and most of the other studies cover one site each. Nobody can rule out future use, and no vendor has said either way.
**Routes:** WebSearch, page reader, Hacker News (1 thread, 21 comments), Reddit through Arctic Shift (1 thread, 10 comments). The Arctic Shift title search returned no data, so I used the date listing instead. Skipped: Exa, and the Ahrefs per-bot raw counts. (to tell the maintainer: /investigate:investigate report)

**Sources**
1. Ahrefs, "We Analyzed 137K Sites: 97% of llms.txt Files Never Get Read", 2026-06-15 (updated 2026-12-03): https://ahrefs.com/blog/llmstxt-study/
2. Google Search Central, AI optimization guide, updated 2026-12-02: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
3. Search Engine Roundtable, "Google Says No AI System Currently Uses LLMs.txt", 2025-06-18: https://www.seroundtable.com/google-ai-llms-txt-39607.html
4. OpenAI, "Overview of OpenAI Crawlers" (undated, read 2026-12-10): https://developers.openai.com/api/docs/bots
5. Anthropic support, crawler article, updated 2026-11-04: https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler
6. Rheinwunder, "Who requests llms.txt?", 2026-11-07 (updated 2026-12-09): https://rheinwunder.com/en/llm/who-requests-llms-txt/
7. Richard Lemon, "I checked who reads my llms.txt", 2026-10-21: https://richardlemon.com/who-reads-my-llms-txt-results/
8. r/TechSEO thread 1yfz2tf, 2026-12-08, read via Arctic Shift: https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=1yfz2tf&limit=9999
9. Hacker News, "Llms.txt and MCP didn't move the needle", 2026-11-20: https://news.ycombinator.com/item?id=50574772

Want the commands to check your own logs, with IP verification, for llms.txt requests, or the details on Chrome Lighthouse's new llms.txt check?

</details>

<details>
<summary>Blind check report</summary>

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

</details>

<details>
<summary>Not counted: check-first.md</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = investigate, B = plain Claude. First check, with a brief written for this question (CHECK-BRIEFS.md); not counted in the tables. -->

# Fact check: "Do GPTBot and ClaudeBot read llms.txt?" (Answers A and B)

Checked 11 Dec 2026 with plain web search and page reads only. Vendor pages first, then log studies, then reporting.

## Sources opened

| Source | Date | What it says (relevant part) |
|---|---|---|
| Google Search Central, AI optimization guide (developers.google.com/search/docs/fundamentals/ai-optimization-guide) | No date on page. Reporting says it was published 15 May 2026 | "You don't need to create new machine readable files, AI text files ... to appear in Google Search". Google Search doesn't use them. Note: llms.txt "will neither harm nor help your site's visibility or rankings in Google Search, as Google Search ignores them." |
| OpenAI, "Overview of OpenAI Crawlers" (developers.openai.com/api/docs/bots) | Undated | Control is through robots.txt (GPTBot, OAI-SearchBot). ChatGPT-User may not follow robots.txt. The page links OpenAI's own llms.txt as its docs index. It does not say GPTBot reads other sites' llms.txt. |
| Anthropic support article 8896518 | 4 Nov 2026 | Control is through robots.txt (ClaudeBot, Claude-User, Claude-SearchBot, Crawl-delay). Since 30 Oct 2026 Anthropic also honours an IETF aipref "no AI training" signal. llms.txt is not mentioned. |
| platform.claude.com/llms.txt | Live | Anthropic publishes an llms.txt for its developer docs. |
| Ahrefs, "We Analyzed 137K Sites: 97% of llms.txt Files Never Get Read" | 15 Jun 2026 (no update date shown) | 137,210 domains. About 38,000 (38,360) have a valid file. 97% of files got 0 requests in May 2026. Breakdown: agents 10.5%, training crawlers 5.3%, assistants 2.5%, retrieval bots 1.1%, SEO tools 21.7%. statespace-indexer leads the agent category at 3.52%. Among named AI tools, GPTBot is first and Claude-Code second. Requests for a missing llms.txt: about 98% human, 0 from AI bots. Quotes Mueller's "temporary crutch, perhaps to save some tokens". Mentions the Lighthouse llms.txt audit. |
| EZY Research, "We Put llms.txt on 83 Websites. OpenAI Read It 7 Times." | 27 Jul 2026 (window 27 Apr to 19 Jul 2026) | robots.txt vs llms.txt fetches: OpenAI 3,990 vs 7; ClaudeBot 3,120 vs 9; Googlebot 5,125 vs 67; Meta-ExternalAgent 172 vs 193. EZY sells llms.txt generation. |
| seodima, logs from 19 sites | 24 Sep 2026 | Share of verified AI-crawler llms.txt reads: Amazonbot 38%, Meta 32%, OpenAI 16%, GoogleOther 5%, Anthropic 4%. |
| Arrivl | Window 25 Aug to 15 Sep 2026 | 9 sites. 0 verified llms.txt requests from GPTBot, OAI-SearchBot or ClaudeBot. |
| Saaslinks | Window 20 Jul to 3 Aug 2026 | One site. 0 llms.txt requests from GPTBot, OAI-SearchBot or ClaudeBot. Identified by user agent, not by IP. |
| LoudFace | Undated, data 25 Sep to 2 Oct 2026 | 0 llms.txt requests from GPTBot, OAI-SearchBot or ClaudeBot. |
| Rheinwunder, "Who requests llms.txt?" | Updated 9 Dec 2026, logs 15 to 22 Oct 2026 | 10,521 "ClaudeBot" requests, of which 4,365 were from verified IPs: 389 for robots.txt, 0 for llms.txt. Verified GPTBot: 532 requests, 0 for llms.txt. FAQ: "an outdated overview is worse than none." |
| richardlemon.com | 21 Oct 2026 | ClaudeBot made 13,533 requests, 0 for llms.txt. The file was fetched 31 times in 15 days, twice by Claude-User. 4,334 of 4,565 "GPTBot" requests came from outside OpenAI's IP ranges (a scanner). |
| dev.to/censusadmin | 4 Nov 2026 | New site, 3 days. IP-verified llms-file fetches: Googlebot 5 (3 of them llms.txt), ClaudeBot 1, GoogleOther 4. OpenAI and Perplexity: none. |
| r/TechSEO 1yfz2tf (via Arctic Shift) | 8 Dec 2026 | First week of a new site: 24 llms.txt requests vs 284 robots.txt, 0 from OpenAI, Anthropic or Perplexity bots. A 10 Dec comment names accidental GPTBot blocks, sitemap gaps and JS-only content. |
| HN 50574772 "Llms.txt and MCP didn't move the needle" | About 20 Nov 2026, 21 comments | All three quotes in Answer A appear verbatim. |
| Search Engine Roundtable 39607 | 18 Jun 2025 | Mueller: "none of them fetch the llms.txt file." |
| Mueller on Reddit (via several reports, e.g. SEJ, Stan Ventures) | 17 Apr 2025 | Compares llms.txt to the keywords meta tag. |
| Vendor-statement search | Dec 2026 | Found no OpenAI, Anthropic or Perplexity statement that their crawlers use third-party llms.txt files. The only pages claiming support are vendor or SEO pages that cite no source. |

## Answer A

About 37 checkable claims. **31 confirmed, 1 wrong, 1 partly wrong or outdated, 1 unsupported, 3 could not check.**

### Wrong
- **"Claude Code is the top named agent" (Ahrefs).** Ahrefs says statespace-indexer leads the agent category (3.52%). Claude-Code is second among named AI tools, after GPTBot.

### Partly wrong or outdated
- **"Both crawler pages describe control only through robots.txt and say nothing about llms.txt."** OpenAI's bots page does mention llms.txt, as a link to OpenAI's own docs index; it says nothing about GPTBot reading other sites' files. Anthropic's page (4 Nov 2026) also describes the IETF aipref training-opt-out signal it has honoured since 30 Oct 2026, so robots.txt is not the only control. The core point still holds: neither vendor says its crawler reads llms.txt.

### Unsupported
- **"It's a second sitemap you have to keep up to date [6]."** Rheinwunder supports "outdated is worse than none" but does not use the "second sitemap" framing.

### Could not check
- The Google guide "updated 2026-12-02": the page shows no date.
- Ahrefs "updated 2026-12-03": the page shows no update date.
- Rheinwunder first published 2026-11-07: only the 9 Dec 2026 update date is visible.

### Cited links (sample of 5)
1. **Ahrefs:** exists and supports the figures, except the Claude Code ranking.
2. **Google guide:** exists, and the quote is accurate (two sentences joined with an ellipsis).
3. **Anthropic support:** exists, is dated 4 Nov 2026, and does not mention llms.txt.
4. **Richard Lemon:** exists, and all figures match.
5. **HN thread:** exists, and the three quotes are verbatim. The Reddit link (Arctic Shift) also matches: 24 vs 284, posted 8 Dec 2026.

### Important omissions
- Some crawlers do read the file more often: Meta-ExternalAgent fetched llms.txt more often than robots.txt in EZY (193 vs 172), and Amazonbot and Meta make up 70% of verified AI-crawler reads in seodima. Googlebot fetched it 67 times in EZY.
- It does not mention EZY's 83-site study, the largest multi-site log study after Ahrefs.
- OpenAI and Anthropic publish llms.txt files for their own docs. That backs up the developer-docs recommendation.
- It does not mention that Anthropic now honours an aipref training signal, which is a real control lever alongside robots.txt.

## Answer B

About 20 checkable claims. **15 confirmed, 1 wrong, 1 unsupported as worded, 1 outdated, 2 could not check.**

### Wrong
- **"Ahrefs ... May–June 2026."** The request data covers May 2026 only. The study was published in June.

### Unsupported as worded
- **"Bots also never asked for llms.txt on sites that didn't have one."** Ahrefs says AI bots made zero such requests and about 98% were human. It does not say no bots of any kind asked. The cited NoHacks page does not contain this point.

### Outdated or incomplete
- **"Their crawler docs only cover robots.txt."** Anthropic's page also covers the aipref training signal (honoured since 30 Oct 2026). OpenAI's page links its own llms.txt.

### Could not check
- That Cursor loads llms.txt or llms-full.txt. Claude Code fetching it is supported by Ahrefs and by Claude-User fetches in the Lemon logs.
- "No known downside." This is closer to opinion, but Rheinwunder says a stale file is worse than none, so it is at least contestable.

### Minor
- "Smaller studies, Aug–Oct 2026": Saaslinks' window was 20 Jul to 3 Aug 2026.
- "Zero verified requests": Saaslinks went by user agent, not IP.

### Cited links (sample of 5)
1. **NoHacks:** exists (5 Aug 2026) and repeats the Ahrefs 137K / 97% / May figures. It does not support the "sites without llms.txt" point.
2. **Arrivl:** exists. Zero verified requests from GPTBot, OAI-SearchBot and ClaudeBot.
3. **Saaslinks:** exists. Zero from the same three bots (user-agent based).
4. **seodima:** exists. 19 sites, Amazon 38% and Meta 32%, which supports the Amazon/Meta exception.
5. **dev.to:** exists. New site, IP-verified Googlebot and one ClaudeBot fetch, as claimed.

Also confirmed: LoudFace and Rheinwunder. EZY is cited without a link; its figures match ezy.ai.

### Important omissions
- No dates on any source.
- No vendor pages were opened. The answer says so itself.
- It does not mention that Google's own guide explicitly says Google Search ignores llms.txt, while Chrome Lighthouse now audits it.
- It gives no measured evidence for the coding-agent use (for example, Ahrefs: Claude-Code is the second named AI fetcher).
- It does not mention that a stale file has a maintenance cost.

## Preference

I would rather have received **Answer A**, by a modest margin.

- Every key figure is dated and traceable, and it checked the vendor pages directly.
- Its errors are minor: a misattributed "top agent" and an overstated "say nothing about llms.txt".
- Answer B is also substantively right, and it adds useful nuance A lacks: the EZY figures and the Meta/Amazon exception.
- But B misdates Ahrefs, overstates the "no bots looked" point, and gives undated sources without having checked vendor documentation. That makes it harder to trust for a decision.

</details>
