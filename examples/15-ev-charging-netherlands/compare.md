# How much does it cost to charge an electric car at home versus at a public fast charger in the Netherlands right now?

Checker preferred: **investigate** · Accuracy (investigate / plain): 94% / 77% · Wrong claims: 0 / 1 · Time: 81 s / 33 s · Cost: $1.04 / $0.46 · Plugin 1.1.0-preview.5

One run per side, checked blind. Generated from the files in this folder; nothing below is edited. [All examples](../README.md)

## The blind checker's verdict

The checker saw the answers only as A and B. Here A = plain Claude, B = investigate.

> I would rather have received Answer B. Its home figure comes from CBS official statistics, and every public-charging figure comes from the current, NDW-based dataset or Fastned's own page, all dated December 2026. Everything I could check was correct. It also tells you which numbers are solid and which are inferred.

## Full answers and checks

<details>
<summary>plain Claude (395 words)</summary>

At home you pay about **€0.30–0.40 per kWh**. At a public fast charger without a subscription you pay about **€0.69–0.77 per kWh**, so roughly twice as much.

**Charging at home** (prices include energy tax and VAT, from comparison sites dated 10–11 Dec 2026)
- **Variable contracts:** about €0.33–0.43/kWh. The middle value is about €0.40. Examples: Vattenfall €0.328, Vandebron €0.357, Energiek €0.377, Eneco €0.401, Mega €0.430.
- **Fixed contracts for new customers:** a 1-year contract averages about €0.327/kWh and a 3-year contract about €0.284/kWh.
- **Dynamic contracts:** these have been expensive this December. Early December averaged about €0.52/kWh before the supplier's markup, and on 3 Dec at 18:00 the price hit a record €1.24/kWh. Charging at night still helps, but it isn't automatically cheap right now.
- Energy tax in 2026 is €0.1109/kWh including VAT. It drops slightly to about €0.1065 in 2027.
- About 10% of the power is lost while charging, so the real cost is slightly higher than the price per kWh.

**Public fast chargers** (prices include VAT, checked 29 Sept 2026; I found no December prices)
| Operator | No subscription | With subscription |
|---|---|---|
| Fastned | €0.77 (€0.69 when paying in the Fastned app) | €0.54 (Gold; the €5.99/month offer ended 31 Oct, so it probably costs more now) |
| Ionity | €0.76 | €0.56 (€5.99/mo) or €0.45 (€11.99/mo) |
| Tesla Supercharger (other car brands) | €0.35–0.70, depending on location and time of day | lower with a membership (about €12/mo) |

The average fast-charging price in the Netherlands is about €0.69/kWh.

**Cost per 100 km** (my own calculation, assuming 18 kWh per 100 km)
- At home: about **€6–7.50**
- Fast charger, no subscription: about **€12.50–14**
- Fast charger with a subscription: about **€8–10**, plus the monthly fee

A subscription only pays off if you fast-charge often. With Ionity's €11.99 plan, for example, you save about €0.31/kWh compared with no subscription, so you break even at about 40 kWh a month. Fast-charging prices change often, so check the operator's app before you go.

