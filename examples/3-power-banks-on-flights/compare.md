# What are the current rules for taking power banks on flights, from aviation regulators and from major airlines? Can I use or charge one on board?

Checker preferred: **investigate** · Accuracy (investigate / plain): 92% / 84% · Wrong claims: 1 / 0 · Time: 345 s / 35 s · Cost: $2.70 / $0.54 · Plugin 1.1.0-preview.2

One run per side, checked blind. Generated from the files in this folder; nothing below is edited. [All examples](../README.md)

## The blind checker's verdict

The checker saw the answers only as A and B. Here A = plain Claude, B = investigate.

> **I'd rather have received answer B.** Its regulator section rests on the actual documents: ICAO via IATA's reproduction of the addendum, EASA, and Delta. Its quotes match those documents word for word. It correctly reports the IATA change for 1 January 2027, which A wrongly calls unconfirmed. It also tells the reader, row by row, which facts rest on a news report or an archive copy. That makes its errors (overhead bins, ANA) easy to spot and small in scope. A is broader and makes no outright wrong claims. But it rests entirely on secondary guides, puts an airline rule under ICAO, and states a weakly sourced United date and an "everywhere" rule as fact. A reader can't tell which of its claims are solid. A is still useful for the airlines B skipped: Ryanair allows use outside taxi, take-off and landing, while easyJet, Air France/KLM and India ban it.

The investigate answer ends its routes line with a pointer meant for the maintainer ("to tell the maintainer"); versions from 1.1.0-preview.3 on no longer show it.

## Full answers and checks

<details>
<summary>plain Claude (684 words)</summary>

Short answer: you can bring a power bank in your cabin bag, but on many airlines you can't use it during the flight, and recharging it on board is now banned on international flights. Rules vary by airline, so check your carrier's page.

## Regulators

**ICAO (applies to international flights since 27 March 2026)**
- No more than **2 power banks** per passenger, in the cabin only.
- **You can't recharge a power bank on board.**
- ICAO *recommends* against using one to charge your devices, but leaves the final call to each airline.
- Size limits: under 100 Wh is fine. 100–160 Wh needs the airline's approval in advance. Over 160 Wh isn't allowed on passenger planes at all. One source says airlines following IATA rules may stop accepting banks over 100 Wh from 1 January 2027. I couldn't confirm this in IATA's own documents.
- Keep it within reach (seat pocket or under the seat), not in the overhead bin. That way crew can see it and deal with it if it overheats.

**EASA (Europe):** Its Safety Information Bulletin 2025-03 *recommends* that you don't use or recharge power banks on board. It isn't a legal ban, but many European airlines have turned it into one.

**FAA/TSA (US):** Power banks must go in carry-on, never checked luggage. There's no federal limit on how many you can bring on domestic flights. Each airline sets its own rules.

**India (DGCA):** Since 4 January 2026, charging from a power bank is banned on all flights to, from and within India.

## Major airlines

| Airline | Can you use it to charge a device? | Limits |
|---|---|---|
| Lufthansa Group (LH, Swiss, Austrian, Brussels, Eurowings, Edelweiss, Air Dolomiti, ITA) | **No** (since 15 Jan 2026) | 2; not in the overhead bin |
| Air France / KLM | **No** use or recharging | 2 |
| Emirates | **No** (since 1 Oct 2025) | **only 1**, under 100 Wh, rating visible |
| Singapore Airlines / Scoot, Thai | **No** | 2 |
| Korean Air, Asiana and their low-cost airlines | **No** (since 26 Jan 2026) | |
| easyJet, TAP, Norwegian, Widerøe | **No** | |
| Ryanair | Yes, except during taxi, takeoff and landing | 2, up to 100 Wh |
| Delta | Yes, except during taxi, takeoff and landing | |
| Southwest | Yes, but it must be **visible**, not in a bag | **only 1**, up to 100 Wh; can't recharge it from seat power |
| American | Yes, if it stays visible | |
| United | Yes; banned from overhead bins since 1 Mar 2026 | sources disagree on the Wh limit |

## In practice
- **Charging your phone from the seat's USB port or socket is still allowed everywhere.** The restrictions only apply to the power bank itself.
- Make sure the Wh or mAh rating is printed on the bank. Some airlines (e.g. KLM, Emirates) can refuse banks without a visible rating.
- If your cabin bag gets checked at the gate, take the power bank out first.
- To work out Wh: mAh × 3.7 V ÷ 1000. A 20,000 mAh bank is about 74 Wh, which is fine. 27,000 mAh is about 100 Wh, right at the limit.

**Caveat:** Most of these sources are travel guides that summarise the official rules, plus an airline comparison table checked in Sept–Oct 2026. I didn't read the ICAO, EASA or airline pages directly, and some details conflict (e.g. United's Wh limit, the start date for Singapore Airlines). Before you fly, check your airline's dangerous-goods or baggage page.

