# Which programming languages are growing fastest according to GitHub's latest Octoverse report?

Checker preferred: **split: plain Claude in one check, investigate in the other** · Accuracy (investigate / plain) (both checks pooled): 88% / 100% · Wrong claims: 1 / 0 · Time: 57 s / 39 s · Cost: $0.66 / $0.34 · Plugin 1.1.0-preview.5

One run per side, checked blind. Generated from the files in this folder; nothing below is edited. [All examples](../README.md)

## The blind checker's verdicts

The checker saw the answers only as A and B. Here A = plain Claude, B = investigate (check-1.md).

> I would rather have received **Answer A**. It answers the question directly and correctly, every claim checks out against GitHub's post, and its one caveat (text says "doubling", chart says 162%) is exactly the right one. Answer B carries more useful context. Its warning that 2026 rates can't be compared with 2025's is valuable, and A lacks it, as it lacks B's link-versus-cause caution. But B's central evidence claim is wrong: it presents GitHub's own figures as outside chart readings, calls them medium-confidence, and leans on an independence it can't show. It also mixes in figures from one secondary blog. A reader of B ends up less sure of the solid numbers than they should be, and possibly more trusting of the soft ones. For a factual question, accurate calibration matters more than extra detail.

The checker saw the answers only as A and B. Here A = plain Claude, B = investigate (check-2.md).

> **Short version:** answer A has no errors in the claims I checked. Answer B also gets its figures right, but it makes one wrong claim about where the percentages come from, and four of its growth rates and four of its AI shares rest on a single blog. I would still rather have received B, because its caveats are more useful.

## Full answers and checks

<details>
<summary>plain Claude (240 words)</summary>

GitHub's Octoverse 2026 report (published 28 October 2026, data from October 2025 to September 2026) gives two kinds of "fastest", depending on how you measure growth.

**Most new contributors (absolute)** — monthly contributors added, September 2025 to September 2026:

| Language | Contributors added |
|---|---|
| TypeScript | +3.62 million |
| Python | +3.23 million |
| JavaScript | +1.82 million |

GitHub calls these the largest gains among the top 10 languages.

**Fastest growth rate (percentage)** — among the top languages:

| Language | Growth |
|---|---|
| Rust | +162% |
| TypeScript | +134% |
| Python | +118% |
| Java | +30% |

The report's text says Rust "doubled", but its chart gives 162%. Rust started from a much smaller base, so it leads on rate but not on headcount.

**Overall ranking:** TypeScript is still first, ahead of Python and JavaScript. It took the top spot in last year's report. GitHub forecasts about 13.07 million monthly TypeScript contributors by September 2027, against 12.56 million for Python.

The report ties this growth to AI coding agents. In TypeScript, Python and Rust, about 40–44% of merged pull requests had AI involvement, against about 21–34% for Java, C# and C++.

All figures come from GitHub's own post. I checked them there, not just in news coverage.

