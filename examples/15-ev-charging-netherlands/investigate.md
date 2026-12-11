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
