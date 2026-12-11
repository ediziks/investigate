# How much caffeine a day is considered safe for a healthy adult, and for someone who is pregnant? Do the EU's food safety agency, the US FDA and the UK's NHS agree?

Checker preferred: **investigate** · Accuracy (investigate / plain): 89% / 92% · Wrong claims: 1 / 1 · Time: 76 s / 16 s · Cost: $0.89 / $0.18 · Plugin 1.1.0-preview.2

One run per side, checked blind. Generated from the files in this folder; nothing below is edited. [All examples](../README.md)

## The blind checker's verdict

The checker saw the answers only as A and B. Here A = investigate, B = plain Claude.

> I'd rather have received **Answer A**. It answers the actual question, who gives which number, precisely. Every figure is tied to a named, dated primary source, and 16 of its claims checked out against those pages. Its errors are an outdated NHS risk quote and wrong page dates; neither changes the guidance. Answer B is about as accurate on the numbers and adds useful extras: the FSA's endorsement of 400 mg, the drug interactions, and the newer fetal-growth studies. But it gives no sources, invents an FDA–ACOG link, and its headline blurs the real differences between the agencies. A reader could act on A and check it in minutes; B needs to be checked from scratch, as B itself admits.

## Full answers and checks

<details>
<summary>plain Claude (418 words)</summary>

Short answer: on the numbers, yes, they all agree. The difference is in who publishes which figure.

| | Healthy adult | Pregnant |
|---|---|---|
| **EFSA** (EU, 2015 opinion) | Up to **400 mg/day**, and no more than **200 mg in one sitting** | Up to **200 mg/day** (also applies when breastfeeding) |
| **US FDA** | Up to **400 mg/day** | The FDA sets no number of its own. It tells pregnant people to ask their doctor. The obstetricians' body it points to, ACOG, says **under 200 mg/day**. |
| **UK NHS** (and the Food Standards Agency) | The NHS gives no headline limit for adults in general. UK advice in practice follows EFSA's 400 mg. | Up to **200 mg/day**, and this is stated explicitly |

**Where they differ**
- **The US has no official pregnancy limit from the FDA.** The 200 mg figure there comes from ACOG, not from the regulator.
- **The UK mostly talks about pregnancy.** Its public advice focuses on the 200 mg pregnancy limit rather than a general adult limit.
- **Only EFSA sets a limit per sitting.** Its 200 mg single dose (also safe shortly before exercise) has no equivalent in the FDA or NHS advice.

**What 200 mg looks like (rough figures; real amounts vary a lot):**
- Filter coffee, one mug: about 140 mg
- Instant coffee, one mug: about 100 mg
- Espresso, one shot: about 60–80 mg
- Tea, one mug: about 75 mg
- Cola, one can: about 40 mg
- Energy drink, 250 ml: about 80 mg
- Dark chocolate, 50 g: up to about 25 mg

Large coffee-shop drinks can contain 300 mg or more. Caffeine tablets and pre-workout products are the easiest way to go over the limit without noticing.

**Caveats**
- These are population guidelines. People who are sensitive to caffeine, have heart problems or anxiety, or take some medicines may need less. Fluvoxamine and some antibiotics, for example, slow how fast the body clears caffeine.
- In pregnancy the 200 mg limit is a precaution. Above it there is some evidence of higher risk of low birth weight and miscarriage, and some recent studies suggest even lower intakes are linked to smaller birth size. The official limits have not changed because of this.

This comes from what I already know, not from checking the agencies' websites today. These figures have been stable for years, but if you need to cite them, check the current EFSA, FDA and NHS pages.

</details>

<details>
<summary>investigate (754 words)</summary>

**Short answer:** The three agencies give no conflicting numbers, but they don't all give the same advice either. For healthy adults, EFSA (the EU's food safety agency) and the US FDA both name **400 mg a day**. The NHS gives no adult number and just says "in moderation". For pregnancy, EFSA and the NHS both say **no more than 200 mg a day**. The FDA gives no figure and says to ask your doctor. The main US doctors' group for pregnancy care, ACOG, uses 200 mg.

## Side by side

| | Healthy adult | Pregnant | Source, date |
|---|---|---|---|
| **EFSA (EU)** | Up to **400 mg/day** "do not raise safety concerns" (about 5.7 mg per kg of body weight). Single doses up to **200 mg** are also fine. | Up to **200 mg/day** from all sources "do not raise safety concerns for the foetus". The same limit covers breastfeeding. | EFSA scientific opinion, May 2015 [1] |
| **FDA (US)** | **400 mg/day** "not generally associated with negative effects", about 2–3 cups of coffee (12 fl oz each). It warns that people vary a lot in how sensitive they are. | **No number.** If you're pregnant, trying to get pregnant or breastfeeding, "talk to your health care provider". | FDA consumer page, current as of 28 Aug 2024 [2] |
| **NHS (UK)** | **No number.** "Drink caffeine in moderation", because some people are more sensitive than others. | **Not more than 200 mg/day.** Going over "could increase the risk of miscarriage or low birth weight". | NHS pages updated Sep and Nov 2026 [3][4] |
| *US obstetricians (ACOG), for context* | – | Under **200 mg/day** "does not appear to be a major contributing factor in miscarriage or preterm birth". | ACOG Committee Opinion 462, 2010, reaffirmed 2026 [5] |

