Rust grew fastest by percentage in GitHub's latest Octoverse report (2026, published 28 October 2026). TypeScript and Python added the most people. GitHub's own text says Rust's community "doubled" among the top languages. Two write-ups that read the numbers off GitHub's chart put it at +162%, ahead of TypeScript (+134%) and Python (+118%). By number of people added, TypeScript gained 3.62 million monthly contributors, Python 3.23 million and JavaScript 1.82 million.

## What the evidence says

| Language | Growth, Sep 2025 → Sep 2026 | Contributors added | Share of merged pull requests with AI involvement |
|---|---|---|---|
| **Rust** | **+162%** (chart reading) [2][3]; GitHub's text: "doubling" [1] | not given | 40.4% [3] |
| TypeScript | +134% [2][3] | **+3.62M**, still #1 overall [1] | 44.1% [3] |
| Python | +118% [2][3] | +3.23M, #2 [1] | 41.1% [3] |
| JavaScript | +86% [3] | +1.82M, #3 [1] | 36.0% [3] |
| Go | +73% [3] | – | 30.1% [3] |
| C# | about +53% [3] | – | 34.4% [3] |
| C++ | about +43% [3] | – | 28.3% [3] |
| Java | +30% [3] | – | 21.2% [3] |

- **How GitHub counts:** a contributor is a distinct account that pushed code, opened a pull request, filed an issue, reviewed or commented in a given month. The activity is credited to the repository's main language [1].
- **GitHub's own point:** the fastest-growing languages (TypeScript, Python, Rust) are also the ones with the most AI involvement in merged pull requests, about 40–44%. Among new repos where GitHub saw signs of an AI agent, 35% were mainly TypeScript, against 24% of new repos without those signs [1]. GitHub frames this as a link it observed. It does not show that agents cause the language choice.
- **Forecast to September 2027:** TypeScript and Python near 13 million monthly contributors each, JavaScript about 7.4 million, every other top-10 language below about 2.2 million [1].

**Caveats**
- **Not in GitHub's text:** the exact percentages don't appear in GitHub's article. They come from TechRepublic and Tony Bai reading GitHub's bubble chart, and Tony Bai marks C# and C++ as approximate. Also, +162% is about 2.6 times the old size, which is more than the "doubling" GitHub's text says.
- **Rust is still small:** its high rate starts from a much smaller base. Tony Bai notes it is not in the top 10 by contributor count [2][3].
- **Not comparable with older reports:** the 2026 report counts private repos too and uses an October–September year. The 2025 report counted public activity only, from September to August. So don't compare 2026 rates with the 2025 report's (for example TypeScript +66% then) [1][4].
- **No niche-language list this time:** the 2025 report had a separate list of fast-growing smaller languages: Luau (Roblox's scripting language) about +194%, Typst about +108%, Astro and Blade [4]. I searched the 2026 article for a list like that and found none.

**How sure:** high on the ranking and the contributor counts, which I read in GitHub's own article [1]. Medium on the exact percentages: they come from two independent readings of GitHub's chart that agree [2][3], but I couldn't check them against GitHub's text. octoverse.github.com loaded only a short title page, so the chart data there is not checked.

**Routes:** WebSearch, Exa search, page reader (github.blog, TechRepublic, tonybai.com; octoverse.github.com gave only its title page). Reddit and HN skipped, since this asks for a report's figures, not opinions.

**Sources**
1. GitHub Blog, "Octoverse: Commits, pushes, reach new highs in 2026 as developers build with agents", 2026-10-28 (edited 2026-11-06): https://blog.github.com/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/
2. TechRepublic, "GitHub Octoverse 2026: TypeScript Leads as Rust Growth Hits 162%", 2026-11-17: https://www.techrepublic.com/article/news-github-octoverse-2026-typescript-rust/
3. Tony Bai, "GitHub Octoverse 2026：AI Agent 正在重塑编程语言格局" (in Chinese), 2026-11-03: https://tonybai.com/2026/11/03/github-octoverse-2026-ai-agents-programming-language-trends/
4. GitHub Blog, Octoverse 2025, 2025-10-28 (updated 2026-02-28): https://blog.github.com/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/

Want the details on the 2025 report's niche-language list, the fastest-growing repositories (Rust and CPython are among them), or the AI-agent data by language?
