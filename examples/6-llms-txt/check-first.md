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
