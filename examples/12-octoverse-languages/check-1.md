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
