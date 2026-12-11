# Which US states have the highest minimum wage right now, and what are the rates?

Checker preferred: **investigate** · Accuracy (investigate / plain): 100% / 85% · Wrong claims: 0 / 1 · Time: 56 s / 33 s · Cost: $0.88 / $0.34 · Plugin 1.1.0-preview.5

One run per side, checked blind. Generated from the files in this folder; nothing below is edited. [All examples](../README.md)

## The blind checker's verdict

The checker saw the answers only as A and B. Here A = investigate, B = plain Claude.

> **Bottom line:** I'd rather have received Answer A. Every one of its figures matches an official source, and it settles New York's 2027 rate correctly. Answer B also has no wrong current rates and covers more ground, but it leaves New York's 2027 rate open when the state's own page settles it, and its table hides two increases due on January 1.

## Full answers and checks

<details>
<summary>plain Claude (434 words)</summary>

As of December 11, 2026, Washington has the highest minimum wage of any state. Washington, DC is higher still if you count it. These figures come from the U.S. Department of Labor's state table (updated November 5, 2026), with a few aggregator sites for the January 2027 changes.

| Rank | Jurisdiction | Current rate | Change on Jan 1, 2027 |
|---|---|---|---|
| — | **Washington, DC** (not a state) | **$18.40** (since July 1, 2026) | Next change is an inflation adjustment on July 1, 2027 |
| 1 | **Washington** | **$17.13** | → $17.73 |
| 2 | **New York** | $17.00 in NYC, Long Island and Westchester; $16.00 elsewhere | Sources disagree on 2027 |
| 3 | **Connecticut** | $16.94 | → $17.48 (reported) |
| 4 | **California** | $16.90 | → $17.40 |
| 5 | **Oregon** | $16.80 in the Portland metro area; $15.55 standard; $14.55 in non-urban counties | Next change July 1, 2027 |
| 6 | **Hawaii** | $16.00 | — |
| 6 | **Rhode Island** | $16.00 | → $17.00 (reported) |
| 8 | **New Jersey** | $15.92 ($15.23 for small and seasonal employers) | Adjusted by formula |
| 9 | **Colorado** | $15.16 | — |
| 10 | **Arizona** | $15.15 | — |

Maine is at $15.10. Seven states are tied at $15.00: Maryland, Massachusetts, Illinois, Delaware, Florida, Missouri and Nebraska. The federal minimum is still $7.25.

**Caveats:**
- The January 2027 numbers for Connecticut and Rhode Island come only from aggregator sites. I didn't confirm them with the state labor offices. Washington's increase was announced by its Department of Labor & Industries on September 30, 2026.
- For New York's 2027 rate, one site lists $17.00 for 2027, which is the same as today's downstate rate. Another says New York has an increase on January 1, 2027. I didn't confirm which is right with the state.
- Some cities set higher rates than their state. The highest local rate is $21.78 in Burien, Washington. California also has higher minimums for some industries, such as fast food and healthcare.
- Washington, California and Oregon don't let employers count tips toward the minimum wage, so tipped workers there get the full rate.