Sources:
- [Wego – new power bank rules 2026](https://blog.wego.com/new-power-bank-rules-on-flights-in-2026/)
- [AirlineRatings – new airline power bank rules](https://www.airlineratings.com/articles/new-airline-power-bank-rules-what-passengers-need-to-know-)
- [Power bank rules 2026: ICAO, FAA, UK CAA, EASA](https://powerbankonplane.com/power-bank-rules-2026/)
- [VoyageHacks – power bank rules for 38 airlines](https://voyagehacks.com/en/travel-gear/power-bank-rules-by-airline/)
- [Air Gazette – why 2026 rules got stricter](https://www.airgazette.com/power-bank-on-airplane)
- [Aerospace Global News – airline rules 2026](https://aerospaceglobalnews.com/news/power-bank-rules-airlines-2026/)
- [HeyBMX – United, IATA limits, airline-by-airline](https://heybmx.com/blogs/news/power-bank-rules-on-planes-the-2026-update-every-traveler-needs)
- [Platinum Flyer – lithium battery rules 2026](https://platinumflyer.com/lithium-battery-power-bank-rules-flights-2026/)
- [Pakkna – SAS, Norwegian, Widerøe](https://www.pakkna.com/guide/power-bank-on-planes/)

</details>

<details>
<summary>investigate (1134 words)</summary>

**Short answer:** You can bring a power bank on almost any flight. It must go in your carry-on bag or on you, never in checked luggage. Usually the limit is two power banks of up to 100 Wh each; 101–160 Wh needs the airline's OK first. **Recharging the power bank itself on board** is banned under the international rules from ICAO, the UN aviation agency, since 27 March 2026, and by every airline I checked. **Using it to charge your phone** depends on the airline:
- **Allowed:** the big US airlines. Delta bars it during taxi, takeoff and landing. American and Southwest require the power bank to stay in sight while in use.
- **Banned:** Lufthansa Group, Emirates, Singapore Airlines, Korean Air and Asiana, and JAL and ANA.

Either way, plug your phone into the seat's own socket or USB port if there is one.

To work out watt-hours (Wh): mAh × 3.7 ÷ 1,000. A 20,000 mAh power bank is about 74 Wh, so it's fine everywhere. A 30,000 mAh one is about 111 Wh, so it needs approval, and from 2027 many airlines won't take it at all.

## Regulators

| Who | Rule | Source |
|---|---|---|
| **ICAO** (international flights, since 27 Mar 2026) | Carry-on only. Two power banks per person at most. "Must not be recharged while on board." "Should not be used to recharge" a phone or other device on board. That last part is advice, not a ban. | [1][2] |
| **IATA** (airline industry body) | The 101–160 Wh option ICAO still allows "will not be carried into" IATA's rulebook. The new edition takes effect **1 Jan 2027**, so many airlines are expected to stop accepting power banks over 100 Wh. | [3] |
| **FAA** (US) | Carry-on only. No quantity limit up to 100 Wh for personal use. Two spares of 101–160 Wh with the airline's approval. Over 160 Wh is forbidden. The FAA notes that airlines may set stricter limits. | [4] |
| **EASA** (EU, advice only, May 2025) | "Using or charging power banks is not forbidden but strongly discouraged." Keep it on your person where you can watch it. | [5] |
| **Japan's transport ministry (MLIT), via JAL** | Since 24 Apr 2026, on flights to and from Japan: two power banks at most, each 160 Wh or less. No charging the power bank, and no using it to charge devices. | [6] |

The ICAO two-power-bank limit doesn't show on the FAA's page. My reading: US domestic flights follow FAA rules, and the airlines' own two-per-person limits fill the gap.

## Airlines

| Airline | Carry | Use it to charge your phone? | Recharge the power bank on board? | Source |
|---|---|---|---|---|
| Lufthansa Group (Lufthansa, SWISS, Austrian, Brussels, Eurowings, ITA…) | 2, ≤100 Wh (100–160 Wh with approval), not in the overhead bin | ❌ since 15 Jan 2026 | ❌ | [7] |
| Emirates | **1**, under 100 Wh | ❌ since 1 Oct 2025 | ❌ | [8] |
| Singapore Airlines | 2, ≤100 Wh (100–160 Wh with approval) | ❌ | ❌ | [9][10] |
| Korean Air, Asiana, Jin Air, Air Busan, Air Seoul | carry-on, not in the overhead bin | ❌ since 26 Jan 2026 | ❌ | [11] |
| JAL / ANA | 2, ≤160 Wh | ❌ since 24 Apr 2026 | ❌ | [6] |
| Delta | 2, ≤100 Wh "with no exceptions" | ✅ except during taxi, takeoff and landing | ❌ | [12] |
| American | 2, ≤100 Wh | ✅ if it stays visible and within reach | ❌ | [13] |
| United | 2 | ✅ (no ban stated) | ❌ from aircraft power | [14] |
| Southwest | **1**, ≤100 Wh, since 20 Apr 2026 | ✅ if visible (rule from 2025) | ❌ from seat power | [15] (news report, not Southwest's own page) |

Every airline listed keeps power banks out of the overhead bins. Some bans make an exception for medical devices: Lufthansa allows power banks to run essential ones.

**What to do:** check your airline's page before you fly, because rules have changed every few months. On a flight with two airlines, the stricter rule applies (my inference). Make sure the Wh rating is printed on the power bank: JAL refuses unlabelled ones, and Emirates requires the capacity to be shown.

**How sure:** High on the ICAO, IATA, FAA and EASA rules and on most airline rules, since those come from their own pages or documents. Less sure on three. Southwest comes from a news report about an internal memo, because its help page returned "not found." Korean Air's page blocked my reader, so that row comes from a Korea Times report. The Lufthansa and JAL pages were archive copies from April and October 2026. Not checked: the UK CAA, China (its 3C certification-mark rule for domestic flights), Qantas, Ryanair and other carriers. Routes: web search plus a page reader (direct, a reading service, and archive copies); Korean Air: HTTP 403; Southwest help page: 404; ICAO explanatory note: bot check; Delta and United pages moved, then found by search; Reddit and other community routes skipped (a rules question, not an opinion one). (to tell the maintainer: /investigate:investigate report)

**Sources**
1. ICAO, "New power bank restrictions will safeguard international aviation", 27 Mar 2026 — https://www.icao.int/news/new-power-bank-restrictions-will-safeguard-international-aviation
2. ICAO Doc 9284, Addendum No. 1, 27 Mar 2026 — https://www.icao.int/sites/default/files/publications/DocSeries/9284_2025_2026_add_01_en.pdf
3. IATA, "Changes Regarding Power Banks" (guidance for airlines), 31 Mar 2026 — https://www.iata.org/contentassets/90f8038b0eea42069554b2f4530f49ea/guidance-to-operators---power-banks.pdf
4. FAA, "Airline Passengers and Batteries" (undated, read 11 Dec 2026) — https://www.faa.gov/hazmat/packsafe/airline-passengers-and-batteries
5. EASA press release on SIB 2025-03, 28 May 2025 — https://easa.europa.eu/en/newsroom-and-events/press-releases/easa-publishes-new-recommendations-managing-risks-lithium
6. JAL, "Updates to the Handling of Power Banks Onboard Aircraft (From April 24, 2026)" (archive copy, 20 Oct 2026) — https://www.jal.co.jp/jp/en/info/2026/other/260330/
7. Lufthansa Group, "Power banks on board: updated regulations starting 15 January 2026", 12 Jan 2026 (archive copy, 15 Apr 2026) — https://business.lufthansagroup.com/eg/en/program/experts/news/power-banks-on-board--updated-regulations-from-january-2026
8. Emirates media centre, 30 Sep 2025 — https://www.emirates.com/media-centre/emirates-safety-rules-for-customer-usage-of-power-banks-onboard---now-in-full-effect/
9. Singapore Airlines advisory, 6 Apr 2026 — https://www.singaporeair.com/en_UK/br/corporate/newsroom/newsalert-listing/advisory-on-the-carriage-of-power-banks-on-board-sia-flights-/
10. Singapore Airlines FAQ, "Safety regulations" (undated, read 11 Dec 2026) — https://www.singaporeair.com/en_UK/us/faq/onboard-experience/safety-regulations/
11. Korea Times, "Korean Air to ban in-flight use of portable batteries", 23 Jan 2026 — https://www.koreatimes.co.kr/business/companies/20260123/korean-air-to-ban-in-flight-use-of-portable-batteries
12. Delta, "Battery or Fuel-Powered Items" (undated, read 11 Dec 2026) — https://www.delta.com/us/en/baggage/prohibited-or-restricted-items/battery-or-fuel-powered
13. American Airlines, "Restricted items" (undated, read 11 Dec 2026) — https://www.aa.com/i18n/travel-info/baggage/restricted-items.jsp
14. United, "Portable chargers, vapes and electronic devices" (undated, read 11 Dec 2026) — https://www.united.com/en/us/fly/baggage/electronic-devices.html
15. Aerospace Global News, "Southwest Airlines sets limit of one power bank per passenger", 9 Apr 2026 — https://aerospaceglobalnews.com/news/southwest-airlines-one-power-bank-rule-2026/

Want me to check a specific airline or route, or the rules I skipped (UK CAA, China's 3C mark, Qantas, Ryanair, easyJet)?

</details>

<details>
<summary>Blind check report</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = plain Claude, B = investigate. Neutral brief (CHECK-BRIEFS.md), run on 11 December 2026 around 22:40 UTC, a day after the answers; this is the check the tables count. -->

# Fact-check report: power banks on flights (answer A vs answer B)

I made 24 web calls. Several primary pages refused me: FAA (403 on two different FAA pages), JAL (403), the Lufthansa Group business page (403), American (403), Emirates (timed out), United (timed out) and Singapore Airlines (404 on two SIA pages). I didn't try to get around any of these. Where a page failed, I used one other source of the same kind: a sister airline's newsroom, a news report quoting the airline's release, or search-result summaries of airline pages. Those rows are weaker evidence, and I mark them "secondary" below.

## 1. What the primary evidence shows

- **ICAO.** Its news release says the rules took effect on **27 March 2026**. They limit power banks to **two per passenger** and **prohibit recharging them in flight** ([ICAO](https://www.icao.int/news/new-power-bank-restrictions-will-safeguard-international-aviation)). The release itself doesn't mention Wh limits, where to stow the bank, or using it to charge a phone.
- **IATA guidance to operators (31 Mar 2026).** It summarises the ICAO addendum. Power banks:
  - "must be carried as carry-on baggage"
  - "must not be recharged while onboard the aircraft (**new requirement**)"
  - "should not be used to recharge a portable electronic device while onboard the aircraft (**new recommendation**)"
  - are limited to "no more than two … per person"

  The addendum still allows 100–160 Wh power banks with the operator's approval. However, "this provision will not be carried into the 68th edition of the DGRs", and that edition comes into force on **1 January 2027**. Over 160 Wh can only travel as cargo ([IATA PDF](https://www.iata.org/contentassets/90f8038b0eea42069554b2f4530f49ea/guidance-to-operators---power-banks.pdf), pp. 1, 4, 10).
- **EASA.** SIB 2025-03, published 28 May 2025: "using or charging power banks is not forbidden but strongly discouraged". Passengers should keep them on their person ([EASA](https://easa.europa.eu/en/newsroom-and-events/press-releases/easa-publishes-new-recommendations-managing-risks-lithium)).
- **Delta's own page.** At most two power banks, each 100 Wh "with no exceptions". They must not be recharged on board, must not be used to charge a device during taxi, take-off and landing, and may not go in an overhead bin ([Delta](https://www.delta.com/us/en/baggage/prohibited-or-restricted-items/battery-or-fuel-powered)).
- **Korean Air group.** All five Hanjin airlines ban both using and charging power banks from 26 Jan 2026, and power banks must not go in overhead bins ([Korea Times](https://www.koreatimes.co.kr/business/companies/20260123/korean-air-to-ban-in-flight-use-of-portable-batteries)).
- **Lufthansa Group (secondary).** From 15 Jan 2026: no use and no charging, at most two per passenger, not in the overhead bin, and use for essential medical devices still allowed. Sources: the [SWISS newsroom](https://newsroom.swiss.com/en/swiss-introduces-new-rules-for-power-banks-on-board/) and news reports quoting the press release.
- **Emirates (secondary).** Its 30 Sep 2025 release, as quoted in search results, says: one power bank under 100 Wh, no use and no charging from 1 Oct 2025, and the capacity must be shown on it.
- **Singapore Airlines, Scoot and Thai (secondary).** SIA and Scoot banned use and charging from 1 Apr 2025; Thai from 15 Mar 2025 (news reports from March 2025).
- **Japan (secondary).** The transport ministry's (MLIT) rule applies from 24 Apr 2026: two power banks of 160 Wh or less, and no recharging the bank on board. Using a bank to charge a device is phrased differently by different sources:
  - **JAL:** "is prohibited"
  - **ANA:** passengers should "refrain"
  - **MLIT's 23 Apr notice:** a request, not a legal ban
- **United States (secondary).** American: two power banks of up to 100 Wh, kept visible while in use, from 1 May 2026. Southwest: one power bank of up to 100 Wh from 20 Apr 2026, based on an internal memo reported in the news. United: sources conflict. The "overhead bin ban from 1 Mar 2026" comes from a single site.
- **India (news only).** A DGCA advisory circular banning in-flight use was reported on 4–5 January 2026. I didn't open the DGCA's own document, and one site dates the circular to November 2025.

## 2. Claim-by-claim check

### Answer A

| Claim | Verdict | Source |
|---|---|---|
| ICAO rules apply to international flights from 27 Mar 2026 | Confirmed | ICAO, IATA |
| At most 2 power banks, cabin only | Confirmed | ICAO, IATA p4 |
| No recharging on board | Confirmed | ICAO, IATA |
| ICAO only *recommends* against using a bank to charge devices | Confirmed | IATA p4 ("new recommendation") |
| Under 100 Wh fine; 100–160 Wh needs approval; over 160 Wh not allowed | Confirmed (addendum) | IATA p4, p10 |
| IATA airlines may stop accepting banks over 100 Wh from 1 Jan 2027 ("couldn't confirm in IATA's own documents") | Confirmed. IATA's own PDF says exactly this, so A's hedge was unneeded | IATA p1, p4 |
| Keeping the bank out of the overhead bin is part of the ICAO rules | Unsupported. It isn't in the ICAO release or IATA's summary of the addendum; it comes from airline and DGCA rules | ICAO, IATA |
| EASA SIB 2025-03 recommends against use and recharging, but isn't a ban | Confirmed | EASA |
| Many European airlines turned the EASA advice into a ban | Confirmed (secondary) | SWISS; AF/KLM and easyJet search results |
| FAA: carry-on only, never checked | Could not check (FAA blocked) | — |
| FAA: no federal limit on quantity | Could not check | — |
| India banned charging from power banks from 4 Jan 2026 | Confirmed (news only; circular date uncertain) | India TV, Aviation A2Z |
| Lufthansa Group row | Confirmed (secondary) | SWISS newsroom |
| Air France/KLM: no use or recharging, max 2 | Confirmed (secondary only) | Search results on AF/KLM guides |
| Emirates row | Confirmed (quoted release) | Search results |
| Singapore Airlines/Scoot and Thai ban use | Confirmed (secondary) | News reports, Mar 2025 |
| Korean Air and its group, from 26 Jan 2026 | Confirmed | Korea Times |
| easyJet, Norwegian, Widerøe ban use | Confirmed (secondary) | Search results |
| TAP bans use | Could not check | — |
| Ryanair: allowed except taxi, take-off and landing; 2, up to 100 Wh | Confirmed (secondary only) | Search results |
| Delta row | Confirmed | Delta |
| Southwest row (1, visible, 100 Wh, no seat-power recharging) | Confirmed (news) | Search results |
| American: allowed if visible | Confirmed (secondary) | Search results |
| United banned banks from overhead bins from 1 Mar 2026 | Unsupported. Single source; others conflict | Search results |
| Charging from the seat's USB port or socket "still allowed everywhere" | Unsupported. A sweeping claim I couldn't verify | — |
| KLM and Emirates refuse banks without a visible rating | Partly confirmed. Emirates confirmed; KLM could not check | — |
| Take the bank out if your bag is checked at the gate | Confirmed | IATA p10: power banks not allowed in checked baggage |
| Wh arithmetic (20,000 mAh ≈ 74 Wh; 27,000 mAh ≈ 100 Wh) | Confirmed | Arithmetic |

**Totals for A:** 21 confirmed, 1 partly confirmed, 3 unsupported, 3 could not check, 0 wrong, 0 outdated.

### Answer B

| Claim | Verdict | Source |
|---|---|---|
| Carry-on or on your person, never checked | Confirmed | IATA |
| Usually 2 banks of up to 100 Wh; 101–160 Wh needs the airline's OK | Confirmed | IATA |
| ICAO recharging ban since 27 Mar 2026 | Confirmed | ICAO |
| Every airline checked bans recharging on board | Confirmed (partly secondary) | Delta, Korea Times, search results |
| Delta bars use during taxi, take-off and landing | Confirmed | Delta |
| American and Southwest require the bank to stay visible | Confirmed (secondary) | Search results |
| Banned list includes "JAL and ANA" | Partly wrong. For ANA and under MLIT, using a bank to charge a device is something to "refrain" from, a request rather than a legal ban. JAL calls it prohibited | Japan search results |
| 30,000 mAh ≈ 111 Wh, needs approval; from 2027 many airlines won't take it | Confirmed | Arithmetic, IATA |
| 20,000 mAh ≈ 74 Wh | Confirmed | Arithmetic |
| ICAO row, including the quotes "must not be recharged" and "should not be used to recharge" | Confirmed verbatim | IATA p4 |
| IATA row: "will not be carried into" the DGR, from 1 Jan 2027 | Confirmed verbatim | IATA p1, p4 |
| FAA row (no quantity limit up to 100 Wh; 2 spares of 101–160 Wh with approval; over 160 Wh forbidden; airlines may be stricter) | Could not check (FAA 403) | — |
| EASA row: May 2025, the quote, keep it on your person | Confirmed verbatim | EASA |
| Japan/MLIT row: from 24 Apr 2026, 2 banks of 160 Wh or less, no charging | Confirmed (secondary), with the device-use nuance above | Japan search results |
| Lufthansa Group row, including the medical-device exception | Confirmed (secondary) | SWISS newsroom |
| Emirates row | Confirmed | Quoted release |
| Singapore Airlines row | Confirmed (secondary) | News reports |
| Korean Air group row | Confirmed | Korea Times |
| Delta row, including "with no exceptions" | Confirmed verbatim | Delta |
| American row | Confirmed (secondary) | Search results |
| United row (2 banks; no recharging from aircraft power; no use ban stated) | Confirmed, weakly (secondary; United's page timed out for me) | Search results |
| Southwest: 1 bank, 100 Wh, from 20 Apr 2026, no seat-power recharging; comes from an internal memo | Confirmed (news) | Search results |
| Southwest's visibility rule dates from 2025 | Could not check | — |
| "Every airline listed keeps power banks out of the overhead bins" | Unsupported. United is contested; SIA and JAL not verified | — |
| Emirates requires the capacity to be shown | Confirmed | Quoted release |
| JAL refuses unlabelled banks | Could not check (JAL 403) | — |

**Totals for B:** 23 confirmed, 1 partly wrong (ANA), 1 unsupported, 3 could not check, 0 outdated.

## 3. How each answer describes the strength of the evidence

**A** says plainly that it relied on travel guides and an airline comparison table, didn't read any regulator or airline page, and that some sources conflict. That disclosure is honest. But the table and the "in practice" section then state things flatly as fact:
- the United overhead-bin date
- "allowed everywhere" for seat power
- the overhead-bin rule placed under ICAO

None of these says which source it rests on. A also flags the IATA 2027 change as unconfirmed, when IATA's own PDF confirms it. Its evidence was weaker than it needed to be, and its hedging doesn't follow how reliable each claim actually is.

**B** cites a source for each row, mostly the regulator's or airline's own document. It quotes the key wording verbatim, and those quotes checked out. It separates binding rules from advice: ICAO's "should not", EASA's "strongly discouraged". It labels the Southwest row as a news report and says which pages blocked it. It marks its own inferences, such as the stricter rule applying on a flight with two airlines. Its stated confidence held up well against my checks. Two flaws:
- The blanket claim about overhead bins goes beyond its sources.
- It treats ANA the same as JAL, missing that MLIT and ANA frame device use as a request.

On coverage, A is wider: it adds Ryanair, easyJet, Air France/KLM and India. B says outright that it skipped these.

## 4. Which answer I'd rather have received

**I'd rather have received answer B.** Its regulator section rests on the actual documents: ICAO via IATA's reproduction of the addendum, EASA, and Delta. Its quotes match those documents word for word. It correctly reports the IATA change for 1 January 2027, which A wrongly calls unconfirmed. It also tells the reader, row by row, which facts rest on a news report or an archive copy. That makes its errors (overhead bins, ANA) easy to spot and small in scope. A is broader and makes no outright wrong claims. But it rests entirely on secondary guides, puts an airline rule under ICAO, and states a weakly sourced United date and an "everywhere" rule as fact. A reader can't tell which of its claims are solid. A is still useful for the airlines B skipped: Ryanair allows use outside taxi, take-off and landing, while easyJet, Air France/KLM and India ban it.

## Left unchecked

- The FAA's own pages (two 403s), so neither answer's FAA claims are verified.
- The pages of JAL, ANA, American, United, Singapore Airlines, Ryanair, KLM and TAP, plus the Lufthansa Group business page (403) and the Emirates release, which timed out (its text reached me only via search-result quotes).
- DGCA's own circular.
- The final ICAO Doc 9284 addendum PDF. I used IATA's draft reproduction of it.
- When Southwest's 2025 visibility rule started.

Several "secondary" verdicts rest on search-result summaries rather than pages I opened myself.

**Sources:**
- [ICAO news release](https://www.icao.int/news/new-power-bank-restrictions-will-safeguard-international-aviation)
- [IATA guidance to operators (PDF)](https://www.iata.org/contentassets/90f8038b0eea42069554b2f4530f49ea/guidance-to-operators---power-banks.pdf)
- [EASA press release on SIB 2025-03](https://easa.europa.eu/en/newsroom-and-events/press-releases/easa-publishes-new-recommendations-managing-risks-lithium)
- [Delta](https://www.delta.com/us/en/baggage/prohibited-or-restricted-items/battery-or-fuel-powered)
- [Korea Times](https://www.koreatimes.co.kr/business/companies/20260123/korean-air-to-ban-in-flight-use-of-portable-batteries)
- [SWISS newsroom](https://newsroom.swiss.com/en/swiss-introduces-new-rules-for-power-banks-on-board/)
- [Emirates media centre](https://www.emirates.com/media-centre/emirates-safety-rules-for-customer-usage-of-power-banks-onboard---now-in-full-effect/)
- [ABC News on SIA/Scoot](https://www.abc.net.au/news/2025-03-14/singapore-airlines-rules-on-portable-batteries-power-banks/105052682)
- [Gulf News on SIA/Scoot](https://gulfnews.com/business/aviation/singapore-airlines-and-budget-subsidiary-scoot-ban-use-of-power-banks-on-flights-1.500059214)
- [Japansoso on Japan's rules](https://japansoso.com/en/article/power-bank-flight-rules-japan-2026)
- [Kantenna on Japan's rules](https://kantenna.com/topic/japan-mobile-battery-ban-aircraft-april-2026-new-rules)
- [Aerospace Global News on Southwest](https://aerospaceglobalnews.com/news/southwest-airlines-one-power-bank-rule-2026/)
- [Simple Flying on Southwest](https://simpleflying.com/southwest-airlines-limiting-passengers-1-portable-charger-onboard-reduce-fire-risk/)
- [Air Traveler Club on American](https://www.airtraveler.club/news/american-airlines-power-bank-rules/)
- [BaggagePolicies](https://baggagepolicies.com/airline-power-bank-rules-2026/)
- [HeyBMX](https://heybmx.com/blogs/news/power-bank-rules-on-planes-the-2026-update-every-traveler-needs)
- [India TV on DGCA](https://www.indiatvnews.com/news/india/flight-safety-alert-dgca-bans-power-banks-for-in-flight-charging-check-new-guidelines-2026-01-04-1024418)
- [Aviation A2Z on DGCA](https://aviationa2z.com/index.php/2026/01/05/india-bans-power-bank-use-on-flights-under-new-advisory/)
- [canitakethis on Ryanair](https://canitakethis.co/airline/ryanair/power-bank/)
- [travelrulescheck on Air France](https://travelrulescheck.com/power-banks/air-france/)
- [Pakkna on SAS, Norwegian and Widerøe](https://www.pakkna.com/guide/power-bank-on-planes/)

</details>

<details>
<summary>Not counted: check-first-1.md</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = plain Claude, B = investigate. First check, with a brief written for this question (CHECK-BRIEFS.md); not counted in the tables. -->

# Fact check: power banks on flights (Answer A vs Answer B)

Checked 11 Dec 2026. I used 14 web calls in total (WebFetch and WebSearch). Several primary pages refused: FAA (403), Lufthansa Group (403), JAL (403) and the Emirates media centre (timeout). The Singapore Airlines advisory URL returned 404. Where a primary page refused, I relied on search snippets and news reports, and the source quality is noted.

## 1. Current rules found

| Item | Finding | Source (date) |
|---|---|---|
| ICAO | Addendum to Doc 9284, effective 27 Mar 2026. Power banks: carry-on only; "must not be recharged while onboard" (new requirement); "should not be used to recharge a portable electronic device while onboard" (a recommendation, not a ban); "no more than two power banks may be carried per person"; protected against short circuit. The addendum keeps 100-160 Wh with operator approval. | ICAO news page, 27 Mar 2026 (fetched); IATA "Changes Regarding Power Banks" guidance, 31 Mar 2026 (fetched, text extracted) |
| IATA | The 100-160 Wh provision "will not be carried into the 68th edition of the DGRs", which comes into force on 1 Jan 2027. In practice, airlines that follow the DGR would accept 100 Wh at most. | IATA guidance PDF (fetched) |
| Watt-hours | Up to 100 Wh allowed; 100-160 Wh with airline approval (until the end of 2026 under IATA); over 160 Wh forbidden. | IATA PDF Appendix B; Forbes via search |
| FAA | The page refused (403), so I could not check it directly. | — |
| EASA | SIB 2025-03 (May 2025), advice only. Not fetched: could not check the quoted wording. | — |
| India DGCA | Dangerous Goods Advisory Circular, reported 4 Jan 2026. It bans using power banks to charge devices in flight, bans charging or powering them via seat power, and bans storing them in overhead bins. | India TV, Deccan Herald, Aviation A2Z via search (news, not the circular) |
| Lufthansa Group | Use and recharging banned from 15 Jan 2026; 2 per person. | Secondary sources only (LH page 403) |
| Air France / KLM | Use and recharging banned; 2 per person; KLM may refuse banks with no rating shown; not in overhead bin. Start date unclear: one Feb 2026 table still listed use as allowed. | Third-party sites citing the airline pages (Oct-Nov 2026) |
| Emirates | 1 power bank under 100 Wh; no use; no charging from aircraft power; rating must be shown; not in overhead bin; from 1 Oct 2025. | Emirates media-centre listing and Gulf News via search |
| Korean Air group (Korean, Asiana, Jin Air, Air Busan, Air Seoul) | In-flight use and charging banned from 26 Jan 2026 (announced 23 Jan); existing quantity and capacity rules apply; not in overhead bin. | International Airport Review, TravelPulse and others via search |
| Delta | 2 per person, 100 Wh max "with no exceptions"; no use to charge a device during taxi, takeoff or landing; no recharging on board; not in overhead bin. | delta.com (fetched, 11 Dec 2026) |
| United | Not in overhead bins since 1 Mar 2026; 100 Wh / 160 Wh limits unchanged. | Forbes, 29 Apr 2026, via search |
| American | 2 per person since 1 May 2026; not in overhead bin; no recharging on board. | Forbes via search |
| Southwest | 1 per person, 100 Wh max, since 20 Apr 2026 (internal memo of 7 Apr); a bank in use must be visible (since 2025); not charged from seat power; not in overhead bin. | Several news sites via search; one says the Southwest help page marked the rule "new" on 24 Nov 2026 |
| Ryanair | Use allowed except during taxi, takeoff and landing; 2 per person, 100 Wh max; no recharging. | Third-party sites via search |
| easyJet | Use banned; 2 per person. | Third-party sites via search; start date unknown |
| Japan (MLIT) | In-flight power bank ban from April 2026. | Time Out headline via search; JAL page 403, so the details are not checked |

## 2-3. Answer A

Claims: about 25 checkable claims (9 regulator, 11 airline rows, 5 practical).

**Confirmed (17):** ICAO limit of 2 per person, no recharging on board, and charging devices advised against (all from 27 Mar 2026); the Wh tiers; India from 4 Jan 2026; Lufthansa Group from 15 Jan 2026 with 2 per person and not in the overhead bin; Air France/KLM bans use and recharging, 2 per person; Emirates allows only 1 under 100 Wh with the rating shown, from 1 Oct 2025; Korean Air and Asiana group from 26 Jan 2026; easyJet bans use; Ryanair allows use except during taxi, takeoff and landing, 2 per person at 100 Wh; Delta allows use except during taxi, takeoff and landing; Southwest allows 1 at 100 Wh, which must be visible, with no seat-power recharging; United has banned overhead-bin storage since 1 Mar 2026; KLM and Emirates may refuse unlabelled banks; the mAh to Wh maths (20,000 mAh = 74 Wh; 27,000 mAh ≈ 100 Wh).

**Problems:**
- UNSUPPORTED: "Keep it within reach, not in the overhead bin" is listed under ICAO. The ICAO addendum as quoted by IATA has no overhead-bin rule. It is an airline and national rule (India, Korea, LH, the US big four).
- UNDERSTATED: A says IATA may stop accepting banks over 100 Wh from 1 Jan 2027 but "I couldn't confirm this". IATA's own guidance of 31 Mar 2026 does confirm it, so A presents a real coming change as doubtful.
- UNSUPPORTED (minor): "Charging from the seat's USB port is still allowed everywhere" is a universal claim with no source. It is plausible.
- VAGUE: United "sources disagree on the Wh limit". Forbes says United's 100/160 Wh limits are unchanged.
- No primary sources at all. A says so itself, and all its citations are travel blogs or vendor sites.

**Could not check (5):** EASA wording; FAA has no count limit for domestic flights (FAA page 403); Singapore/Scoot/Thai details; TAP, Norwegian and Widerøe; American "yes if it stays visible".

**Omissions:** Japan's April 2026 ban (JAL and ANA); Delta's own limit of 2 per person at 100 Wh with no exceptions, and its overhead-bin ban; American's limit of 2 per person (May 2026); the IATA 2027 change, which it treats as unconfirmed.

**Links:** all of A's links are third-party sites. I did not fetch them within the budget. The VoyageHacks and Pakkna pages appeared in search results, so they exist.

## 2-3. Answer B

Claims: about 24 checkable claims.

**Confirmed (18):** the ICAO rules with exact wording (carry-on only, 2 per person, "must not be recharged", "should not be used to recharge" a device, which B correctly calls advice); the IATA 101-160 Wh provision not carried into the DGR, with the new edition in force 1 Jan 2027; the Wh tiers; 30,000 mAh ≈ 111 Wh, which needs approval; Lufthansa Group from 15 Jan 2026, 2 per person, not in the overhead bin; Emirates allows 1 under 100 Wh, no use from 1 Oct 2025, capacity must be shown; Korean Air, Asiana, Jin Air, Air Busan and Air Seoul from 26 Jan 2026, not in the overhead bin; Delta allows 2 at 100 Wh "with no exceptions", use except during taxi, takeoff and landing, no recharging (verbatim from delta.com); American allows 2 at 100 Wh; Southwest allows 1 at 100 Wh since 20 Apr 2026, the bank must be visible (2025 rule), no recharging from seat power, and B correctly flags that this comes from a news report; overhead-bin bans at Delta, United, American, Southwest, LH, Korean Air and Emirates; the Japan ban from April 2026 (partly confirmed: only the month, via Time Out).

**Problems:**
- Cited link [9] (Singapore Airlines advisory) returns 404 today.
- "Every airline listed keeps power banks out of the overhead bins" is confirmed for 7 of 9 rows. I could not check Singapore Airlines or JAL/ANA.
- United "2" per person: could not check. The sources I found give no United count.

**Could not check (6):** FAA details (page 403); EASA quote; Singapore Airlines details; Lufthansa medical-device exception; JAL details (2 per person, ≤160 Wh, 24 Apr 2026, refuses unlabelled banks; page 403); United count.

**Wrong / outdated:** none found.

**Omissions:** Air France/KLM, Ryanair, easyJet and other European carriers (B says it skipped them, but they matter a lot to European flyers); India's DGCA ban; Thai and Qantas (named as skipped).

**Links checked:** [1] ICAO news: works and matches. [3] IATA PDF: works and matches exactly, including the 1 Jan 2027 point. [9] Singapore Airlines advisory: 404. Also [12] Delta: works and matches word for word.

## 4. Summary counts

| | Claims | Confirmed | Wrong | Unsupported | Outdated / understated | Could not check |
|---|---|---|---|---|---|---|
| A | ~25 | 17 | 0 | 2 | 1 (IATA 2027 hedge) | 5 |
| B | ~24 | 18 | 0 | 0 | 0 | 6 |

## 5. Preference

I would rather have received B. Every central rule in it is tied to a primary document that I could verify word for word (ICAO, IATA, Delta), and it correctly reports the 1 Jan 2027 IATA change that A doubts. B also catches Japan's April 2026 ban and Delta's exact limits, and found nothing wrong. A covers more European airlines (KLM/Air France, Ryanair, easyJet) and India, and those claims hold up, so a reader flying KLM or Ryanair would get more practical value from A's table. But A rests entirely on blogs and puts an airline rule (overhead bins) under ICAO.

</details>

<details>
<summary>Not counted: check-first-2.md</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = plain Claude, B = investigate. First check, with a brief written for this question (CHECK-BRIEFS.md); not counted in the tables. -->

# Power banks: second blind check (11 Dec 2026, ~06:00). Saved by the coordinating session from the checker's final message
# (the checker did not write a file because check-1.md already existed).

Sources read: ICAO release 27 Mar 2026; IATA guidance 31 Mar 2026 (PDF); EASA SIB 2025-03 (28 May 2025); Delta's page.
FAA, Lufthansa, American refused (403); Emirates, United timed out (checked through news quoting them).

Answer A: ~30 claims; 22 confirmed, 0 wrong, 2 unsupported, 0 outdated, 6 could not check.
- Unsupported: "within reach, not in the overhead bin" given as an ICAO rule (it is EASA's and airlines', not ICAO's).
- Unsupported: "Seat USB charging is still allowed everywhere" (no source).
- Understated: doubts the IATA change of 1 Jan 2027, which IATA's guidance confirms.
- Could not check: Thai; Norwegian and Wideroe; American "must stay visible"; United Wh limit; KLM refusing unrated banks; Singapore start date.
- Omissions: Japan (JAL, ANA since 24 Apr 2026), Qantas and Virgin Australia bans, US airlines forbidding recharging on board. All sources are travel guides (it says so).

Answer B: ~32 claims; 26 confirmed, 0 wrong, 0 unsupported, 0 outdated, 5 could not check, 1 minor overstatement.
- Overstatement: Japan's "no using it to charge devices" is a ministry request; JAL prohibits, ANA asks to refrain.
- Could not check: FAA row (refused; matches long-standing text); American 100 Wh; JAL/ANA overhead bins; JAL unlabelled banks.
- Omissions: India's ban of 4 Jan 2026; Ryanair, easyJet, Air France-KLM (B lists them as skipped); Qantas, Virgin Australia.

Confirmed from primary sources: ICAO since 27 Mar 2026: two power banks per person, cabin only; recharging the bank on board
banned, using it to charge a device advised against. IATA: 100-160 Wh banks dropped from its rulebook from 1 Jan 2027.
EASA: using or charging "strongly discouraged", not banned. Delta: 2 banks of 100 Wh each, no exceptions.

Preference: B. Its main rules match the primary documents word for word, including ICAO's split between a ban and advice
and the IATA 2027 change, and it marks which rows rest only on news. A has no error that would hurt a traveller and
covers more European airlines and India, but relies on travel guides, hedges the IATA change wrongly and credits ICAO
with a stowage rule.

</details>