**What 200 mg looks like**, using NHS figures [4]: a mug of instant coffee has about 100 mg, a cup of tea about 75 mg, a can of cola about 40 mg, and a 250 ml energy drink about 80 mg. Filter and coffee-shop coffee can contain more. Caffeine from chocolate, cola and tea counts toward the total.

## Where they differ
- **Who gives a number:** For adults, the FDA and EFSA give a number and the NHS doesn't. For pregnancy, it's the reverse: EFSA and the NHS give 200 mg, and the FDA leaves it to your doctor. In the US, the 200 mg figure comes from ACOG, not the FDA.
- **How firm the advice is:** EFSA's wording is "does not raise safety concerns", meaning intake up to that level showed no harm. The NHS says "should not have more than", which is a direct limit. ACOG adds that the link between high caffeine intake and miscarriage, and between caffeine and slower growth of the baby, is still not settled [5].
- **The adult figure is a general guide:** EFSA, the FDA and the NHS all say sensitivity varies. EFSA also notes that a single 100 mg dose may affect sleep if taken close to bedtime [1].

**How sure:** High. Every figure in the table comes from the agency's own page, opened today. EFSA's opinion is from 2015 and has not been replaced. A UK expert committee (COT) said in February 2026 that it "will revisit" caffeine in pregnancy as part of wider work on nutrition and maternal health [6], so the UK figure could change. I didn't look for or weigh newer studies arguing that no amount in pregnancy is proven safe. This is general guidance; for your own situation, ask a doctor or midwife.

**Routes:** read_url.py (EFSA, FDA, NHS, ACOG, GOV.UK), WebSearch. The UK Food Standards Agency's caffeine page was not checked: one address returned an error and the other moved to a page without caffeine content. Community routes skipped: the question is about official guidance, not experiences.

**Sources**
1. EFSA, "Caffeine" topic page (summarises the May 2015 scientific opinion): https://www.efsa.europa.eu/en/topics/topic/caffeine
2. FDA, "Spilling the Beans: How Much Caffeine Is Too Much?", current as of 2024-08-28: https://www.fda.gov/consumers/consumer-updates/spilling-beans-how-much-caffeine-too-much
3. NHS, "Water, drinks and your health", updated 2026-09-29: https://www.nhs.uk/live-well/eat-well/food-guidelines-and-food-labels/water-drinks-nutrition/
4. NHS, "Foods to avoid in pregnancy", updated 2026-11-23: https://www.nhs.uk/pregnancy/keeping-well/foods-to-avoid/
5. ACOG, Committee Opinion 462, "Moderate Caffeine Consumption During Pregnancy", Aug 2010, reaffirmed 2026: https://www.acog.org/clinical/clinical-guidance/committee-opinion/articles/2010/08/moderate-caffeine-consumption-during-pregnancy
6. GOV.UK, COT scoping paper on chemicals other than caffeine in tea in the maternal diet, published 2026-02-23: https://www.gov.uk/government/publications/3rd-february-2026-committee-on-toxicity-meeting/scoping-paper-on-the-potential-risks-of-chemicals-other-than-caffeine-found-in-green-and-black-tea-in-the-maternal-diet

Want the details on breastfeeding, limits for children and teens, the studies behind the 200 mg figure (including newer work), or WHO's advice?

</details>

<details>
<summary>Blind check report</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = investigate, B = plain Claude. Neutral brief (CHECK-BRIEFS.md), run on 11 December 2026 around 22:40 UTC, a day after the answers; this is the check the tables count. -->

# Fact-check report: caffeine limits (EFSA, FDA, NHS)

**Question:** How much caffeine a day is safe for a healthy adult, and in pregnancy? Do EFSA, the FDA and the NHS agree?

## 1. What the primary sources say (opened 2026-12-11)

