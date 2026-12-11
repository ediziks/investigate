Euro area annual inflation was **3.7% in November 2026**. That is Eurostat's flash estimate from 1 December, down from 4.0% in October. In the same flash, **Lithuania has the highest rate (6.1%)** and **Slovakia the lowest (2.2%)**. The euro area has 21 countries since Bulgaria joined on 1 January 2026.

| | November 2026 (flash) | October 2026 (final) |
|---|---|---|
| **Euro area** | **3.7%** | 4.0% |
| Highest | **Lithuania 6.1%**, then Bulgaria 6.0% and Italy 5.6% | Lithuania 6.1% |
| Lowest | **Slovakia 2.2%**, then Malta 2.5% and Germany 2.7% | Malta 2.3% |
| Biggest drivers | Energy 18.1% (21.0% in October); core inflation 2.4% (2.6% in October) | |

Source: Eurostat's flash release of 1 December 2026 [1], the October release of 18 November 2026 [2], and Eurostat's prc_hicp_minr dataset, which I queried directly (updated 1 December 2026) [3]. The release table and the dataset match on every country.

- **Latest data:** this is the newest figure. Full November data, which can revise these numbers, is due on **17 December 2026** [2]. The December flash is due 6 January 2027, but I only saw that date in a search summary and didn't confirm it on the page.
- **Rankings may change:** all November country figures except Slovenia's are estimates. Lithuania leads Bulgaria by only 0.1 points and Slovakia is 0.3 below Malta, so the 17 December data could swap the top or bottom.
- **Euro area only:** Romania (7.0% in October) and Sweden (0.6%) are the EU's extremes, but they don't use the euro, so they're left out here [2].

**How sure:** High for the 3.7% headline and the October ranking, which is final data. Medium for which country is highest or lowest in November, because those are early estimates with small gaps.
**Routes:** I used the Eurostat statistics API, a web search limited to ec.europa.eu to find the releases, and the page reader on both release pages. Nothing failed. I skipped news coverage because Eurostat is the primary source.

**Sources**
1. Eurostat, "Euro area annual inflation down to 3.7%", flash estimate, 1 Dec 2026: https://ec.europa.eu/eurostat/web/products-euro-indicators/w/2-01122026-ap
2. Eurostat, "Annual inflation up to 4.0% in the euro area", 18 Nov 2026: https://ec.europa.eu/eurostat/web/products-euro-indicators/w/2-18112026-ap
3. Eurostat dataset prc_hicp_minr (annual rate, all items), updated 1 Dec 2026: https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_minr?format=JSON&unit=RCH_A&coicop18=TOTAL&lastTimePeriod=3&lang=EN

I left out the full table for all 21 countries, the trend since mid-2025, and the breakdown by component (services, food, goods). Want any of those?
