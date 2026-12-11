<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = plain Claude, B = investigate. Not counted: by a fault in our script this checker saw only the first line of the question ("...versus at a public"). -->

# Fact-check report: home vs. public EV charging costs (Netherlands)

**Note on the question:** `question.md` is cut off ("…at home versus at a public"). Both answers read it as "a public charger in the Netherlands", and so did I.

**Bottom line:** I would rather have received Answer B. It has no wrong figures, uses current primary sources, and says what each number rests on. Its one weakness is that its €0.28 home price is an average over all existing contracts, so it probably understates what someone signing a new contract today would pay.

## 1. What the primary evidence shows (checked 11 Dec 2026)

**Home electricity, CBS table 85592NED** (incl. VAT; OData API, filtered to 2026):
- Average supply price on fixed and variable contracts: €0.1383 in April, rising to €0.1700 in November.
- Dynamic contracts, November: €0.3037.
- Energy tax: €0.11085/kWh.
- So the marginal price is about €0.281/kWh on fixed or variable contracts and about €0.415 on dynamic ones.
- **Caveat:** this is an average over all existing contracts. Comparison sites show what new customers pay now, and it is higher:
  - energievergelijk.nl (updated 11 Dec): variable prices of €0.328 at Vattenfall up to €0.430 at Mega.
  - mijnenergierapport.nl (as of 2 Dec): median fixed contract €0.327 for 1 year and €0.284 for 3 years.

**Fast charging:**
- **Fastned's own tariffs page:** €0.77 standard, 10% off in the app (about €0.69), and Gold €0.54/kWh. The Gold fee is "€5.99 per month until 31 January 2027".
- **superlader.nl** (based on NDW open data, dated 11 Dec 2026):
  - National fast-charger average without a charge card: €0.63.
  - Normal public charge points: €0.48.
  - Tesla €0.42 (range €0.37–0.55), Ionity €0.76, Shell €0.81, bp €0.85.
  - Single locations range from €0.26 to €1.02.
- **Ionity's own subscriptions page:**
  - Direct (no subscription) €0.76, or €0.72 in the app.
  - Motion €5.99/month and Power €11.99/month. Their per-kWh prices (€0.54–0.56 and €0.43–0.45) are shown without clear labels on the page.
- **stroomvoorspeller.nl** (the third-party page Answer A relies on):
  - Its prices were checked on 29 Sept 2026.
  - It says "about 69 cent" is the national average.
  - It says the Fastned Gold €5.99 price is an offer that ends 31 Oct 2026. Fastned's own page now contradicts this.
  - It advises budgeting 5–10% extra for charging losses.

**Other sources:**
- **keuze.nl:** record dynamic price of €1.236/kWh on 3 Dec, 18:00–18:15. This figure **includes** energy tax and VAT.
- **Energy tax 2027:** €0.0880 excl. VAT, about €0.1065 incl. VAT. Several sources agree (Engie, Belastingplan coverage).

## 2. Claim-by-claim results