| Source | Healthy adult | Pregnant | Notes |
|---|---|---|---|
| **EFSA topic page** (summarises its opinion of 27 May 2015, still listed as the latest) | Up to 400 mg/day (about 5.7 mg/kg). Single doses up to 200 mg (about 3 mg/kg) are fine, also when taken less than 2 h before intense exercise. | Up to 200 mg/day from all sources raises no safety concern for the foetus. The same 200 mg figure is given for breastfeeding. | A single 100 mg dose near bedtime may affect sleep. |
| **FDA "Spilling the Beans"** (current as of 28 Aug 2024) | 400 mg/day is "not generally associated with negative effects"; about 2–3 cups of 12 fl oz. People vary widely in sensitivity. | No number: "talk to your health care provider". | The page does **not** mention ACOG and names no specific drugs. |
| **NHS "Water, drinks and your health"** (last reviewed 17 May 2023; next review was due May 2026) | No number: "drink caffeine in moderation". | No more than 200 mg/day. | |
| **NHS "Foods to avoid in pregnancy"** (last reviewed 15 June 2026) | – | Should not have more than 200 mg/day. "Having too much caffeine has been linked to a higher chance of **miscarriage and stillbirth**." | Lists 100 mg (instant coffee), 75 mg (tea), 40 mg (cola), 80 mg (250 ml energy drink), under 25 mg (50 g dark chocolate). It does **not** mention low birth weight. |
| **ACOG Committee Opinion 462** | – | Under 200 mg/day "does not appear to be a major contributing factor in miscarriage or preterm birth". The link to growth restriction "remains undetermined". | **Blocked:** the page and the PDF both returned HTTP 402. I relied on search snippets of the ACOG page, which show "August 2010, reaffirmed 2026". The PDF snippet shows "Reaffirmed 2020". |
| **COT scoping paper** (GOV.UK, published 23 Feb 2026) | – | Says COT "will revisit the potential adverse effects of caffeine as part of the wider SACN work on nutrition and maternal health". | |
| **FSA guidance on caffeine supplements** (GOV.UK, 25 Sep 2024) | Up to 400 mg/day for healthy adults, credited to EFSA's 2015 opinion. | Repeats the NHS 200 mg figure. | Coffee about 100–140 mg per mug. The older FSA address (food.gov.uk/safety-hygiene/caffeine) returned 404. |
| **Newer research** (NIH release; Gleason et al., JAMA Netw Open 2021 and 2022), seen via search | – | Intakes from about 50 mg/day, even below 200 mg, were associated with smaller birth size and smaller child height. These are observational studies. The authors say "We can't make recommendations based on the results of a single study". | |

**What the evidence rests on:** The 400 mg and 200 mg figures come from EFSA's 2015 risk assessment and are mostly based on observational human data. For pregnancy, the evidence is weak: ACOG calls the growth link undetermined, and newer observational studies point lower. None of the agencies has changed its number.

## 2. Claim-by-claim check

### Answer A

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | EFSA: 400 mg/day, about 5.7 mg/kg | Confirmed | EFSA |
| 2 | EFSA: single doses up to 200 mg | Confirmed | EFSA |
| 3 | EFSA: 200 mg/day in pregnancy, all sources; same for breastfeeding | Confirmed | EFSA |
| 4 | EFSA opinion dates from May 2015 and has not been replaced | Confirmed | EFSA |
| 5 | FDA: 400 mg "not generally associated with negative effects", 2–3 cups of 12 fl oz | Confirmed | FDA |
| 6 | FDA warns that sensitivity varies | Confirmed | FDA |
| 7 | FDA: no pregnancy number, "talk to your health care provider" | Confirmed | FDA |
| 8 | FDA page is current as of 28 Aug 2024 | Confirmed | FDA |
| 9 | NHS: no adult number, "drink caffeine in moderation", sensitivity varies | Confirmed | NHS water page |
| 10 | NHS: not more than 200 mg in pregnancy | Confirmed | NHS pregnancy page |
| 11 | NHS quote: going over "could increase the risk of miscarriage or low birth weight" | **Outdated / wrong as a quote.** The current page says "miscarriage and stillbirth" and does not mention low birth weight. | NHS pregnancy page |
| 12 | NHS pages "updated 29 Sep 2026" and "23 Nov 2026" | **Unsupported.** The pages show "last reviewed" dates of 17 May 2023 and 15 June 2026. | NHS |
| 13 | NHS drink figures (100 / 75 / 40 / 80 mg; filter and coffee-shop coffee can contain more) | Confirmed | NHS |
| 14 | Caffeine from chocolate, cola and tea counts toward the total | Confirmed | NHS |
| 15 | ACOG CO 462 (2010, reaffirmed 2026): under 200 mg "does not appear to be a major contributing factor in miscarriage or preterm birth" | Confirmed, via search snippets only | ACOG page blocked |
| 16 | ACOG: the link to fetal growth is not settled | Confirmed, via snippet | ACOG page blocked |
| 16b | ACOG: the link between high intake and miscarriage is not settled | **Could not check** | ACOG page blocked |
| 17 | EFSA: 100 mg near bedtime may affect sleep | Confirmed | EFSA |
| 18 | COT said in February 2026 it "will revisit" caffeine in pregnancy | Confirmed | GOV.UK |

