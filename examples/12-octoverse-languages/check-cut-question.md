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