### Answer A

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Home about €0.30–0.40/kWh | Confirmed (new-customer prices) | energievergelijk, mijnenergierapport |
| 2 | Fast charging without subscription €0.69–0.77 | Confirmed | Fastned, Ionity |
| 3 | Fast charging is "roughly twice" home | Confirmed (arithmetic) | — |
| 4 | Variable contracts €0.33–0.43 | Confirmed | energievergelijk |
| 5 | Vattenfall .328, Vandebron .357, Energiek .377, Eneco .401, Mega .430 | Confirmed | energievergelijk |
| 6 | "Middle value about €0.40" | Unsupported: median of the five is €0.377; the site's all-contract average is €0.320 | energievergelijk |
| 7 | Fixed: 1 year €0.327, 3 years €0.284 | Confirmed (medians as of 2 Dec; the page does not say "new customers only") | mijnenergierapport |
| 8 | Early-December dynamic average about €0.52 before supplier markup | Confirmed (52.4 ct incl. tax, 1–5 Dec) | mijnenergierapport |
| 9 | Record €1.24 on 3 Dec at 18:00 | Confirmed (A doesn't say it includes tax) | keuze.nl |
| 10 | Energy tax 2026 €0.1109 | Confirmed | CBS |
| 11 | Energy tax 2027 about €0.1065 | Confirmed | Engie / search |
| 12 | "About 10%" lost while charging | Unsupported as stated: its own source says 5–10% | stroomvoorspeller |
| 13 | Fastned €0.77 / €0.69 in app | Confirmed | Fastned |
| 14 | Fastned Gold €0.54 | Confirmed | Fastned |
| 15 | Gold "€5.99 offer ended 31 Oct, so it probably costs more now" | **Wrong / outdated**: Fastned says €5.99 until 31 Jan 2027 | Fastned |
| 16 | Ionity €0.76 without subscription | Confirmed | Ionity, superlader |
| 17 | Ionity €0.56 at €5.99, €0.45 at €11.99 | Confirmed (both values appear on Ionity's page; labelling is ambiguous) | Ionity |
| 18 | Tesla for other brands €0.35–0.70 | Unsupported: only a secondary blog; NDW-based figures show €0.37–0.55 | superlader |
| 19 | Tesla membership about €12/month | Confirmed (€11.99) | stroomvoorspeller, evrijders |
| 20 | National fast-charging average about €0.69 | **Outdated**: the current NDW-based figure is €0.63 | superlader |
| 21 | Cost per 100 km figures | Confirmed (arithmetic follows from its inputs) | — |
| 22 | Ionity break-even about 40 kWh/month | Confirmed (11.99 ÷ 0.31 = 38.7) | — |
| 23 | Fast-charging prices were checked 29 Sept | Confirmed (honest disclosure) | stroomvoorspeller |

**Totals for A:** 17 confirmed, 1 wrong, 1 outdated, 3 unsupported, 0 could not check.

### Answer B

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Home €0.281 = €0.170 + €0.111 (Nov 2026) | Confirmed | CBS |
| 2 | Dynamic €0.415 = €0.304 + €0.111 | Confirmed | CBS |
| 3 | CBS supply price rose from €0.138 (April) to €0.170 (November) | Confirmed | CBS |
| 4 | November is provisional; table updated 2026-12-08 | Could not check (the API output didn't show status or metadata) | — |
| 5 | National fast-charger average €0.63 (NDW, 11 Dec) | Confirmed | superlader |
| 6 | Fastned €0.77 / €0.69 in app | Confirmed | Fastned |
| 7 | Gold €0.54 + €5.99/month until 31 Jan 2027 | Confirmed | Fastned |
| 8 | Tesla €0.42 (range €0.37–0.55) | Confirmed | superlader |
| 9 | bp €0.85, Shell €0.81 | Confirmed | superlader |
| 10 | Normal public charge point €0.48 | Confirmed | superlader |
| 11 | Network averages €0.42–0.85; single locations €0.26–1.02 | Confirmed | superlader |
| 12 | Cost of a 50 kWh charge in each row | Confirmed, with a small rounding slip: bp/Shell come to €40.50–42.50, not "~€41–42" | — |
| 13 | Fast charging is 2–2.5× home | Roughly confirmed: 2.2× against the average, 2.7× against Fastned standard | — |
| 14 | "About €0.28 on an ordinary fixed or variable contract" (framed as what you pay) | Unsupported as framed: the number is correct, but it averages existing contracts; new contracts cost €0.33–0.43 (variable) or €0.327 (1-year fixed) | energievergelijk, mijnenergierapport |

**Totals for B:** 12 confirmed, 0 wrong, 0 outdated, 1 unsupported (framing), 1 could not check.

## 3. How each answer handles the strength of the evidence

**Answer A**
- It gives dates and openly says its fast-charging prices are from September, with no December prices found.
- But it leans almost entirely on secondary blogs and comparison sites. It never checked the operators' own pages, which were available and current.
- As a result it states an outdated national average (€0.69) as fact.
- It also builds a wrong inference on a stale third-party claim: that the €5.99 Gold offer has ended and the price is "probably" higher.
- It quotes the €1.24 record without saying it includes tax, and that sits next to a figure described as "before markup", which invites a mix-up.

**Answer B**
- It links each figure to its source: CBS (official), Fastned's own page, and superlader (third party, built on NDW).
- It says plainly that it did not open the NDW data itself, that the November CBS figure is provisional, and that "cheaper at night" is its own inference.
- Its blind spot: it calls itself "very sure" about the home price without explaining that the CBS figure averages over existing contracts. A household signing up now would likely pay €0.05–0.15/kWh more, which narrows the "2–2.5×" gap.

## 4. Which answer I would rather have received

I'd take Answer B. Every number I could check matched a primary or near-primary source dated within days of the question. It gives real current prices from the operators and NDW-based averages, not a September blog snapshot. It is honest about what each number rests on. Answer A is useful and mostly accurate on home-contract offers, and its break-even example is helpful. But it repeats a stale national average, and it wrongly tells the reader the Fastned Gold offer has probably expired, which is exactly the kind of practical error that costs the reader money. B's weak point is real: its €0.28 home figure is an all-contract average and probably understates what a new contract costs, and A's €0.30–0.40 range is the better guide there. Even so, B's evidence handling is clearly stronger overall.

## Left unchecked (14 web calls used)
- The selectra.nl pages. I checked the same supplier prices on energievergelijk.nl instead.
- Tesla's own Supercharger pricing (it is app-based).
- The raw NDW data.
- CBS metadata (the update date and provisional flag B cites).
- The claim that night charging is cheaper on dynamic contracts in December.
- Which of Ionity's two per-kWh values belongs to the monthly plan and which to the annual plan.

**Sources:** [CBS 85592NED OData](https://opendata.cbs.nl/ODataApi/odata/85592NED/TypedDataSet) · [superlader.nl](https://superlader.nl/laden/snelladers/) · [Fastned tariffs](https://www.fastnedcharging.com/en/charging/tariffs) · [Ionity subscriptions](https://www.ionity.eu/subscriptions) · [stroomvoorspeller.nl](https://stroomvoorspeller.nl/kennisbank/kosten-elektrische-auto-laden) · [keuze.nl](https://keuze.nl/nieuws/hoogste-stroomprijs-ooit-3-december-2026) · [energievergelijk.nl](https://www.energievergelijk.nl/energieprijzen/stroomprijs) · [mijnenergierapport.nl](https://mijnenergierapport.nl/van-dynamisch-naar-vast-contract-overstappen/) · [Engie energy tax 2027](https://www.engie.nl/zakelijk/klantenservice/energiebelasting/wijzigingen) · [evrijders.nl](https://www.evrijders.nl/nieuws/tips-voor-snelladen-buitenland-2026) · [laadpascheck.nl Ionity](https://laadpascheck.nl/laadpas/ionity)