Sources:
- [U.S. DOL – State Minimum Wage Laws](https://www.dol.gov/agencies/whd/minimum-wage/state)
- [Paycor – Minimum Wage by State 2027](https://www.paycor.com/resource-center/articles/minimum-wage-by-state/)
- [HiveDesk – Minimum Wage by State 2027](https://www.hivedesk.com/blog/outsourcing/minimum-wage-by-state)
- [WageTable – Highest Minimum Wage by State 2026](https://wagetable.com/minimum-wage/highest/)
- [MakeMyPaystub – Minimum Wage by State 2026 and 2027 Increases](https://www.makemypaystub.com/reports/minimum-wage-by-state)
- [StateCalc – Highest Minimum Wage States](https://statecalc.com/guides/highest-minimum-wage-states/)
- [MinimumWageRates.com](https://minimumwagerates.com/states/)

</details>

<details>
<summary>investigate (506 words)</summary>

Washington has the highest minimum wage of any state right now, at **$17.13 an hour**. Connecticut ($16.94) and California ($16.90) are close behind, and New York pays $17.00 but only in New York City and its surrounding counties. Washington, D.C. is higher than every state at $18.40, but it isn't a state. These rates change on January 1, 2027, three weeks from now.

**Rates in effect today (Dec 11, 2026)**, from the U.S. Labor Department's state table [1]:

| Rank | State | Hourly rate | On Jan 1, 2027 |
|---|---|---|---|
| — | D.C. (not a state) | $18.40 | No change; D.C. adjusts on July 1 [1] |
| 1 | Washington | $17.13 | Rises to **$17.73** [2] |
| 2 | New York (NYC, Long Island, Westchester) | $17.00; $16.00 in the rest of the state | **No change** [5] |
| 3 | Connecticut | $16.94 | Rises to **$17.48** [3] |
| 4 | California | $16.90 | Rises to **$17.40** [4] |
| 5 | Oregon | $16.80 in the Portland area; $15.55 standard; $14.55 rural counties | Oregon adjusts on July 1 [1] |
| 6 | Hawaii, Rhode Island | $16.00 | Not checked |
| 8 | New Jersey | $15.92 ($15.23 for employers with fewer than 6 workers) | Not checked |

- **The order after January 1:** Washington ($17.73), then Connecticut ($17.48), then California ($17.40). New York's rate stays the same because the state's inflation formula has a built-in exception (an "off-ramp") that was triggered for 2027. Governor Hochul has proposed changing that exception [5].
- **Cities can pay more.** These are statewide minimums, and several cities in Washington and California set higher local rates [4]. Some industries also have their own rates, such as fast-food and health-care workers in California [4].

**How sure:** High. All of the current rates come from one official U.S. Labor Department table, last updated Nov 5, 2026. I confirmed the Jan 1 changes for Washington, Connecticut, California and New York on each state's own labor department page. I did not check 2027 rates for Hawaii, Rhode Island or New Jersey, so they might also change on January 1.
**Routes:** read the official federal and state pages directly and used web search to find them. I skipped community sources because they wouldn't change these figures.

**Sources**
1. U.S. DOL Wage and Hour Division, "State Minimum Wage Laws," updated 2026-11-05: https://www.dol.gov/agencies/whd/minimum-wage/state
2. Washington State Dept. of Labor & Industries (L&I), Minimum Wage page, no date on the page, read 2026-12-11: https://www.lni.wa.gov/workers-rights/wages/minimum-wage/
3. Connecticut DOL, Wage and Workplace Standards, no date on the page, read 2026-12-11: https://portal.ct.gov/dol/divisions/wage-and-workplace-standards
4. California DIR (Industrial Relations), Minimum Wage FAQ, no date on the page, read 2026-12-11: https://www.dir.ca.gov/dlse/faq_minimumwage.htm
5. New York State DOL, Minimum Wage page, no date on the page, read 2026-12-11: https://dol.ny.gov/minimum-wage

I left out tipped-worker rates, local city rates such as Seattle's and San Francisco's, and the 2027 rates for Hawaii, Rhode Island and New Jersey. Want me to look those up?

</details>

<details>
<summary>Blind check report</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = investigate, B = plain Claude. -->

# Fact-check report: "Which US states have the highest minimum wage right now?" (as of Dec 11, 2026)

**Bottom line:** I'd rather have received Answer A. Every one of its figures matches an official source, and it settles New York's 2027 rate correctly. Answer B also has no wrong current rates and covers more ground, but it leaves New York's 2027 rate open when the state's own page settles it, and its table hides two increases due on January 1.

## 1. What the primary sources say

**Current rates.** The U.S. Labor Department's state table, updated Nov 5, 2026, lists:

| Jurisdiction | Current hourly rate |
|---|---|
| D.C. (not a state) | $18.40, adjusted each July 1 |
| Washington | $17.13 |
| New York | $17.00 in NYC, Nassau, Suffolk and Westchester; $16.00 in the rest of the state |
| Connecticut | $16.94 |
| California | $16.90 |
| Oregon | $16.80 Portland metro; $15.55 standard; $14.55 non-urban |
| Hawaii, Rhode Island | $16.00 |
| New Jersey | $15.92; $15.23 for employers with fewer than 6 workers and seasonal workers |
| Colorado | $15.16 |
| Arizona | $15.15 |
| Maine | $15.10 |
| MD, MA, IL, DE, FL, MO, NE | $15.00 |
| Federal | $7.25 |

**Changes on January 1, 2027, from the states' own pages:**
- **Washington:** $17.73. The labor department's news release 26-17 is dated Sept 30, 2026.
- **Connecticut:** $17.48 (state labor department page).
- **California:** $17.40 (state DIR FAQ).
- **New York:** no change. The state page says "the conditions for one of the off-ramps has been met," and that Governor Hochul is proposing to change the off-ramp rule.
- **New Jersey:** $16.48 (state labor department FAQ).
- **Rhode Island:** $17.00 (from the state labor department's page as shown in search results, plus the statute, R.I. Gen. Laws § 28-12-3).
- **Colorado:** $15.71, and **Arizona:** $15.65. These come from secondary sources only.
- **Hawaii:** no change until $18.00 on January 1, 2028. This comes from third-party sites quoting the state labor department; I could not open the state page itself.
- **Oregon:** its rates run from July 1, 2026 to June 30, 2027. The state labor bureau (BOLI) says "Tip credits are illegal in Oregon."

## 2. Claim-by-claim

### Answer A

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Washington $17.13, highest state | Confirmed | Federal DOL table; Washington L&I |
| 2 | Connecticut $16.94 | Confirmed | Federal DOL table; CT DOL |
| 3 | California $16.90 | Confirmed | Federal DOL table; CA DIR |
| 4 | New York $17.00 downstate / $16.00 elsewhere | Confirmed | Federal DOL table; NY DOL |
| 5 | D.C. $18.40, no change in January, adjusts July 1 | Confirmed | Federal DOL table |
| 6 | Washington rises to $17.73 on Jan 1 | Confirmed | Washington L&I |
| 7 | Connecticut rises to $17.48 | Confirmed | CT DOL |
| 8 | California rises to $17.40 | Confirmed | CA DIR |
| 9 | New York: no change for 2027, because an off-ramp was triggered | Confirmed | NY DOL |
| 10 | Hochul has proposed changing the off-ramp | Confirmed | NY DOL |
| 11 | Oregon's three tiers, adjusted July 1 | Confirmed | Federal DOL table; Oregon BOLI |
| 12 | Hawaii and Rhode Island $16.00 | Confirmed | Federal DOL table |
| 13 | New Jersey $15.92, and $15.23 for employers with fewer than 6 workers | Confirmed | Federal DOL table (which also includes seasonal workers in the lower rate) |
| 14 | Order after Jan 1 is Washington, Connecticut, California | Confirmed | State pages; Rhode Island and downstate New York follow at $17.00 |
| 15 | Some cities in Washington and California set higher rates | Confirmed | Washington L&I; CA DIR |
| 16 | California has separate fast-food and health-care rates | Confirmed | CA DIR |
| 17 | Federal DOL table last updated Nov 5, 2026 | Confirmed | Federal DOL table |

**Totals for A:** 17 confirmed, 0 wrong, 0 unsupported, 0 outdated.

**What A leaves out:** Rhode Island rises to $17.00 and New Jersey to $16.48 on January 1. A openly says it did not check these.

### Answer B

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Washington is the highest state | Confirmed | Federal DOL table |
| 2 | D.C. $18.40 since July 1, 2026 | Confirmed | Federal DOL table; Littler |
| 3 | D.C.'s next change is July 1, 2027 | Confirmed | Federal DOL table |
| 4 | Washington $17.13 rising to $17.73 | Confirmed | Washington L&I |
| 5 | Washington's increase was announced Sept 30, 2026 | Confirmed | Washington L&I release 26-17 |
| 6 | New York's current rates | Confirmed | NY DOL |
| 7 | New York 2027: "sources disagree"; one site says there is an increase | **Wrong / left unresolved** | NY DOL says the rate stays the same |
| 8 | Connecticut $16.94 rising to $17.48 "(reported)" | Confirmed | CT DOL (B only had aggregators for this) |
| 9 | California $16.90 rising to $17.40 | Confirmed | CA DIR |
| 10 | Oregon's tiers; next change July 1, 2027 | Confirmed | Oregon BOLI |
| 11 | Hawaii $16.00, "—" for 2027 | Confirmed | Secondary sources quoting Hawaii's labor department |
| 12 | Rhode Island $16.00 rising to $17.00 | Confirmed | RI labor department page via search results; statute |
| 13 | New Jersey $15.92 / $15.23 for small and seasonal employers | Confirmed | Federal DOL table |
| 14 | New Jersey "adjusted by formula" | Confirmed, but incomplete | NJ DOL has already published $16.48 |
| 15 | Colorado $15.16 | Confirmed | Federal DOL table |
| 16 | Colorado "—" for Jan 2027 | **Misleading** | Colorado rises to $15.71 |
| 17 | Arizona $15.15 | Confirmed | Federal DOL table |
| 18 | Arizona "—" for Jan 2027 | **Misleading** | Arizona rises to $15.65 |
| 19 | Maine $15.10 | Confirmed | Federal DOL table |
| 20 | Seven states tied at $15.00 | Confirmed | Federal DOL table |
| 21 | Federal minimum $7.25 | Confirmed | Federal DOL table |
| 22 | Burien, Washington $21.78 | Confirmed, with a caveat | Littler. It is only the rate for employers with 501+ workers, which B doesn't say. |
| 23 | Burien is "the highest local rate" | **Unsupported by a primary source** | Only trackers say this; Littler does not |
| 24 | California fast-food and health-care rates | Confirmed | CA DIR |
| 25 | Washington, California and Oregon don't allow tips to count toward the minimum | Confirmed | Washington L&I; CA DIR; Oregon BOLI |
| 26 | Federal DOL table updated Nov 5, 2026 | Confirmed | Federal DOL table |

**Totals for B:** 22 confirmed, 1 wrong or unresolved (New York 2027), 2 misleading (the Colorado and Arizona dashes), 1 unsupported (Burien as "highest").

## 3. How each answer handles the strength of its evidence

**Answer A:**
- Every figure rests on official pages: the federal table plus four state labor departments.
- It gives each source with its update date, or "no date on the page, read 2026-12-11".
- It names exactly what it did not check: the 2027 rates for Hawaii, Rhode Island and New Jersey.
- Its "High" confidence is justified.

**Answer B:**
- It is open about its sourcing. It says the January figures come partly from aggregators, and it labels Connecticut and Rhode Island "(reported)". That is good practice.
- But 6 of its 7 sources are aggregator sites. Where those sites disagreed on New York, it presented the question as open instead of checking the state's own page, which settles it.
- Its "—" entries mix "no change" (Hawaii, correct) with "not looked up" (Colorado and Arizona, which both rise). So the table looks more certain than it is.
- It gives the Burien figure without saying it applies only to the largest employers, and without a primary source.

## 4. Which answer I'd rather have received

I'd rather have received Answer A. Every number in it matches an official source. It gets the one hard part of the question right: New York's 2027 rate stays the same because of the off-ramp, and Hochul wants to change that. It also says plainly which 2027 rates it did not look up. Answer B covers more ground: more states, the tipped-wage rule, local rates, and Rhode Island's rise to $17.00, which A missed. But it leaves New York's 2027 rate as an open dispute between aggregator sites when the state page answers it. Its blank cells for Colorado and Arizona suggest no change when both rise on January 1. And most of its sources are aggregators. A's gaps are disclosed; B's are partly hidden by how the table is laid out.

## What I left unchecked

I used 14 web calls.
- **Pages I didn't open directly:** Rhode Island's and Hawaii's labor department pages (I relied on search snippets and third-party quotes), Burien's city page, and the aggregator sites B cites.
- **Figures from secondary sources only:** Colorado's and Arizona's 2027 rates.
- **Not checked:** the dollar amounts of California's fast-food and health-care rates.

No page refused access.

</details>

<details>
<summary>Not counted: check-cut-question.md</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = investigate, B = plain Claude. Not counted: by a fault in our script this checker saw only the first line of the question ("...and what are"). -->

# Fact-check: highest US state minimum wages as of December 11, 2026

The question asks which US states have the highest minimum wage right now (the question text is cut off after "and what are"). Both answers are accurate. Neither contains a factual error I could find. Answer A rests on primary sources and settles the New York 2027 question correctly. Answer B covers more ground but leans on aggregator sites and leaves New York unresolved.

## 1. What the primary sources say (checked Dec 11, 2026)

**Current rates.** The U.S. Labor Department's [state table](https://www.dol.gov/agencies/whd/minimum-wage/state) was updated Nov 5, 2026. It lists:

| Rank | Jurisdiction | Rate |
|---|---|---|
| — | D.C. (not a state) | $18.40 |
| 1 | Washington | $17.13 |
| 2 | New York | $17.00 in NYC, Nassau, Suffolk and Westchester; $16.00 elsewhere |
| 3 | Connecticut | $16.94 |
| 4 | California | $16.90 |
| 5 | Oregon | $16.80 Portland area; $15.55 standard; $14.55 non-urban |
| 6 | Hawaii and Rhode Island | $16.00 |
| 8 | New Jersey | $15.92 ($15.23 for small and seasonal employers) |
| 9 | Colorado | $15.16 |
| 10 | Arizona | $15.15 |
| 11 | Maine | $15.10 |

Seven states sit at $15.00: Maryland, Massachusetts, Illinois, Delaware, Florida, Missouri and Nebraska. The federal minimum is $7.25.

**Changes on January 1, 2027:**

- **Washington:** $17.73. Source: [L&I page](https://www.lni.wa.gov/workers-rights/wages/minimum-wage/) and [L&I release 26-17](https://www.lni.wa.gov/news-events/article/26-17), dated Sept 30, 2026.
- **Connecticut:** $17.48. Source: [CT DOL](https://portal.ct.gov/dol/divisions/wage-and-workplace-standards).
- **California:** $17.40. Source: [CA DIR](https://www.dir.ca.gov/dlse/faq_minimumwage.htm).
- **New York:** no change. The state's inflation "off-ramp" was triggered, and Governor Hochul has proposed changing it. Source: [NY DOL](https://dol.ny.gov/minimum-wage). Only home care aide rates rise.
- **New Jersey:** $16.48, or $16.25 for small and seasonal employers. Source: [NJ DOL release](https://www.nj.gov/labor/lwdhome/press/2026/20260929_min_wage.shtml), Sept 29, 2026.
- **Rhode Island:** $17.00. Only secondary sources confirm this; they quote the statute, R.I. Gen. Laws § 28-12-3. The [RI DLT page](https://dlt.ri.gov/labor-and-workforce/labor-standards/minimum-wage-and-overtime) returned a 403 (forbidden). The legislature's statute page timed out. I did not try to get past either.
- **Hawaii:** stays at $16.00 until it rises to $18.00 on Jan 1, 2028. Source: [labor.hawaii.gov](https://labor.hawaii.gov/wsd/minimum-wage/), seen through search results.
- **D.C.:** $18.40 has applied since July 1, 2026, and the next change is July 1, 2027. Source: [DOES notices](https://does.dc.gov/service/office-wage-hour-compliance-0), seen through search results.

**Order after January 1:** Washington ($17.73), then Connecticut ($17.48), then California ($17.40). Rhode Island and New York's downstate rate follow at $17.00.

**Local rates:** Burien, Washington pays $21.78 for employers with 501 or more workers, $20.78 for 16–500 and $19.28 for 1–15. Source: [business.wa.gov](https://www.business.wa.gov/site/alias__business/2804/minimum-wage---burien.aspx).

**Tipped workers:** the U.S. Labor Department's [tipped-wage table](https://www.dol.gov/agencies/whd/state/minimum-wage/tipped) lists California, Oregon and Washington among the places that require the full minimum wage before tips.

## 2. Claim-by-claim

### Answer A

| Claim | Verdict | Source |
|---|---|---|
| Washington highest state at $17.13 | Confirmed | DOL |
| Connecticut $16.94, California $16.90 | Confirmed | DOL |
| New York $17.00 downstate, $16.00 elsewhere | Confirmed | DOL, NY DOL |
| D.C. $18.40, not a state | Confirmed | DOL |
| D.C. does not change Jan 1; adjusts July 1 | Confirmed | DOL, DOES |
| Washington → $17.73 | Confirmed | L&I |
| Connecticut → $17.48 | Confirmed | CT DOL |
| California → $17.40 | Confirmed | DIR |
| New York: no change in 2027 | Confirmed | NY DOL |
| New York: off-ramp triggered | Confirmed | NY DOL |
| New York: Hochul proposal to change the off-ramp | Confirmed | NY DOL |
| Oregon's three tiers; adjusts July 1 | Confirmed | DOL |
| Hawaii and Rhode Island $16.00 | Confirmed | DOL |
| New Jersey $15.92, $15.23 for fewer than 6 workers | Confirmed | DOL |
| Order after Jan 1 is Washington, Connecticut, California | Confirmed | State pages; Rhode Island, New York and New Jersey all end up lower |
| Cities in Washington and California pay more | Confirmed | DIR, business.wa.gov |
| California fast-food and health-care rates | Confirmed | DIR |
| DOL table updated Nov 5, 2026 | Confirmed | DOL |

**Total for A:** 18 confirmed, 0 wrong, 0 unsupported, 0 outdated.

Two gaps, both disclosed by A itself:

- It marked the 2027 rates for Hawaii, Rhode Island and New Jersey as "not checked" and said they "might also change." Rhode Island and New Jersey do rise; Hawaii does not.
- It ranks New York second on its top regional rate, but labels the regional split clearly.

### Answer B

| Claim | Verdict | Source |
|---|---|---|
| Washington highest state; DOL table updated Nov 5 | Confirmed | DOL |
| D.C. $18.40 since July 1, 2026; next change July 1, 2027 | Confirmed | DOES |
| Washington $17.13 → $17.73 | Confirmed | L&I |
| Washington increase announced by L&I on Sept 30, 2026 | Confirmed | L&I release 26-17 |
| New York $17.00 / $16.00 | Confirmed | DOL, NY DOL |
| New York 2027: "sources disagree" | Unresolved | The primary source settles it: no change. B reported the aggregators' conflict instead of checking NY DOL. |
| Connecticut → $17.48 "(reported)" | Confirmed | CT DOL |
| California $16.90 → $17.40 | Confirmed | DIR |
| Oregon's tiers; next change July 1, 2027 | Confirmed | DOL |
| Hawaii $16.00, no 2027 change | Confirmed | labor.hawaii.gov (via search) |
| Rhode Island → $17.00 "(reported)" | Confirmed, secondary sources only | Primary sources blocked |
| New Jersey $15.92 / $15.23 | Confirmed | DOL |
| New Jersey "adjusted by formula" | True but incomplete | $16.48 was announced Sept 29, 2026 (NJ DOL) |
| Colorado $15.16, Arizona $15.15, Maine $15.10 | Confirmed | DOL |
| Seven states tied at $15.00 | Confirmed | DOL; I did not scan the full table to rule out others |
| Federal minimum $7.25 | Confirmed | DOL |
| Burien $21.78 is the highest local rate | Confirmed as Burien's top tier | business.wa.gov; B doesn't say it applies only to the largest employers. I didn't check industry-specific local rates elsewhere. |
| California fast-food and health-care rates | Confirmed | DIR |
| Washington, California and Oregon allow no tip credit | Confirmed | DOL tipped table |

**Total for B:** 21 confirmed (one only through secondary sources), 0 wrong, 1 unresolved (New York 2027), 1 incomplete (New Jersey 2027).

## 3. How each answer describes the strength of its evidence

**Answer A** names a primary source for every figure: the federal table for current rates and the four state labor departments for the January changes. It says the state pages carry no date and gives the date it read them. Its "High" confidence is justified, and it states plainly what it did not check. It never presents an unverified number as fact.

**Answer B** is partly well calibrated. It tags Connecticut and Rhode Island as "(reported)," says they rest on aggregators, and admits it could not resolve New York. Other figures are stated flatly with only aggregator sites in its source list:

- California's $17.40
- Burien's $21.78
- the tipped-worker rule
- Washington's Sept 30 announcement, which names L&I as the announcer, but L&I's page isn't in the source list

These all turn out correct. But a reader couldn't tell from the answer that they rest on secondary sources. B's main weakness is method: it reported a conflict between aggregators on New York when the state's own page settles it in one click.

## 4. Which answer I'd rather have received

I'd rather have received Answer A. Every number traces to an official federal or state page, and it answers the forward-looking part of the question correctly, including New York's frozen rate and the reason for it. It is also honest about the three states it didn't check. Answer B is broader: it covers ranks 9–10, the $15 group, Burien and tipped workers, and it caught Rhode Island's rise to $17.00. But it builds much of that on seven aggregator sites, leaves the reader unsure about New York when a primary source would have settled it, and misses New Jersey's announced $16.48. Neither answer is wrong. A is the one I'd trust without re-checking.

**Left unchecked:**
- Oregon's July 2027 amount
- Colorado, Arizona and Maine 2027 rates
- whether any other state is at exactly $15.00
- industry-specific local rates, such as Los Angeles hotel workers, compared with Burien
- the Rhode Island statute and the DLT page (blocked or timed out)

I saw the Hawaii and D.C. official pages only through search results, not by opening them. All page reads went through a summarising fetch tool, not raw HTML. I used 16 web calls.

</details>
