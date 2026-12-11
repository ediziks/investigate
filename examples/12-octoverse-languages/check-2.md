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