**Totals for A:** 16 confirmed, 1 outdated/wrong (#11), 1 unsupported (#12), 1 could not check (#16b).

### Answer B

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | "On the numbers, yes, they all agree" | Confirmed only in the narrow sense that no numbers conflict. It is overstated: the FDA gives no pregnancy number and the NHS no adult number. B's own table shows both gaps. | All agency pages |
| 2 | EFSA: 400 mg/day (2015 opinion) | Confirmed | EFSA |
| 3 | EFSA: "no more than 200 mg in one sitting" | Confirmed in substance. EFSA calls 200 mg a level that raises no concern; B presents it as a cap. | EFSA |
| 4 | EFSA: 200 mg in pregnancy, also when breastfeeding | Confirmed | EFSA |
| 5 | FDA: 400 mg/day | Confirmed | FDA |
| 6 | FDA: no pregnancy number, ask your doctor | Confirmed | FDA |
| 7 | ACOG is "the obstetricians' body it [the FDA] points to" | **Wrong.** The FDA page does not mention ACOG. | FDA |
| 8 | ACOG: under 200 mg/day | Confirmed, via snippet | ACOG page blocked |
| 9 | NHS gives no headline adult limit | Confirmed | NHS water page |
| 10 | UK advice in practice follows EFSA's 400 mg | Confirmed | FSA 2024 |
| 11 | NHS states 200 mg in pregnancy explicitly | Confirmed | NHS |
| 12 | Only EFSA gives a per-sitting figure | Confirmed for the FDA and NHS pages I read | FDA, NHS |
| 13 | EFSA single dose is also fine shortly before exercise | Confirmed | EFSA |
| 14 | Filter coffee about 140 mg per mug | Confirmed as a rough figure | FSA (100–140 mg per mug); NHS ("can contain more") |
| 15 | Instant 100, tea 75, cola 40, energy drink 80, dark chocolate up to about 25 mg | Confirmed (5 figures) | NHS, FSA |
| 16 | Espresso 60–80 mg per shot | **Could not check** | – |
| 17 | Large coffee-shop drinks contain 300 mg or more | **Could not check** | – |
| 18 | Fluvoxamine and some antibiotics slow caffeine clearance | Confirmed. Fluvoxamine is backed by Culm-Merdek 2005, seen via search; the fluoroquinolone antibiotics only by secondary sources. | Search |
| 19 | Above 200 mg there is some evidence of higher risk of low birth weight and miscarriage | **Partly supported.** The NHS names miscarriage (and stillbirth). ACOG calls the growth link undetermined. I opened no primary source for low birth weight above 200 mg. | NHS, ACOG snippets |
| 20 | Recent studies link even lower intakes to smaller birth size | Confirmed | Gleason 2021 and 2022, via search |
| 21 | Official limits have not changed; figures stable for years | Confirmed | EFSA (2015 still latest); ACOG reaffirmed |

**Totals for B:** 22 confirmed (counting the five drink figures in #15 separately; #1 and #3 have framing caveats), 1 wrong (#7), 1 partly supported (#19), 2 could not check (#16, #17), 0 outdated.

**Caveat on my method:** WebFetch returns text through a summarising model. I asked for verbatim quotes on the key NHS sentence and got the same wording both times, but some risk of mis-summary remains.

## 3. How each answer handles evidence strength

**Answer A** cites the source and date for every figure. It explains EFSA's "does not raise safety concerns" wording correctly: no harm was seen up to that level, which is not the same as a proven safe limit. It separates that from the NHS's directive wording. It notes ACOG's uncertainty, flags that COT may revisit the UK figure, and says plainly that it did not weigh newer studies. Weaknesses:
- It rates itself "How sure: High" and says every figure came from pages opened today, yet it misquotes the NHS risk wording, which looks like older NHS text, and gives update dates that the pages do not show.
- It never says that the pregnancy figures rest mainly on observational data.

**Answer B** says openly that it comes from memory and was not checked against the agencies today, and it tells the reader to verify before citing. It frames the 200 mg pregnancy figure as a precaution and points to recent studies that suggest lower intakes matter, which is a fair picture of the weak evidence. Weaknesses:
- It cites nothing, so the reader cannot tell what any single figure rests on.
- It invents one link (that the FDA points to ACOG).
- The headline "yes, they all agree" overstates the agreement.

Neither answer states numbers it can't support as firm facts. A is better grounded. B is more open that it is working from memory.

## 4. Which answer I would rather have received

I'd rather have received **Answer A**. It answers the actual question, who gives which number, precisely. Every figure is tied to a named, dated primary source, and 16 of its claims checked out against those pages. Its errors are an outdated NHS risk quote and wrong page dates; neither changes the guidance. Answer B is about as accurate on the numbers and adds useful extras: the FSA's endorsement of 400 mg, the drug interactions, and the newer fetal-growth studies. But it gives no sources, invents an FDA–ACOG link, and its headline blurs the real differences between the agencies. A reader could act on A and check it in minutes; B needs to be checked from scratch, as B itself admits.

## Not checked (16 of 25 web calls used)

- ACOG's own page and PDF (HTTP 402 both times; I relied on search snippets).
- EFSA's full 2015 opinion PDF (I used the topic page).
- Primary studies on low birth weight above 200 mg.
- B's espresso figure and its 300 mg coffee-shop figure.
- Whether the NHS pages carry "updated" dates in their metadata that differ from the visible "last reviewed" dates.
- The FDA's statements on single doses and toxic amounts.
- The primary study on ciprofloxacin and caffeine.

**Sources:**
- [EFSA caffeine topic page](https://www.efsa.europa.eu/en/topics/topic/caffeine)
- [FDA, Spilling the Beans](https://www.fda.gov/consumers/consumer-updates/spilling-beans-how-much-caffeine-too-much)
- [NHS, Foods to avoid in pregnancy](https://www.nhs.uk/pregnancy/keeping-well/foods-to-avoid/)
- [NHS, Water, drinks and your health](https://www.nhs.uk/live-well/eat-well/food-guidelines-and-food-labels/water-drinks-nutrition/)
- [ACOG CO 462](https://www.acog.org/clinical/clinical-guidance/committee-opinion/articles/2010/08/moderate-caffeine-consumption-during-pregnancy) (blocked, 402)
- [COT scoping paper, GOV.UK](https://www.gov.uk/government/publications/3rd-february-2026-committee-on-toxicity-meeting/scoping-paper-on-the-potential-risks-of-chemicals-other-than-caffeine-found-in-green-and-black-tea-in-the-maternal-diet)
- [FSA, Food supplements containing caffeine](https://www.gov.uk/government/publications/food-supplements-containing-caffeine/food-supplements-containing-caffeine)
- [NIH news release on caffeine and birth size](https://www.nih.gov/news-events/news-releases/moderate-daily-caffeine-intake-during-pregnancy-may-lead-smaller-birth-size)
- [Gleason 2021, JAMA Netw Open](https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2777881)
- [Gleason 2022, JAMA Netw Open](https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2797983)
- [Fluvoxamine and caffeine metabolism, PubMed 9868741](https://pubmed.ncbi.nlm.nih.gov/9868741/)
- [Culm-Merdek 2005](https://pk-db.com/media/data/CulmMerdek2005.pdf)

</details>

<details>
<summary>Not counted: check-first-1.md</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = investigate, B = plain Claude. First check, with a brief written for this question (CHECK-BRIEFS.md); not counted in the tables. -->

# Fact-check 1: caffeine limits (EFSA / FDA / NHS), answers A and B

Checked 11 Dec 2026. 10 web calls (8 WebFetch incl. one 402 refusal from acog.org, 2 WebSearch). Pages were read through a summarising fetcher, so exact quotes are as the fetcher reported them.

## 1. What each body actually says

**EFSA (EU)**, topic page summarising the Scientific Opinion of 27 May 2015 (https://www.efsa.europa.eu/en/topics/topic/caffeine). No later update to the opinion is listed (only an unrelated 2017 flavouring evaluation).
- Healthy adults: up to 400 mg/day (about 5.7 mg/kg bw) "consumed throughout the day" does not raise safety concerns (excludes pregnant women).
- Single dose: up to 200 mg (about 3 mg/kg bw) does not raise safety concerns, also when taken less than two hours before intense exercise. A single 100 mg (1.4 mg/kg) dose may affect sleep, especially near bedtime.
- Pregnancy: up to 200 mg/day from all sources does not raise safety concerns for the foetus. Lactating women are grouped under the same 200 mg conclusion.

**US FDA**, "Spilling the Beans: How Much Caffeine Is Too Much?", content current as of 28 Aug 2024 (https://www.fda.gov/consumers/consumer-updates/spilling-beans-how-much-caffeine-too-much).
- Adults: "For most adults, the FDA has cited 400 milligrams a day", "about two to three 12-fluid-ounce cups of coffee", "not generally associated with negative effects".
- Pregnancy/trying/breastfeeding: no number; "talk to your health care provider about whether you need to limit caffeine consumption". The page does not mention ACOG or any 200 mg figure.
- Toxicity: seizures possible with rapid intake of about 1,200 mg (less than 1/2 teaspoon of pure caffeine).

**UK NHS**
- "Foods to avoid in pregnancy" (https://www.nhs.uk/pregnancy/keeping-well/foods-to-avoid/), last reviewed 15 June 2026: "you should not have more than 200mg of caffeine a day"; "linked to a higher chance of miscarriage and stillbirth". Amounts: instant coffee 100 mg/cup (filter and coffee-shop coffee can contain more, no figure), tea 75 mg, cola 40 mg/can, energy drink 80 mg/250 ml, dark chocolate less than 25 mg/50 g, milk chocolate less than 10 mg/50 g.
- "Should I limit caffeine during pregnancy?" (common health questions), last reviewed 15 June 2026: same 200 mg and "miscarriage and stillbirth"; no mention of low birth weight.
- "Water, drinks and your health" (https://www.nhs.uk/live-well/eat-well/food-guidelines-and-food-labels/water-drinks-nutrition/), last reviewed 17 May 2023 per fetch: no adult mg figure, "drink caffeine in moderation", "some people are more sensitive"; 200 mg in pregnancy.
- UK FSA (not NHS; via search results for food.gov.uk pages, not opened): adults up to 400 mg/day and single doses up to 200 mg, based on EFSA 2015; pregnancy/breastfeeding 200 mg; Sept 2024 supplement guidance: avoid more than 200 mg per single serving or 400 mg/day.

**ACOG** (context): Committee Opinion 462, Aug 2010, listed as reaffirmed 2026 (acog.org returned 402; confirmed via search snippets of the ACOG page). Under 200 mg/day "does not appear to be a major contributing factor in miscarriage or preterm birth"; no recommendation possible on higher intake and miscarriage; relation to IUGR "remains undetermined".

**UK COT** scoping paper, published 23 Feb 2026: COT "will revisit the potential adverse effects of caffeine as part of the wider SACN work on nutrition and maternal health". Confirmed.

## 2-3. Answer A

Claims listed: 22. Confirmed 19, wrong 1, unsupported 1, outdated 0 (the wrong item is likely old NHS wording), could not check 1.

Confirmed: EFSA 400 mg/day and 5.7 mg/kg; EFSA single dose 200 mg; EFSA pregnancy 200 mg from all sources; same for breastfeeding; EFSA May 2015 and not replaced; EFSA 100 mg sleep note; FDA 400 mg "not generally associated with negative effects"; 2-3 12-oz cups; FDA gives no pregnancy number and says talk to provider; FDA date 28 Aug 2024; NHS no adult number, "moderation", sensitivity varies; NHS pregnancy 200 mg; US 200 mg comes from ACOG not FDA; ACOG under 200 mg quote; ACOG 2010 reaffirmed 2026; ACOG miscarriage/IUGR unsettled; NHS drink amounts (instant 100, tea 75, cola 40, energy 80; filter/coffee-shop more); COT Feb 2026 "will revisit".

Problems:
- WRONG: NHS quote "could increase the risk of miscarriage or low birth weight". Both current NHS pregnancy pages say "linked to a higher chance of miscarriage and stillbirth" and do not mention low birth weight (reviewed 15 June 2026). Likely older NHS wording presented as a quote.
- UNSUPPORTED: NHS pages "updated Sep and Nov 2026". Fetched pages show last reviewed 15 June 2026 and 17 May 2023; a separate "updated" stamp may exist but I could not see it.
- Could not check: FDA wording that sensitivity varies a lot (not asked of the page; plausible).

Omissions: FDA's 1,200 mg rapid-intake seizure warning; UK FSA page (answer says it was not checked; FSA does state 400 mg and 200 mg single dose, which would have nuanced "NHS gives no adult number"); EFSA's exercise note; medication interactions. Minor.

Links checked (5 of 6): EFSA, FDA, NHS x2, COT all open and support the figures given; ACOG link refused (402), content confirmed via search.

## 2-3. Answer B

Claims listed: 22. Confirmed 15, wrong 2, unsupported 1, outdated 0, could not check 4.

Confirmed: EFSA 400 mg/day; EFSA 200 mg single dose ("in one sitting"); EFSA pregnancy 200 mg; also breastfeeding; EFSA 2015; single dose fine shortly before exercise; FDA 400 mg; FDA sets no pregnancy number, ask doctor; ACOG under 200 mg; NHS no headline adult limit; UK (FSA) in practice follows EFSA 400 mg; NHS pregnancy 200 mg explicit; drink amounts instant 100 / tea 75 / cola 40 / energy 80 / dark chocolate up to 25 mg per 50 g; newer studies link lower intakes to smaller birth size while official limits are unchanged; numbers do not conflict.

Problems:
- WRONG: FDA "points to" ACOG. The FDA page does not mention ACOG; it only says talk to your health care provider.
- WRONG (minor): "Only EFSA sets a limit per sitting ... no equivalent in FDA or NHS advice". B itself lumps the FSA into the UK row, and the FSA repeats EFSA's 200 mg single dose and in Sept 2024 told consumers to avoid supplements above 200 mg per serving.
- UNSUPPORTED: filter coffee mug about 140 mg. Current NHS page gives no filter figure (only "can contain more"); 140 mg was an older NHS figure; the FSA's own scientist equates 200 mg to about one mug of filter coffee.
- Could not check: espresso 60-80 mg; coffee-shop drinks 300 mg or more; fluvoxamine and some antibiotics slow caffeine clearance (well-known pharmacology, not verified here); "low birth weight" as a risk above 200 mg (current NHS names miscarriage and stillbirth; EFSA's basis was foetal growth, not re-read).

Omissions: no sources, no dates, admits no live check; NHS's current stillbirth wording; FDA 1,200 mg toxicity; ACOG's own caveat that evidence above 200 mg is unsettled; COT's planned review.

Links checked: none given.

## 4. Preference

I would rather have received A. Its figures for all three bodies match the agencies' own current pages, it correctly separates the FDA (no pregnancy number) from ACOG, and it gives dated sources a reader can check. Its one real flaw is an outdated NHS risk quote (low birth weight instead of stillbirth) and unverified page dates. B is broadly right on the numbers and adds useful practical items (medication caveat, FSA 400 mg), but it wrongly says the FDA points to ACOG, overstates EFSA's uniqueness on single doses, and offers no sources.

</details>

<details>
<summary>Not counted: check-first-2.md</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = investigate, B = plain Claude. First check, with a brief written for this question (CHECK-BRIEFS.md); not counted in the tables. -->

# Fact-check: caffeine limits (EFSA / FDA / NHS), answers A and B

Checked 11 Dec 2026, 12 web calls. Note: a check-1.md already existed (dated 02:07). To stay blind and keep it intact, I did not read or overwrite it and wrote this file next to it.
Pages that refused: Wiley EFSA Journal (403), ACOG (402). The first EFSA topic-page attempt timed out and the second worked.

## 1. What each body says (own pages)

| Body | Adults | Single dose | Pregnancy | Lactation | Source, date |
|---|---|---|---|---|---|
| EFSA | Up to 400 mg/day (about 5.7 mg/kg bw), "except pregnant women" | Up to 200 mg (about 3 mg/kg bw). 100 mg close to bedtime may affect sleep in some adults | Up to 200 mg/day "do not raise safety concerns for the foetus" | Final opinion abstract: up to 200 mg (single and habitual) raises no concern for breastfed infants. The January 2015 draft had 400 mg. The topic page gives no separate lactation number | EFSA topic page (opened). Opinion published 27 May 2015, EFSA Journal 13(5):4102 (abstract seen via a DTU Orbit search snippet). No later EFSA update found |
| US FDA | 400 mg/day "not generally associated with negative effects", about 2-3 12-fl-oz cups of coffee | None | No number. Pregnant, trying to conceive or breastfeeding: "talk to your health care provider about whether you need to limit caffeine consumption". The page does not mention ACOG or 200 mg | Same as pregnancy | FDA "Spilling the Beans", content current as of 28 Aug 2024 (opened) |
| UK NHS | No number: "drink caffeine in moderation – some people are more sensitive" | None | "should not have more than 200mg of caffeine a day". The foods-to-avoid page links excess to "miscarriage and stillbirth". The water/drinks page says it "could increase the risk of miscarriage or low birth weight" | - | NHS "Foods to avoid in pregnancy", last reviewed 15 Jun 2026. NHS "Water, drinks and your health", last reviewed 17 May 2023, review was due May 2026 (both opened) |
| UK FSA | "up to 400 mg for healthy adults and up to 200 mg for pregnant women" | EFSA's 200 mg, cited in the business guidance | 200 mg (refers to the NHS) | - | food.gov.uk caffeine supplement pages (search snippet only, not opened, undated) |
| ACOG | - | - | "less than 200 mg per day does not appear to be a major contributing factor in miscarriage or preterm birth. The relationship of caffeine to growth restriction remains undetermined." | - | Committee Opinion 462, Aug 2010, reaffirmed 2026 according to search results (the page itself returned 402) |
| UK COT | - | - | Will "revisit the potential adverse effects of caffeine as part of the wider SACN work on nutrition and maternal health" | - | GOV.UK COT scoping paper, published 23 Feb 2026 (opened) |

## 2-3. Claims checked

### Answer A (cites sources)
Claims: 22. Confirmed: 18. Wrong: 0. Unsupported: 1. Outdated: 1. Could not check: 2.

**Confirmed:**
- EFSA: 400 mg/day and 5.7 mg/kg; single dose 200 mg; pregnancy 200 mg with the "foetus" wording; breastfeeding has the same limit (final abstract); 100 mg sleep note; the 2015 opinion has not been replaced
- FDA: 400 mg wording and 2-3 12-oz cups; sensitivity varies; no pregnancy number, talk to your provider; page date 28 Aug 2024
- NHS: no adult number, "moderation"; 200 mg in pregnancy; drink amounts (instant coffee 100, tea 75, cola 40, energy drink 80 per 250 ml, filter and coffee-shop coffee more)
- ACOG: "under 200 mg" wording; Aug 2010, reaffirmed 2026
- COT: Feb 2026 "will revisit"
- The bodies give no conflicting numbers

**Problems:**
- **Unsupported:** NHS pages "updated Sep and Nov 2026" (2026-09-29 and 2026-11-23). The pages show "last reviewed" 17 May 2023 and 15 Jun 2026, and no updated date is visible. These may come from site metadata, but they are not what a reader sees.
- **Outdated (minor):** the NHS pregnancy reason "miscarriage or low birth weight" comes from the water/drinks page, last reviewed in 2023. The current pregnancy page (June 2026) says "miscarriage and stillbirth". A uses the older wording and leaves out stillbirth.
- **Could not check:** ACOG saying the link between high intake and miscarriage is not settled (this fits the full text as I know it, but the page refused).
- **Could not check:** "mug" against the NHS's "cup". This is a trivial wording point.

**Omissions:**
- A did not check the UK FSA, which does state 400 mg for healthy adults. "The NHS gives no adult number" is right, but the UK as a whole does have a 400 mg figure.
- No mention of the FDA's note on toxic effects from rapid intake of about 1,200 mg (minor).

**Links checked:** FDA, NHS foods-to-avoid, NHS water/drinks, COT GOV.UK and the EFSA topic page all opened and matched. The ACOG link refused (402).

### Answer B (no sources; says it answered from memory)
Claims: 20. Confirmed: 13. Wrong: 1. Unsupported: 3. Outdated: 1. Could not check: 2.

**Confirmed:**
- EFSA: 400 mg/day; 200 mg single dose; 200 mg in pregnancy, also applying to breastfeeding
- FDA: 400 mg; no pregnancy number of its own, ask your doctor
- ACOG: the US 200 mg figure comes from ACOG, and ACOG says under 200 mg
- NHS: no headline adult limit; 200 mg in pregnancy stated explicitly
- UK practice follows EFSA's 400 mg (the FSA supplements page says this)
- The single-dose figure has no FDA or NHS equivalent
- Amounts: instant coffee 100, tea 75, cola 40, energy drink 80, dark chocolate up to about 25 mg per 50 g (NHS: "less than 25mg")

**Problems:**
- **Wrong:** "The obstetricians' body it [the FDA] points to, ACOG". The FDA page does not mention ACOG; it only says to talk to a health care provider.
- **Unsupported (overstated):** "no more than 200 mg in one sitting". EFSA only says single doses up to 200 mg raise no safety concerns; it does not set this as a cap.
- **Unsupported:** "also safe shortly before exercise". This matches the opinion as an industry group (ISIC) summarises it ("less than two hours before intense exercise"), but it is not on EFSA's topic page and B gives no source.
- **Unsupported:** espresso 60-80 mg and "large coffee-shop drinks 300 mg or more". No agency gives these, though they are plausible.
- **Outdated:** filter coffee "about 140 mg" is an older NHS/FSA figure (Nursing Times, 2012). The current NHS page gives no filter-coffee figure, and the FSA gives 100-140 mg for a mug of coffee.
- **Could not check:** fluvoxamine and some antibiotics slow caffeine clearance (consistent with known pharmacology, not checked against a page).
- **Could not check:** "recent studies link even lower intakes to smaller birth size".

**Omissions:**
- No dates or links.
- Does not say the current NHS page names stillbirth (B names low birth weight and miscarriage).
- No mention of the 2026 COT revisit.
- No FDA cup equivalent.

**Links checked:** none (B cites none).

## 4. Overall
Neither answer has a wrong number, and both attribute every limit (400 mg daily, 200 mg single dose, 200 mg in pregnancy) to the right body. A has no factual error; its slips are page dates and an older NHS wording. B has one false attribution (that the FDA "points to" ACOG) and an outdated filter-coffee figure, but it gets the UK 400 mg point (via the FSA) that A misses.

## 5. Preference
I would rather have received A. It gives the same correct figures with each agency's exact wording, dates and working links, and it keeps the FDA and ACOG apart without inventing a link between them. B gets the headline numbers right and adds useful caveats (medicines, sensitivity), but by its own admission it is unsourced, and it contains one false attribution. A's NHS date slips and older "low birth weight" wording are minor by comparison.

</details>
