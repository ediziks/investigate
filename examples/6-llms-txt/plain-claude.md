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