Sources:
- [GitHub Blog: Octoverse 2026](https://blog.github.com/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/)
- [TechRepublic: TypeScript Leads as Rust Growth Hits 162%](https://www.techrepublic.com/article/news-github-octoverse-2026-typescript-rust/)
- [DataStudios: Octoverse 2026 summary](https://www.datastudios.org/post/github-octoverse-2026-17-9-billion-pushes-agents-start-40-percent-pull-requests)

</details>

<details>
<summary>investigate (668 words)</summary>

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

</details>

<details>
<summary>Blind check report (check-1.md)</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = plain Claude, B = investigate. First of two checks with the full question. -->

# Fact-check: which languages are growing fastest in GitHub's latest Octoverse report?

The report in question is Octoverse 2026, published 28 October 2026. On the core facts the two answers agree with each other and with GitHub's own report. They differ in two ways. Answer B adds context but gets wrong where its key percentages come from. Answer A adds less, and everything it says checks out.

## 1. What the primary evidence says

I opened GitHub's Octoverse 2026 post three times to get exact wording. It was published 28 Oct 2026 and edited 6 Nov 2026.

- **Text:** "TypeScript added 3.62 million monthly contributors, Python 3.23 million, and JavaScript 1.82 million." These were the largest gains among the top 10 languages.
- **Rust in the text:** "Rust grew fastest by percentage among the top languages, doubling in the past year." The text gives no Rust headcount.
- **Chart description, written by GitHub:** "TypeScript … 134% growth and 44.1% AI involvement, followed by Python at 118% and 41.1%. Rust has the highest growth at 162% and 40.4% AI involvement. Java is lowest on both measures at 30% and 21.2%." So these four percentages are GitHub's own published figures, not third-party readings. JavaScript, Go, C# and C++ have no percentages anywhere in GitHub's post.
- **Forecast to September 2027:** TypeScript and Python "near 13 million" each, with chart values of 13.07M and 12.56M. JavaScript is at 7.4M, and every other top-10 language is below about 2.2M. The top-10 list in the forecast chart does not include Rust.
- **AI involvement:** about 40–44% of merged pull requests (PRs) for TypeScript, Python and Rust, and about 21–34% for Java, C# and C++.
- **Agent signals:** among repos created in 2026, TypeScript was the main language in 35% of repos showing signs of an AI agent, against 24% of repos without those signs.
- **Method:** the data runs from 1 Oct 2025 to 30 Sep 2026. "Unless noted, metrics include public and private repositories." A contributor is a distinct account that pushed, opened a PR or issue, reviewed or commented in a month, credited to the repo's main language.
- **Octoverse 2025** (opened to check B's comparison claims): public activity only, 1 Sep 2024 to 31 Aug 2025. TypeScript grew 66.63%. The fast-growing smaller languages were Luau (>194%), Typst (>108%), Astro (>78%) and Blade (>67%).
- **Secondary sources:**
  - Tony Bai (3 Nov 2026) gives Rust 162, TypeScript 134, Python 118, JavaScript 86, Go 73, C# about 53, C++ about 43 and Java 30. He marks C# and C++ as approximate, gives AI shares for all eight languages, and says Rust is not in the top 10.
  - TechRepublic **refused me with a 403**. A search summary confirms its title, date (17 Nov 2026) and the 162%/134% figures, but I did not read the article itself.
  - DataStudios carries the same four percentages but labels them "growth in merged pull requests". That label is wrong: GitHub's chart calls it "language community growth".

## 2. Claim-by-claim

### Answer A

| # | Claim | Verdict |
|---|---|---|
| 1 | Published 28 Oct 2026 | Confirmed (GitHub) |
| 2 | Data covers Oct 2025–Sep 2026 | Confirmed (GitHub methodology) |
| 3 | TypeScript +3.62M, Python +3.23M, JavaScript +1.82M (Sep 2025→Sep 2026) | Confirmed (GitHub text) |
| 4 | Largest gains among the top 10 | Confirmed |
| 5 | Rust +162%, TypeScript +134%, Python +118%, Java +30% | Confirmed (GitHub chart description) |
| 6 | Text says Rust "doubled", chart says 162% | Confirmed ("doubling"; 162% in chart) |
| 7 | Rust leads on rate, not headcount, because it starts from a small base | Confirmed (Rust missing from the top-10 forecast; Tony Bai says so explicitly) |
| 8 | TypeScript first, then Python, then JavaScript | Confirmed |
| 9 | TypeScript took the top spot in last year's report | Confirmed (both reports) |
| 10 | 2027 forecast: TypeScript 13.07M vs Python 12.56M | Confirmed (chart values) |
| 11 | Report ties the growth to AI coding agents | Confirmed in substance; GitHub presents it as an observed association, and A's wording slightly suggests cause |
| 12 | 40–44% vs 21–34% AI involvement | Confirmed |
| 13 | All figures come from GitHub's own post | Confirmed |

**Totals for A:** 13 confirmed, 0 wrong, 0 unsupported, 0 outdated, 0 not checkable.

### Answer B

| # | Claim | Verdict |
|---|---|---|
| 1 | Rust fastest by %; TypeScript and Python added the most people | Confirmed |
| 2 | Published 28 Oct 2026; edited 6 Nov 2026 | Confirmed |
| 3 | GitHub's text says "doubling" | Confirmed |
| 4 | Rust +162%, TypeScript +134%, Python +118% | Confirmed (numbers right; see #15 for where they come from) |
| 5 | TypeScript +3.62M, Python +3.23M, JavaScript +1.82M; ranking 1–2–3 | Confirmed |
| 6 | AI shares: TypeScript 44.1, Python 41.1, Rust 40.4, Java 21.2 | Confirmed (in GitHub's own chart, although B cites only Tony Bai) |
| 7 | AI shares: JavaScript 36.0, C# 34.4, Go 30.1, C++ 28.3 | Could not check against GitHub. They match Tony Bai, and C#/C++ fit GitHub's 21–34% range. |
| 8 | Growth: JavaScript +86, Go +73, C# about 53, C++ about 43 | Could not check against GitHub, which has no such figures. They match Tony Bai. |
| 9 | Java +30% | Confirmed (GitHub chart) |
| 10 | Definition of a contributor | Confirmed |
| 11 | Activity credited to the repo's main language | Confirmed |
| 12 | 35% vs 24% TypeScript share in new repos with agent signs | Confirmed |
| 13 | GitHub shows a link, not cause | Fair reading of the report |
| 14 | 2027 forecast: TypeScript and Python near 13M, JavaScript 7.4M, others below 2.2M | Confirmed |
| 15 | "The exact percentages don't appear in GitHub's article"; they come from TechRepublic and Tony Bai reading the chart | **Wrong** for Rust, TypeScript, Python and Java: GitHub's own chart description states them. Right only for JavaScript, Go, C# and C++. |
| 16 | Tony Bai marks C# and C++ as approximate | Confirmed |
| 17 | 162% is about 2.6× the old size, more than "doubling" | Confirmed (arithmetic) |
| 18 | Rust is not in the top 10 by contributors | Confirmed (Tony Bai; GitHub forecast chart) |
| 19 | 2026 report includes private repos and runs Oct–Sep | Confirmed |
| 20 | 2025 report was public-only and ran Sep–Aug | Confirmed |
| 21 | TypeScript +66% in 2025 | Confirmed (66.63%) |
| 22 | 2025 smaller-language list: Luau about 194%, Typst about 108%, Astro, Blade | Confirmed (GitHub gives ">194%" and ">108%") |
| 23 | No smaller-language list in 2026 | Could not fully check; my reading of the language section found none |
| 24 | The two chart readings are "independent" and agree | **Unsupported.** Both most likely copied GitHub's chart description, and TechRepublic came two weeks after Tony Bai. |
| 25 | Source dates (TechRepublic 17 Nov, Tony Bai 3 Nov, 2025 report updated 28 Feb 2026) | Confirmed (TechRepublic only via search summary) |
| 26 | octoverse.github.com showed only a title page | Could not check (not tried) |
| 27 | Rust and CPython are among the fastest-growing repos | Confirmed |

**Totals for B:** 21 confirmed, 1 wrong, 1 unsupported, 0 outdated, 4 not checkable.

## 3. How each answer describes the strength of the evidence

**Answer A** says all its figures come from GitHub's post, and that is true. It points out the one real tension in the source: the text says "doubling" while the chart says 162%. It uses only the percentages GitHub itself published. It does not tell you that those percentages sit in the chart description rather than the body text. It also does not say the 2027 numbers are forecasts with error, or that its "ties this growth to AI coding agents" rests on an observed link, not shown cause. Its calibration is accurate, but thin.

**Answer B** is much more explicit about what each figure rests on. It cites a source for every table cell and flags several limits:
- the gap between "doubling" and 162%;
- Rust's small base;
- the difference between a link and a cause;
- the C#/C++ figures being approximate;
- the 2025 and 2026 methodologies not being comparable, which is a real and useful warning.

But its main evidence caveat is wrong. It treats GitHub's own published 162/134/118/30% figures as third-party readings of a chart, rates them "medium" confidence, and calls two likely-derivative write-ups "independent". So it **understates** the strength of its central figures. Meanwhile it puts four growth rates and four AI shares that exist only in one secondary blog in the same table as GitHub's numbers. It does cite them, so this is transparent, but it is easy to read past.

## 4. Which answer I would rather have received

I would rather have received **Answer A**. It answers the question directly and correctly, every claim checks out against GitHub's post, and its one caveat (text says "doubling", chart says 162%) is exactly the right one. Answer B carries more useful context. Its warning that 2026 rates can't be compared with 2025's is valuable, and A lacks it, as it lacks B's link-versus-cause caution. But B's central evidence claim is wrong: it presents GitHub's own figures as outside chart readings, calls them medium-confidence, and leans on an independence it can't show. It also mixes in figures from one secondary blog. A reader of B ends up less sure of the solid numbers than they should be, and possibly more trusting of the soft ones. For a factual question, accurate calibration matters more than extra detail.

**What I left unchecked:**
- I could not read the TechRepublic article (403); I relied on the search summary.
- I did not open octoverse.github.com or the DEV Community post.
- I did not confirm from GitHub the secondary-only figures in B: the JavaScript, Go, C# and C++ growth rates and AI shares. GitHub doesn't publish them, so they rest on Tony Bai alone.
- I could not exhaustively check that the 2026 report has no list of fast-growing smaller languages.

I used 9 web calls.

Sources:
- [GitHub Blog: Octoverse 2026](https://blog.github.com/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/)
- [GitHub Blog: Octoverse 2025](https://blog.github.com/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/)
- [Tony Bai, 3 Nov 2026](https://tonybai.com/2026/11/03/github-octoverse-2026-ai-agents-programming-language-trends/)
- [TechRepublic](https://www.techrepublic.com/article/news-github-octoverse-2026-typescript-rust/) (403; search summary only)
- [DataStudios summary](https://www.datastudios.org/post/github-octoverse-2026-17-9-billion-pushes-agents-start-40-percent-pull-requests)

</details>

<details>
<summary>Blind check report (check-2.md)</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = plain Claude, B = investigate. Second check with the full question, run because the checks disagreed; this checker saw no earlier check. -->

# Fact-check: GitHub's Octoverse 2026 and the fastest-growing languages

**Short version:** answer A has no errors in the claims I checked. Answer B also gets its figures right, but it makes one wrong claim about where the percentages come from, and four of its growth rates and four of its AI shares rest on a single blog. I would still rather have received B, because its caveats are more useful.

## 1. What the evidence is

The primary source is GitHub's post "Octoverse: Commits, pushes, reach new highs in 2026 as developers build with agents". It was published 28 Oct 2026 and edited 6 Nov 2026; the edit was about open-source ranking methodology, not languages. I opened it directly.

- **What the article's body text says:**
  - TypeScript is #1 by monthly contributors, then Python, then JavaScript.
  - From Sep 2025 to Sep 2026 they added +3.62M, +3.23M and +1.82M contributors. These are "the largest gains among the top 10".
  - Rust grew fastest by percentage among the top languages, "doubling".
  - In TypeScript, Python and Rust, about 40–44% of merged pull requests had AI involvement. Java, C# and C++ are lower, at about 21–34%.
  - Among repos created in 2026, 35% of those with signs of an AI agent were mainly TypeScript, against 24% of those without.
  - The data covers 1 Oct 2025 to 30 Sep 2026.
  - A contributor is a distinct account each month, "attributed to each repository's primary language (Linguist)".
  - "Unless noted, metrics include public and private repositories."
- **Where the exact percentages are:** only in the alt text of GitHub's bubble chart, not in the body text. It gives Rust 162% (40.4% AI involvement), TypeScript 134% (44.1%), Python 118% (41.1%) and Java 30% (21.2%). It names no other language.
- **Forecast chart alt text:** TypeScript 13.07M, Python 12.56M and JavaScript 7.42M by Sep 2027. C#, Java, Shell, PHP, Go, HCL and C++ fall between 2.12M and 0.88M.
- **Figures that exist only in a secondary source:** Tony Bai (3 Nov 2026) gives JavaScript +86%, Go +73%, C# about 53% and C++ about 43%. He also gives AI shares of 36.0%, 30.1%, 34.4% and 28.3% for those four. He says some rates are approximate readings of GitHub's chart, and that Rust is not in the top 10 by contributor count.
- **Last year's report (Octoverse 2025, opened directly):**
  - Its data covers Sep 2024 to Aug 2025 and counts public activity only.
  - TypeScript grew +66.63%.
  - Its fast-growing smaller languages were Luau (>194%), Typst (>108%), Astro (>78%) and Blade (>67%).
- **A known tension:** 162% means about 2.6 times the old size, but GitHub's text says "doubling". GitHub does not resolve this.
- **A secondary source that gets it wrong:** DataStudios labels the 134% and 162% figures as "growth in merged PRs". That contradicts GitHub's chart, which describes them as growth in the language's community (contributors).

## 2. Claim-by-claim

### Answer A

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Published 28 Oct 2026; data Oct 2025 to Sep 2026 | Confirmed | GitHub 2026 |
| 2 | Contributors added: TypeScript +3.62M, Python +3.23M, JavaScript +1.82M | Confirmed | GitHub 2026 |
| 3 | "Largest gains among the top 10 languages" | Confirmed | GitHub 2026 |
| 4 | Growth: Rust +162%, TypeScript +134%, Python +118% | Confirmed | GitHub chart alt text |
| 5 | Java +30% | Confirmed | GitHub chart alt text |
| 6 | Text says "doubled", chart says 162% | Confirmed | GitHub 2026 |
| 7 | Rust starts from a smaller base | Confirmed | GitHub (bubble size, "larger communities"), Tony Bai |
| 8 | TypeScript #1, ahead of Python and JavaScript | Confirmed | GitHub 2026 |
| 9 | TypeScript took the top spot last year | Confirmed | GitHub 2025 and 2026 |
| 10 | Forecast: TypeScript 13.07M, Python 12.56M | Confirmed | GitHub forecast alt text |
| 11 | AI involvement: TypeScript, Python, Rust about 40–44%; Java, C#, C++ about 21–34% | Confirmed | GitHub 2026 |
| 12 | "All figures come from GitHub's own post" | Confirmed | Every figure is in the post's body or chart alt text |

**Totals for A:** 12 confirmed, 0 wrong, 0 unsupported, 0 outdated, 0 not checked.

One small point of wording: "the report ties this growth to AI coding agents" is acceptable, but A does not say the link is only observed, not shown to be a cause.

### Answer B

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Rust fastest by %; TypeScript and Python added the most; published 28 Oct 2026 | Confirmed | GitHub 2026 |
| 2 | GitHub's text says "doubled" | Confirmed | GitHub 2026 |
| 3 | Growth: Rust +162%, TypeScript +134%, Python +118%, Java +30% | Confirmed | GitHub chart alt text |
| 4 | Contributors added: +3.62M, +3.23M, +1.82M; Rust's count not given | Confirmed | GitHub 2026 |
| 5 | Growth: JavaScript +86%, Go +73%, C# about 53%, C++ about 43% | Unsupported by the primary source | Tony Bai only; not in GitHub's text or alt text |
| 6 | AI shares: Rust 40.4%, TypeScript 44.1%, Python 41.1%, Java 21.2% | Confirmed | GitHub chart alt text |
| 7 | AI shares: JavaScript 36.0%, Go 30.1%, C# 34.4%, C++ 28.3% | Unsupported by the primary source | Tony Bai only. The C# and C++ values fit GitHub's "about 21–34%" range; GitHub gives no AI figures for JavaScript or Go. |
| 8 | Contributor definition, credited to the repo's primary language | Confirmed | GitHub 2026 |
| 9 | 35% vs 24% TypeScript in new repos with and without agent signs | Confirmed | GitHub 2026 |
| 10 | Forecast: about 13M each for TypeScript and Python, JavaScript about 7.4M, others below about 2.2M | Confirmed | GitHub alt text (2.12M) |
| 11 | "The exact percentages don't appear in GitHub's article… they come from TechRepublic and Tony Bai reading GitHub's bubble chart"; "couldn't check them against GitHub's text" | **Wrong** in what it implies | GitHub states 162/134/118/30 itself in the chart's alt text. It is true only of the body text and of the other four languages. |
| 12 | Tony Bai marks C# and C++ as approximate | Confirmed | Tony Bai |
| 13 | 162% is about 2.6 times the old size | Confirmed | Arithmetic |
| 14 | Rust is not in the top 10 by contributor count | Confirmed for Tony Bai | Not checked in TechRepublic (403) |
| 15 | 2026 report includes private repos and runs Oct–Sep; 2025 report was public-only and ran Sep–Aug | Confirmed | Both GitHub posts |
| 16 | 2025 report: TypeScript +66% | Confirmed | 66.63% |
| 17 | 2025 report: Luau about +194%, Typst about +108%, plus Astro and Blade | Confirmed | GitHub 2025 |
| 18 | No niche-language list in 2026 | Confirmed | GitHub 2026 |
| 19 | Source dates: TechRepublic 17 Nov; GitHub 2026 edited 6 Nov; 2025 report updated 28 Feb 2026 | Confirmed | TechRepublic date from the search listing only |
| 20 | octoverse.github.com showed only a title page | Not checked | |
| 21 | Rust and CPython are among the fastest-growing repositories | Not checked | |

**Totals for B:** 15 confirmed, 1 wrong, 2 unsupported by the primary source (8 individual figures from one secondary blog), 0 outdated, 2 not checked.

## 3. How each answer handles the strength of the evidence

**Answer A** states every figure as GitHub's own, and that turns out to be correct: the four percentages really are in GitHub's chart alt text. It flags the "doubled" vs 162% mismatch and Rust's small base. However:
- It does not say the percentages are chart labels rather than statements in the text.
- It does not say the 2026 report counts private repos, so it can't be compared with the 2025 report.
- It does not mention that Rust is outside the top 10 by headcount.
- Two of its three sources are secondary, and DataStudios mislabels the 162% figure (see section 1).

**Answer B** is much more explicit about evidence:
- Each figure carries a source tag.
- It marks the approximate C# and C++ figures.
- It gives confidence levels: high for the ranking and contributor counts, medium for the percentages.
- It flags the methodology break between the 2025 and 2026 reports.
- It says GitHub shows a link between agents and language choice, not a cause.

Its one error runs in the cautious direction. B says the headline percentages come only from third parties reading the chart, so it rates them lower than they deserve: GitHub publishes 162/134/118/30 itself. B also puts four first-party figures and four blog-only figures in the same table. They are tagged, but a reader could easily take them as equally solid.

## 4. Which answer I would rather have received

I would rather have received B, with one correction. Both answers state the core facts correctly: Rust leads on growth rate, and TypeScript, Python and JavaScript lead on people added. B adds the context a careful reader needs to interpret those numbers. It explains that the 2026 figures include private repos and use a different year than 2025, so last year's rates can't be compared. It says Rust is outside the top 10 by headcount, and that the link to AI agents is an observation, not proof of cause. It also tags every figure and says how confident it is. Its mistake understates the evidence instead of overstating it. A is shorter and has no errors in the claims I checked, so it would be the better pick if you only want the headline answer. A also lacks B's caveats, and you can't tell from A which numbers rest on what.

## Not checked

I used 9 web calls.
- TechRepublic's full text: it returned HTTP 403. I used DataStudios as a substitute and saw TechRepublic's content only through a search summary.
- octoverse.github.com.
- B's claim that Rust and CPython are among the fastest-growing repositories.
- GitHub's exact wording on whether agents cause language choice.
- Tony Bai's publication date, beyond what the URL shows.

**Sources**
- [GitHub Blog: Octoverse 2026](https://blog.github.com/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/)
- [GitHub Blog: Octoverse 2025](https://blog.github.com/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/)
- [Tony Bai, 2026-11-03](https://tonybai.com/2026/11/03/github-octoverse-2026-ai-agents-programming-language-trends/)
- [TechRepublic (403; search listing only)](https://www.techrepublic.com/article/news-github-octoverse-2026-typescript-rust/)
- [DataStudios](https://www.datastudios.org/post/github-octoverse-2026-17-9-billion-pushes-agents-start-40-percent-pull-requests)

</details>

<details>
<summary>Not counted: check-cut-question.md</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = plain Claude, B = investigate. Not counted: by a fault in our script this checker saw only the first line of the question ("...according to GitHub's"). -->

# Fact-check: Octoverse 2026, fastest-growing languages

**Bottom line:** Both answers get the core facts right. Answer A has no errors, and all its figures are in GitHub's own post. Answer B has one error, and it is about the evidence itself: it says the key percentages are not in GitHub's article, but they are. On balance I would still rather have received B, for the reasons in section 4.

## 1. What the evidence is

The primary source is GitHub's blog post *"Octoverse: Commits, pushes, reach new highs in 2026 as developers build with agents"*. It was published on 28 Oct 2026 and edited on 6 Nov 2026 to clarify the methodology for the open-source rankings. The data window is 1 Oct 2025 to 30 Sep 2026. Unless the post says otherwise, metrics include public and private repositories.

**What the post's body text says:**
- **Ranking:** TypeScript is first, Python second, JavaScript third.
- **Contributors added (Sep 2025 to Sep 2026):** TypeScript +3.62M, Python +3.23M, JavaScript +1.82M. GitHub calls these "the largest gains among the top 10 languages."
- **Rust:** it "grew fastest by percentage among the top languages, doubling in the past year."
- **AI involvement in merged pull requests:** "about 40% to 44%" for TypeScript, Python and Rust; "between about 21% and 34%" for Java, C# and C++.
- **Agent signal:** among repositories created in 2026, TypeScript was the main language in 35% of those with an observed agent signal, against 24% of those without.
- **Forecast to Sep 2027:** TypeScript 13.07M, Python 12.56M, JavaScript 7.42M monthly contributors.
- **Comparability:** the post says earlier reports used public activity only and a September–August year, so 2026 figures cannot be compared directly with older reports.
- **Niche languages:** the post has no list of small fast-growing languages.

**What the bubble chart's alt text on the same page says:**
- Growth: Rust 162%, TypeScript 134%, Python 118%, Java 30%.
- AI involvement: Rust 40.4%, TypeScript 44.1%, Python 41.1%, Java 21.2%.
- Growth figures for JavaScript, Go, C# and C++ do not appear anywhere on GitHub's page.

**Secondary sources:**
- **Tony Bai's blog (3 Nov 2026):** adds JavaScript 86%, Go about 73%, C# about 53% and C++ about 43%, plus AI-involvement shares for those four languages. It says some values are read off a chart and marks Go, C# and C++ as approximate. It also states that Rust is not in the top 10 by contributor count.
- **GitHub's Octoverse 2025 report:** TypeScript grew 66.63%. The window was Sep 2024 to Aug 2025, public activity only. Its niche list includes Luau >194%, Typst >108%, Astro >78% and Blade >67%.

## 2. Claims checked

### Answer A

| Claim | Verdict | Source |
|---|---|---|
| Published 28 Oct 2026; data from Oct 2025 to Sep 2026 | Confirmed | GitHub 2026 |
| TypeScript +3.62M, Python +3.23M, JavaScript +1.82M; "largest gains among top 10" | Confirmed | GitHub 2026 |
| Rust +162%, TypeScript +134%, Python +118%, Java +30% | Confirmed | GitHub 2026 (chart alt text) |
| Text says "doubled" but the chart says 162% | Confirmed | GitHub 2026 |
| Rust leads on rate, not on headcount; smaller base | Confirmed | Rust is absent from GitHub's top-10 forecast; Tony Bai says so outright |
| TypeScript first, ahead of Python and JavaScript | Confirmed | GitHub 2026 |
| TypeScript took the top spot in last year's report | Confirmed | GitHub 2025 |
| Forecast: TypeScript 13.07M, Python 12.56M | Confirmed | GitHub 2026 |
| AI involvement 40–44% vs 21–34% | Confirmed | GitHub 2026 |
| The report "ties" growth to AI coding agents | Confirmed, with a nuance: GitHub's wording is tentative ("suggests"), and A doesn't say the link is correlational | GitHub 2026 |
| All figures are in GitHub's own post | Confirmed | GitHub 2026 |

**Totals for A:** 11 confirmed, 0 wrong, 0 unsupported, 0 outdated, 0 could not check.

One minor point: A cites DataStudios, which mislabels the growth figures as "growth in merged PRs". A's own numbers do not depend on that page.

### Answer B

| Claim | Verdict | Source |
|---|---|---|
| Published 28 Oct 2026; edited 6 Nov | Confirmed | GitHub 2026 |
| Rust fastest by percentage; TypeScript and Python added the most people | Confirmed | GitHub 2026 |
| Rust +162%, TypeScript +134%, Python +118%, Java +30% | Confirmed | GitHub 2026 (chart alt text) |
| TypeScript +3.62M, Python +3.23M, JavaScript +1.82M | Confirmed | GitHub 2026 |
| AI involvement: TypeScript 44.1, Python 41.1, Rust 40.4, Java 21.2 | Confirmed | GitHub 2026 (B cites only Tony Bai) |
| JavaScript +86%, Go +73%, C# ~53%, C++ ~43%, and their AI shares (36.0 / 30.1 / 34.4 / 28.3) | Matches Tony Bai, which B attributes correctly. Not in GitHub's post, so these rest on one blogger's chart reading | Tony Bai; absent from GitHub 2026 |
| "Tony Bai marks C# and C++ as approximate" | Confirmed but incomplete: Go is also marked approximate | Tony Bai |
| Definition of a contributor | Confirmed | GitHub 2026 |
| 35% vs 24% of new agent-signal repos are TypeScript | Confirmed (B omits "repos created in 2026") | GitHub 2026 |
| GitHub shows a link, not causation | Confirmed (GitHub says "suggests") | GitHub 2026 |
| Forecast: about 13M / 13M / 7.4M / others below 2.2M | Confirmed | GitHub 2026 |
| **"The exact percentages don't appear in GitHub's article… couldn't check them against GitHub's text"** | **Wrong.** All four headline figures are in the alt text on GitHub's page. The claim is true only for JavaScript, Go, C# and C++ | GitHub 2026 |
| 162% ≈ 2.6×, which is more than "doubling" | Confirmed | Arithmetic |
| Rust not in the top 10 by contributors | Confirmed | Tony Bai; consistent with GitHub's forecast chart |
| 2026 includes private repos and uses Oct–Sep; 2025 was public-only and Sep–Aug | Confirmed | GitHub 2026 and 2025 |
| TypeScript +66% in the 2025 report | Confirmed (66.63%) | GitHub 2025 |
| 2025 niche list: Luau ~194%, Typst ~108%, Astro, Blade | Confirmed (">194%", ">108%") | GitHub 2025 |
| No niche list in 2026 | Confirmed | GitHub 2026 |
| Tony Bai dated 3 Nov; 2025 report updated 28 Feb 2026 | Confirmed | Tony Bai; GitHub 2025 |
| TechRepublic dated 17 Nov 2026, and that it reads the chart | Could not check (TechRepublic returned 403) | — |
| octoverse.github.com showed only a title page | Could not check (not attempted) | — |

**Totals for B:**
- 18 confirmed.
- 1 wrong.
- 1 rests on a single secondary source (the four extra languages). B discloses this, so I don't count it as wrong.
- 2 could not check.

## 3. How each describes the strength of the evidence

**Answer A** states every figure flatly and says it checked them in GitHub's post. That is true, so presenting them as established is justified. A also flags the "doubled" vs 162% mismatch.

What A leaves out:
- The 2026 methodology changed (private repos, a new window), so its growth rates cannot be compared with 2025's.
- The counts are accounts, not people.
- The agent link is only correlational.

**Answer B** is much more explicit about what each figure rests on. It cites a source per cell, separates GitHub's own text from secondary chart readings, covers the methodology break and Rust's small base, and states its confidence level. Its calibration goes wrong in one place, in the cautious direction. It rates the headline percentages "medium" confidence and says GitHub's article doesn't contain them, when GitHub's page does. Those four figures deserve the same "high" rating as the contributor counts.

The figures that really are weak are JavaScript, Go, C# and C++, which rest on one blog. B labels those correctly, though it should also have said that Go is marked approximate.

## 4. Which answer I'd rather have received

I'd rather have received Answer B. Both answers get the substance right: Rust grows fastest by rate, TypeScript and Python add the most contributors, and TypeScript stays first. B adds what a careful reader needs to use those numbers:
- what a "contributor" is;
- that the 2026 figures cannot be compared with the 2025 report;
- that Rust is outside the top 10 by size;
- that the agent link is correlational;
- a source and confidence level for each figure.

Its one error, saying the headline percentages aren't in GitHub's post, understates certainty rather than inventing it, so it misleads less than an overclaim would. A is cleaner and fully accurate, and would be the better pick for someone who only wants the headline. But it leaves out the methodology caveats that keep a reader from comparing this year's growth rates with older Octoverse figures.

## Limits of this check

- **Web calls:** 8 of the 25 allowed.
- **TechRepublic:** returned 403. I didn't try to get around it. Instead I checked another secondary source (DataStudios) and the search-result snippet, which confirms TechRepublic's headline "Rust Growth Hits 162%". TechRepublic's date and body are unchecked.
- **octoverse.github.com:** not opened.
- **The bubble chart image:** not inspected visually. I relied on its alt text.

**Sources:**
- [GitHub Blog: Octoverse 2026](https://blog.github.com/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/)
- [GitHub Blog: Octoverse 2025](https://blog.github.com/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/)
- [Tony Bai: GitHub Octoverse 2026](https://tonybai.com/2026/11/03/github-octoverse-2026-ai-agents-programming-language-trends/)
- [DataStudios: Octoverse 2026 summary](https://www.datastudios.org/post/github-octoverse-2026-17-9-billion-pushes-agents-start-40-percent-pull-requests)
- [TechRepublic (blocked, 403)](https://www.techrepublic.com/article/news-github-octoverse-2026-typescript-rust/)

</details>