Sources:
- [stroomvoorspeller.nl – kosten elektrische auto laden (fast-charging prices checked 29 Sept 2026)](https://stroomvoorspeller.nl/kennisbank/kosten-elektrische-auto-laden)
- [evrijders.nl – snelladen 2026](https://www.evrijders.nl/nieuws/tips-voor-snelladen-buitenland-2026)
- [energievergelijker.nl – stroomprijzen](https://www.energievergelijker.nl/energie-informatie/energierekening/stroomprijzen)
- [energievergelijk.nl – stroomprijs per leverancier](https://www.energievergelijk.nl/energieprijzen/stroomprijs)
- [selectra.nl – Vattenfall tarieven](https://selectra.nl/energie/energieleverancier/vattenfall/tarieven)
- [selectra.nl – Eneco variabel](https://selectra.nl/energie/energieleverancier/eneco/tarieven/variabel)
- [keuze.nl – record stroomprijs 3 december 2026](https://keuze.nl/nieuws/hoogste-stroomprijs-ooit-3-december-2026)
- [mijnenergierapport.nl – dynamisch vs vast](https://mijnenergierapport.nl/van-dynamisch-naar-vast-contract-overstappen/)

</details>

<details>
<summary>investigate (689 words)</summary>

Charging at home costs about **€0.28 per kWh** on an ordinary fixed or variable contract. A public fast charger costs about **€0.63 per kWh** on average if you pay without a subscription, so fast charging is roughly **2 to 2.5 times as expensive**. For a typical 50 kWh charge, that is about **€14 at home versus about €32** at an average fast charger, or €38.50 at Fastned's standard price.

- **Charge at home** if you have a driveway or your own charge point. It is the cheapest option on any normal contract.
- **Use fast chargers** for road trips or if you can't charge at home. If you fast-charge more than a few times a month, a subscription or the operator's app brings the price down a lot (for example €0.77 → €0.54 at Fastned).

## Prices per kWh (including VAT)

| | Price per kWh | 50 kWh charge |
|---|---|---|
| **Home, fixed or variable contract** | **€0.281** (€0.170 for the power + €0.111 energy tax), Nov 2026 [1] | **€14** ✅ |
| Home, dynamic contract (price changes by the hour), monthly average | €0.415 (€0.304 + €0.111 tax), Nov 2026 [1] | €21 |
| Fast charger, national average without a charge card | €0.63 (NDW data, 11 Dec 2026) [2] | €32 |
| Fastned, standard price | €0.77, or €0.69 if you pay in the Fastned app [3] | €38.50 / €34.50 |
| Fastned Gold subscription | €0.54, plus €5.99 a month (offer price until 31 Jan 2027) [3] | €27 |
| Tesla Superchargers, average without a charge card | €0.42 (range €0.37–0.55) [2] | €21 |
| Most expensive networks, average | bp pulse €0.85, Shell Recharge €0.81 [2] | ~€41–42 |
| For reference: a normal (slow) public charge point | €0.48 average [2] | €24 |

Notes on these figures:
- **The home price is the cost per extra kWh.** You pay the fixed grid and supply fees anyway, so they are left out. The cost of buying and installing a wallbox is not included either.
- **Home prices are going up.** The CBS (Statistics Netherlands) supply price rose from €0.138 in April to €0.170 in November. The November figure is provisional [1].
- **The dynamic-contract figure is a monthly average across all hours.** If you charge your car mostly at night or in cheap hours, you may pay less. That's my own inference, not something I measured.
- **Fast-charger prices vary a lot.** The averages per network run from €0.42 to €0.85, and single locations go from €0.26 to €1.02. Prices with a third-party charge card can be different again [2].

**How sure:** Very sure about the home price, which comes from the latest official CBS figures. Sure about Fastned's prices, which I read on Fastned's own tariffs page. The national fast-charger average comes from superlader.nl, a third-party site that works it out from the government's NDW open data. I did not open the NDW data itself. I left out three things:
- Some energy is lost while charging at home, which raises the real cost per kWh in the battery a little.
- Solar panels change the picture. I did not look into how the end of net metering (salderen) affects this.
- I did not search for drivers' own experiences, since the question was about prices.

**Routes:** used CBS StatLine OData, `read_url.py` (superlader.nl, Fastned) and WebSearch. The Fastned URL I guessed first returned 404, and the search found the correct one. I skipped Reddit, Hacker News and Exa because they would not change the numbers.

**Sources**
1. CBS, *Gemiddelde energietarieven voor consumenten* (table 85592NED), updated 2026-12-08, Nov 2026 provisional — https://opendata.cbs.nl/ODataApi/odata/85592NED/TypedDataSet (the official table page: https://www.cbs.nl/nl-nl/cijfers/detail/85592NED)
2. superlader.nl, *Snelladers in Nederland: aantallen, prijzen en kaart*, based on NDW open data, data as of 2026-12-11 — https://superlader.nl/laden/snelladers/
3. Fastned, *Prices, discounts and subscriptions*, no date on the page, read 2026-12-11 — https://www.fastnedcharging.com/en/charging/tariffs

Want me to also work out the cost of a normal public charge point, the break-even point for a Fastned Gold or Ionity subscription, or the impact of solar panels after net metering ends?

</details>

<details>
<summary>Blind check report</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = plain Claude, B = investigate. -->

# Fact-check: home vs. public fast-charging cost in the Netherlands (as of 11 Dec 2026)

Answer B is the better answer. All 16 of its claims I could check hold up against primary sources, and it says what each figure rests on. Answer A gets its supplier prices right, but several of its fast-charging figures are Sept 2026 snapshots taken from one blog, and one of them is contradicted by Fastned's own page.

## 1. What the evidence shows

**Home charging (prices include energy tax and VAT)**
- **CBS 85592NED (official statistics), November 2026:** the electricity supply price is €0.170/kWh and energy tax is €0.11085/kWh, which together give €0.281/kWh. The dynamic-contract supply price is €0.3037, which gives about €0.415/kWh. In April the supply price was €0.1383, so it has risen since.
- **New contracts are dearer than that average.** Energievergelijk.nl on 11 Dec 2026 lists variable contracts from €0.328 (Vattenfall) to €0.430 (Mega). Energievergelijker.nl puts the average new contract at €0.30/kWh. Mijnenergierapport (2 Dec) gives medians of €0.327 for 1-year fixed and €0.284 for 3-year fixed, and these include the 2027 energy tax and fixed costs.
- **Dynamic contracts spiked in early December.** From 1 to 5 Dec they averaged €0.524/kWh (including taxes, before the supplier's markup). On 3 Dec between 18:00 and 18:15 the price hit a record €1.236/kWh (keuze.nl).
- **Energy tax 2027:** about €0.1065/kWh including VAT. The Senate (Eerste Kamer) still has to approve it.

**Public charging (without a subscription or charge card)**
- **National averages:** superlader.nl, which works from the government's NDW open data (data as of 11 Dec), gives an average fast-charging price of €0.63/kWh.
- **Per network:** Fastned €0.77, Ionity €0.76 (locations €0.56–0.82), Tesla €0.42 (€0.37–0.55), bp pulse €0.85, Shell Recharge €0.81.
- **Ordinary slow public charge points:** €0.48 on average.
- **Fastned's own tariffs page:**
  - The standard price is €0.77, with 10% off in the Fastned app (about €0.69).
  - Gold members pay €0.54.
  - The Gold fee is **€5.99/month until 31 Jan 2027**.

So at home you pay about €0.28 per kWh (the official average) to €0.30–0.43 (new contracts). A fast charger costs about €0.63 on average, or €0.77 at the big brands.

## 2. Claim-by-claim check

### Answer A

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Home charging costs €0.30–0.40/kWh | Confirmed for new contracts. The CBS average of €0.281 is lower. | energievergelijker, energievergelijk, CBS |
| 2 | Fast charging without a subscription costs €0.69–0.77 | Confirmed for Fastned and Ionity. As a general range it is too high: the national average is €0.63. | superlader / NDW |
| 3 | Fast charging is roughly twice as expensive | Confirmed | arithmetic |
| 4 | Variable contracts: Vattenfall €0.328, Vandebron €0.357, Energiek €0.377, Eneco €0.401, Mega €0.430 | Confirmed | energievergelijk.nl, 11 Dec |
| 5 | The middle value for variable contracts is about €0.40 | Unsupported. The median of A's own five examples is €0.377. | — |
| 6 | Fixed contracts: 1-year about €0.327, 3-year about €0.284 | Confirmed. These are medians, though, not averages, and they include the 2027 energy tax and fixed costs. | mijnenergierapport |
| 7 | Dynamic contracts in early December averaged about €0.52 before the supplier's markup | Confirmed (€0.524 including taxes) | mijnenergierapport |
| 8 | Record price of €1.24 at 18:00 on 3 Dec | Confirmed | keuze.nl |
| 9 | Energy tax in 2026 is €0.1109 including VAT | Confirmed | CBS |
| 10 | Energy tax in 2027 is about €0.1065 | Confirmed, but A doesn't mention that the Senate still has to approve it | Engie, Wattradar |
| 11 | About 10% of the power is lost while charging | Unsupported as stated. A's own source says 5–10%. | stroomvoorspeller |
| 12 | Fastned €0.77, or €0.69 in the app | Confirmed | Fastned |
| 13 | Fastned Gold €0.54 | Confirmed | Fastned |
| 14 | The Gold €5.99/month offer ended 31 Oct, so it probably costs more now | **Wrong.** Fastned's page says €5.99 until 31 Jan 2027. | Fastned |
| 15 | Ionity €0.76 without a subscription | Confirmed | superlader |
| 16 | Ionity subscriptions: €0.56 at €5.99/month, €0.45 at €11.99/month | Could not check. Secondary sources disagree (€0.54/€0.43 or €0.49/€0.39), and Ionity's own page did not load. | laadpascheck, laadkompas |
| 17 | Tesla charges other brands €0.35–0.70 | Outdated. Current NDW data shows €0.37–0.55, with an average of €0.42. | superlader |
| 18 | Tesla membership costs about €12/month | Confirmed by A's secondary source (€11.99). I did not check Tesla's own site. | stroomvoorspeller |
| 19 | The average Dutch fast-charging price is about €0.69 | Outdated. The current NDW-based average is €0.63. | superlader |
| 20 | The fast-charging prices date from 29 Sept and no December prices were found | Confirmed. This is an honest disclosure. | stroomvoorspeller |
| 21 | Cost per 100 km at 18 kWh | Arithmetic is consistent with A's inputs | — |
| 22 | Ionity break-even at about 40 kWh a month | Arithmetic is correct (€11.99 ÷ €0.31 ≈ 39). The inputs themselves are unverified. | — |
| 23 | Dynamic contracts are expensive this December | Confirmed | mijnenergierapport, keuze |

**Totals for A (23 claims):** 17 confirmed, 1 wrong, 2 outdated, 2 unsupported, 1 could not check.

### Answer B

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Home: €0.281 = €0.170 supply + €0.111 tax, Nov 2026 | Confirmed. It is a CBS average, though, and new variable contracts now cost more. | CBS |
| 2 | Dynamic contract: €0.415 = €0.304 + €0.111, Nov 2026 | Confirmed | CBS |
| 3 | The supply price rose from €0.138 in April to €0.170 in November | Confirmed | CBS |
| 4 | November is provisional; the table was updated 8 Dec | Could not check | — |
| 5 | National fast-charging average €0.63, from NDW data as of 11 Dec | Confirmed | superlader |
| 6 | Fastned €0.77, or €0.69 in the app | Confirmed | Fastned |
| 7 | Fastned Gold €0.54 + €5.99/month until 31 Jan 2027 | Confirmed | Fastned |
| 8 | Tesla €0.42 (€0.37–0.55) | Confirmed | superlader |
| 9 | bp pulse €0.85, Shell Recharge €0.81 | Confirmed | superlader |
| 10 | Slow public charge points €0.48 | Confirmed | superlader |
| 11 | Network averages run from €0.42 to €0.85 | Confirmed | superlader |
| 12 | Single locations range from €0.26 to €1.02 | Confirmed | superlader |
| 13 | superlader works its figures out from NDW open data | Confirmed | superlader |
| 14 | Fast charging is 2–2.5× as expensive | Confirmed (0.63 ÷ 0.281 = 2.24) | arithmetic |
| 15 | 50 kWh charge costs: €14, €21, €32, €38.50, €34.50, €27, €24, €41–42 | Confirmed | arithmetic |
| 16 | A subscription brings Fastned from €0.77 to €0.54 | Confirmed | Fastned |
| 17 | Home is the cheapest option "on any normal contract" | Unsupported. Mega's variable €0.430 is about the same as Tesla's €0.42 average. | energievergelijk, superlader |

**Totals for B (17 claims):** 15 confirmed, 1 unsupported, 1 could not check.

## 3. How each answer describes the strength of its evidence

**Answer B** names a source for every figure and dates it. It ranks its confidence: "very sure" about the CBS figure, "sure" about Fastned, and it says the national average is third-party processing of NDW data it did not open. It marks its dynamic-tariff remark as its own inference and lists what it left out (charging losses, solar panels).

There are two weak spots. First, it presents the CBS €0.281 with "very sure" confidence as what "an ordinary fixed or variable contract" costs. That figure is an average, and someone signing a new variable contract today pays €0.33–0.43. Second, its dynamic figure is November's, so it misses the December spike that Answer A caught.

**Answer A** does say its fast-charging prices are from 29 Sept and that it found none from December, which is honest. Even so, it states those prices flatly, including "the average fast-charging price in the Netherlands is about €0.69". That rests on one blog's Sept snapshot when current NDW-based data exists.

Answer A also speculates without checking ("probably costs more now"), and that turned out wrong. It calls medians "averages" and rounds 5–10% losses up to "about 10%". It gives no confidence levels and relies on comparison sites rather than official data. Its December dynamic-price detail is accurate and useful, though.

## 4. Which answer I would rather have received

I would rather have received Answer B. Its home figure comes from CBS official statistics, and every public-charging figure comes from the current, NDW-based dataset or Fastned's own page, all dated December 2026. Everything I could check was correct. It also tells you which numbers are solid and which are inferred.

Answer A does better on what a new customer pays at home today, and on December's dynamic-price spike. But its fast-charging side is a stale secondary snapshot, it gets the Fastned Gold offer wrong, and it overstates the national average and Tesla's range. On the question's core comparison, B's figures are both more current and better sourced. I'd want just two corrections: new variable contracts now cost €0.33–0.43, and dynamic prices jumped in December.

## Left unchecked (13 web calls used)

- Tesla's own pricing and membership fee.
- Ionity's official subscription prices (the page returned 404 at one address, and at the other the price figures didn't load).
- The Selectra and evrijders pages A cites.
- Whether CBS marks November as provisional.
- How CBS builds its average: existing contracts vs. new offers.
- Whether superlader's Tesla figure is the price for non-Tesla cars.

## Sources
- [CBS 85592NED OData](https://opendata.cbs.nl/ODataApi/odata/85592NED/TypedDataSet)
- [superlader.nl – snelladers](https://superlader.nl/laden/snelladers/)
- [Fastned tariffs](https://www.fastnedcharging.com/en/charging/tariffs)
- [stroomvoorspeller.nl](https://stroomvoorspeller.nl/kennisbank/kosten-elektrische-auto-laden)
- [energievergelijk.nl – stroomprijs](https://www.energievergelijk.nl/energieprijzen/stroomprijs)
- [energievergelijker.nl – stroomprijzen](https://www.energievergelijker.nl/energie-informatie/energierekening/stroomprijzen)
- [mijnenergierapport.nl](https://mijnenergierapport.nl/van-dynamisch-naar-vast-contract-overstappen/)
- [keuze.nl – record 3 Dec](https://keuze.nl/nieuws/hoogste-stroomprijs-ooit-3-december-2026)
- [Engie – energiebelasting 2027](https://www.engie.nl/zakelijk/klantenservice/energiebelasting/wijzigingen)
- [Wattradar – energiebelasting 2027](https://wattradar.nl/energiebelasting-2027)
- [laadpascheck.nl – Ionity](https://laadpascheck.nl/laadpas/ionity)
- [laadkompas.nl – Ionity](https://laadkompas.nl/laadpas/ionity/)

</details>

<details>
<summary>Not counted: check-cut-question.md</summary>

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

</details>
