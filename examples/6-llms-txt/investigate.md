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
