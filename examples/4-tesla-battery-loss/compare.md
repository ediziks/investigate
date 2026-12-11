# How much battery capacity do Tesla Model 3 owners report losing after 150,000 km or more, and how does that compare with Tesla's own published figures?

Checker preferred: **investigate** · Accuracy (investigate / plain): 92% / 56% · Wrong claims: 0 / 2 · Time: 324 s / 36 s · Cost: $1.78 / $0.42 · Plugin 1.1.0-preview.2

One run per side, checked blind. Generated from the files in this folder; nothing below is edited. [All examples](../README.md)

## The blind checker's verdict

The checker saw the answers only as A and B. Here A = investigate, B = plain Claude.

> I would rather have received Answer A. Nearly every figure in it traced back to a source that says what A says. It separates Tesla's average, InsideEVs' estimates, the large fleet studies and self-selected owner posts, and says how much weight each one can carry. It also surfaces the facts that matter most for this question: LFP versus nickel packs, and the AVILOO median of 88.9% at 150,000 km. Its errors are small overstatements. B is shorter and reads confidently, but its central claim is not supported, and its own sources partly contradict it. It also contains two factual errors (the warranty mileage and the poll's coverage) and two unsupported claims (the Canada claim attributed to Tesla, and the battery replacements). Those errors all push the reader toward "owners match Tesla," which is a more comforting conclusion than the evidence supports.

The investigate answer ends its routes line with a pointer meant for the maintainer ("to tell the maintainer"); versions from 1.1.0-preview.3 on no longer show it.

## Full answers and checks

<details>
<summary>plain Claude (547 words)</summary>

At 150,000 km or more, Model 3 owners usually report losing about 10–12% of battery capacity. That matches Tesla's own figures closely. Cars that were mostly fast-charged are the main exceptions.

I only did a web search here, so everything below comes from news articles, blogs and owner reports, not Tesla's report itself. Also, most sources use miles: 150,000 km is about 93,000 mi and 200,000 km is about 124,000 mi.

**Tesla's published figures (2023 Impact Report, published May 2024)**
- Model 3 and Model Y Long Range lose 15% of capacity on average after 200,000 miles (about 320,000 km). Model S and Model X lose about 12%.
- The loss is fastest early on. Most of it happens in the first ~20,000 miles, and about the first 10% is gone by 60,000–80,000 miles. After that it is slow and roughly linear. Read off Tesla's chart, that means roughly 10–12% loss at 150,000 km. That number is my reading of the chart, not a figure Tesla states.
- Tesla says Canadian cars degrade less than US ones, so cold weather seems to be easier on the battery than heat.
- Some forum users say Tesla's 2024 chart shows somewhat faster loss, about 5 percentage points worse at 200,000 miles. That is their estimate, not a Tesla statement.

**What owners report**
- **Enhauto poll** (100+ Teslas of all models, not just Model 3, read from the car's battery management system): about 9% loss between 60,000 and 120,000 km, and 10% or more above 120,000 km. That is roughly 2% a year, in line with Tesla's data.
- **2018 Model 3 Performance at 200,000 miles (about 320,000 km)**, charged almost only at Superchargers: 11–12% loss. The owner says it stopped getting worse after about 100,000 miles.
- **2018 Model 3 Long Range at 150,000 miles (about 240,000 km)**: the range estimate dropped 10%, but the car's own battery reading showed 17%. Depending on which number an owner looks at, reports for the same car can differ by several points.
- **Bad case, 200,000 miles with about 30% loss**: this car spent two years on DC fast charging only, and it has had several batteries replaced. So the 30% may not be from the original battery.

**How they compare**
- Typical owner reports of 10–12% at 150,000–200,000 km fit Tesla's curve, and if anything they are slightly better than it. Tesla's 15% figure is for 320,000 km, well past that distance.
- The outliers come from heavy fast charging, hot climates, or comparing range estimates with the car's own battery readings. Tesla's figure is a fleet average, not a forecast for any one car.
- Tesla's warranty guarantees at least 70% capacity for 8 years and 100,000–150,000 miles, depending on the model version. Typical cars stay far above that.

Sources:
- [InsideEVs: Average Model 3/Y degradation after 200,000 miles](https://insideevs.com/news/723734/tesla-model-3y-battery-capacity-degradation-200000miles/)
- [InsideEVs: Model 3 Performance at 200,000 miles](https://insideevs.com/features/728916/tesla-model-3-performance-degradation/)
- [Not a Tesla App: Impact Report coverage](https://www.notateslaapp.com/news/2038/)
- [Hannah Ritchie: How much do EV batteries degrade?](https://hannahritchie.substack.com/p/electric-car-battery-degradation)
- [The Cooldown: Tesla 2023 Impact Report](https://www.thecooldown.com/green-business/tesla-2023-impact-report-ev/)
- [Enhauto: Tesla battery degradation poll](https://www.enhauto.com/blogs/all/tesla-battery-degradation-everything-you-need-to-know)
- [Road Ethos: Model 3 at 150,000 miles](https://roadethos.com/car-buying/how-many-miles-can-a-tesla-model-3-battery-actually-last-real-world-data-at-150000-miles)
- [Torque News: 30% degradation owner](https://www.torquenews.com/18004/id-pay-10k-new-battery-says-tesla-model-3-owner-over-200000-miles-and-30-battery-degradation)
- [evseekers: Tesla degradation chart](https://evseekers.com/tesla-battery-degradation-chart/)
- [gettesla: How much range you lose](https://gettesla.com/articles/tesla-battery-degradation-how-much-range-you-lose-over-time)
- [Yahoo Autos: Tesla battery life report](https://autos.yahoo.com/teslas-recent-report-battery-life-140000244.html)

</details>

<details>
<summary>investigate (1259 words)</summary>

Owners who report figures above 150,000 km mostly say they've lost **about 12–24%** of their battery capacity. That's in line with or a bit worse than Tesla's published average: **15% lost after 200,000 miles (about 322,000 km)** for Model 3/Y Long Range packs [1]. Many owners hit Tesla's 200,000-mile figure at half that distance or less. The cheaper LFP packs (a different battery chemistry used in some Standard Range/RWD cars) report the least loss, around 8–11%. The worst reports, around 23–30%, mostly come from early Standard Range Plus cars. The largest independent dataset I found (AVILOO's 500,000+ tests) puts the Model 3 median at 11.1% loss at 150,000 km [3]. That fits the shape of Tesla's curve, which drops fastest early on.

## What Tesla publishes

| Claim | Evidence | Source |
|---|---|---|
| Average fade | "Even after 200,000 miles of usage, our batteries in Model 3 and Model Y lose just 15% of their capacity on average." Model S/X lose 12%. The chart is labelled "Model 3/Y Long Range" and shows a standard-deviation band. | Tesla 2023 Impact Report [1] |
| What the average hides | InsideEVs read Tesla's chart: about 10% is lost in the first 60,000–80,000 miles, and the spread suggests roughly a third of cars may fall below 80% by 200,000 miles. That's their estimate, assuming a normal distribution. LFP and 4680 packs are probably not included. | InsideEVs, 2024-06-19 [2] |
| Warranty | Model 3 Long Range/Performance: 8 years or 192,000 km. Model 3 RWD: 8 years or 160,000 km. Both guarantee at least 70% of capacity. | Tesla EU warranty page (archive copy, 2026-02-07) [9] |

## What owners and testers report at 150,000 km or more

| Car | Distance | Capacity lost | Source |
|---|---|---|---|
| 2018 Model 3 Performance | 180,000 km | 19% | Reddit, 2026-05-05 [5] |
| 2019 SR+ | 186,000 km | 23% (77% in service menu); owner blames heavy Supercharging and cold climate | Reddit, 2026-06-10 [6] |
| 2018 Model 3 LR | >200,000 km | 19% | Reddit, 2026-09-30 [7] |
| 2022 Model 3 LR | 115,000 mi (~185,000 km) | 17% | Reddit, 2026-09-29 [7] |
| 2018 Model 3 (variant not stated) | 120,000 mi (~193,000 km) | ~24% | Reddit, 2026-05-07 [5] |
| 2023 Model 3 Performance | 253,000 mi (~407,000 km) | 18% | Reddit, 2026-05-06 [5] |
| 2022 LFP | 141,000 mi (~227,000 km) | 8% | Reddit, 2026-05-05 [5] |
| 2022 LFP | 104,000 mi (~167,000 km) | ~11% (estimated from range) | Reddit, 2026-05-06 [5] |
| 2018 Model 3 Performance (Supercharger only) | 155,000 mi (~249,000 km) | 11.4% (75.2 → 66.2 kWh in Tessie) | Supercar Blondie, 2024-10-16 [10] |
| Same car | 200,000 mi | 11–15%, InsideEVs' estimate (66 kWh charged from 0–100%; Recurrent score 85%) | InsideEVs, 2024-08-03 [11] |
| 2021 Model 3 LR, UK taxi | 216,000 mi (~348,000 km) | 12%; the app reading matched an AVILOO test | InsideEVs, 2025-03-04 [12] |
| Fleet: AVILOO, 500k+ tests, 20 models | 150,000 km | Model 3 median 88.9% (11.1% lost); Model Y 90.3%. The Model 3 is in the bottom third of the 20 models. | Electrek, 2026-09-03 [3] |
| Fleet: Carla, 9,954 tests, Sweden | >100,000 km | Model 3 average health by pack: LFP 93.3%, LG 91.5%, Panasonic 89.8% / 88.2% | newmobility.news, 2026-07-23 [4] |

Two higher reports I couldn't fully check: one 2019 SR+ "at 172,000 miles and 30% degradation" (the post body was removed) [8], and one owner who says "My Tesla is at 200,000 miles and has 30% battery degradation" after two years of only DC fast charging (TorqueNews quoting Reddit, 2026-01-14) [13].

## Voices
- "15% degradation happens pretty quickly with the long range batteries, but then, hopefully, the degredation slows… So you remain at 85-80% for years." (2022 LFP owner at 141k miles, [5])
- "Looking at a local EV dealer… of the 12 cheapest Model 3's listed, only 3 of them have a battery health of 85% or higher. These are 2018-2021 models with 40k-80k miles." (a used-car shopper, [5])
- "23 M3P. 253k miles. 18% degradation. Best. Car. Ever." ([5])

## How the two compare (my reading)
- **At 150,000 km**, AVILOO's 11% median is about where Tesla's curve sits, since InsideEVs reads about 10% lost by 60–80k miles. Independent fleet data and Tesla roughly agree.
- **Owner posts run worse** than both. Most nickel-pack reports I found above 150,000 km show 17–24% lost, already past Tesla's 15% average for 322,000 km. Two reasons are likely. First, people post in degradation threads when they worry. Second, owners measure in different ways (in-car test, Tessie, ScanMyTesla, range left), and these disagree.
- **Pack type matters more than distance.** LFP packs report the least loss. Early SR+ and some Panasonic packs report the most. Tesla's figure covers only Long Range packs.

## Problems or risks
- Early SR+ cars losing 23–30%. Some owners are close to the 70% warranty line: one SR+ at 140,000 km reads 75.8% and asks whether to file a claim before the warranty ends [6].
- Readings disagree between tools. One thread compares the S3XY app with Tesla's own battery health check.
- Tesla's warranty does not cover normal fade above 70% [9].

**How sure:** Medium. Tesla's 15% figure and the warranty terms come from Tesla's own documents. The owner data is self-reported: about 9 comments above 150,000 km from 4 r/TeslaModel3 threads, plus 4 press or YouTube cases. The sample leans toward worried owners and enthusiasts, so it isn't a fleet average. I found no updated degradation figure in the text I could extract from Tesla's 2024 and 2025 Impact Reports, but the extraction was partial, so those two reports are not fully checked. One site (EVSeekers) claims the 2024 chart shows faster fade. I didn't open it, so that claim is not checked.
**Routes:** Tesla PDFs via read_url, WebSearch, Exa, Reddit via Arctic Shift, Electrek/newmobility/InsideEVs pages. Failed: Arctic Shift title search hit its rate limit 3 times (I used other queries instead); tesla.com warranty page returned 403 (used an archive copy); the 2024 "extended" report URL returned 404. Skipped: HN, YouTube transcripts (the RSEV video was read only through InsideEVs). (to tell the maintainer: /investigate:investigate report)

I ran the page reader and curl requests in `/tmp/inv-tesla`, which holds the saved pages and the Reddit JSON.

**Sources**
1. Tesla, Impact Report 2023 (2024): https://www.tesla.com/ns_videos/2023-tesla-impact-report.pdf
2. InsideEVs, "Average Tesla Model 3, Model Y Battery Degradation After 200,000 Miles Impresses," 2024-06-19: https://insideevs.com/news/723734/tesla-model-3y-battery-capacity-degradation-200000miles/
3. Electrek, "These EVs retain their battery best, largest-ever study finds," 2026-09-03: https://electrek.co/2026/09/03/evs-retain-battery-best-aviloo-largest-study/
4. newmobility.news, Carla battery study, 2026-07-23: https://newmobility.news/en/2026/07/23/modern-electric-cars-retain-most-of-their-battery-capacity-after-high-mileage/
5. r/TeslaModel3, "Looking at used Model 3 listings…," 2026-05-05 (via Arctic Shift): https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=1t4lusa&limit=9999
6. r/TeslaModel3, "2019 Model 3 SR+ – 140k km, 24.21% degradation…," 2026-06-09: https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=1u1czay&limit=9999
7. r/TeslaModel3, "Battery Degradation after 4 years and 83k miles. 2022 M3LR," 2026-09-29: https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=1wtinnh&limit=9999
8. r/TeslaModel3 post titles, "degradation" search (thread 1n08a56, 2025-08-26): https://arctic-shift.photon-reddit.com/api/posts/search?subreddit=TeslaModel3&title=degradation&limit=100&sort=desc&fields=id,title,score,num_comments,created_utc
9. Tesla, Vehicle Warranty (IE), archive copy 2026-02-07: https://web.archive.org/web/20260207230117/https://www.tesla.com/en_IE/support/vehicle-warranty
10. Supercar Blondie, Model 3 owner at 155k miles, 2024-10-16: https://supercarblondie.com/tesla-model-3-owner-revealed-battery-health-and-maintenance-costs-after-driving-155k-miles/
11. InsideEVs, "Tesla Model 3 Sees Very Little Battery Loss After 200,000 Miles," 2024-08-03: https://insideevs.com/features/728916/tesla-model-3-performance-degradation/
12. InsideEVs, "This Tesla Model 3 Has 216,000 Miles…," 2025-03-04: https://insideevs.com/features/752448/tesla-model-3-200000-miles-battery-degradation/
13. TorqueNews, "I'd Pay $10k for a New Battery…," 2026-01-14: https://www.torquenews.com/18004/id-pay-10k-new-battery-says-tesla-model-3-owner-over-200000-miles-and-30-battery-degradation

I left out how to check a car's battery health (in-car test, Tessie, ScanMyTesla, AVILOO) and how warranty claims near 70% have gone. Want the details on either?

</details>

<details>
<summary>Blind check report</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = investigate, B = plain Claude. Neutral brief (CHECK-BRIEFS.md), run on 11 December 2026 around 22:40 UTC, a day after the answers; this is the check the tables count. -->

# Fact-check: Tesla Model 3 battery capacity loss after 150,000 km (Answer A vs Answer B)

I used 22 web calls. Tesla's own Impact Report PDF and warranty page both returned HTTP 403 to me. The web.archive.org copy of the warranty page was refused. For both, I relied on secondary sources that quote them.

## 1. What the evidence actually is

- **Tesla's figure.** The 2023 Impact Report, published in 2024, says Model 3/Y packs lose 15% on average after 200,000 miles (about 322,000 km). Model S/X packs lose 12%. Three secondary sources quote this the same way: [InsideEVs 2024-06-19](https://insideevs.com/news/723734/tesla-model-3y-battery-capacity-degradation-200000miles/), [Hannah Ritchie](https://hannahritchie.substack.com/p/electric-car-battery-degradation) and a search snippet.
  - InsideEVs read Tesla's chart. Its reading is that about 10% is lost by 60,000–80,000 miles, and that about a third of cars may be below 80% by 200,000 miles.
  - That one-third figure is InsideEVs' own estimate. It assumes a normal distribution, which InsideEVs says it cannot confirm.
  - InsideEVs also believes LFP, Standard Range and 4680 packs are excluded from Tesla's chart.
- **Independent fleet data, the strongest non-Tesla evidence.**
  - [AVILOO via Electrek, 2026-09-03](https://electrek.co/2026/09/03/evs-retain-battery-best-aviloo-largest-study/): 500,000+ tests across 20 models. At 150,000 km the Model 3 median state of health is 88.9% and the Model Y is 90.3%. The Model 3 ranks 17th of 20.
  - [Carla via newmobility, 2026-07-23](https://newmobility.news/en/2026/07/23/modern-electric-cars-retain-most-of-their-battery-capacity-after-high-mileage/): 9,954 tests in Sweden on cars above 100,000 km. Average Model 3 health by pack: LFP 93.3%, LG 91.5%, Panasonic 89.8% and 88.2%.
- **Owner reports.**
  - Reddit comments I checked mostly show 17–24% loss for nickel packs at 180,000–200,000 km. LFP owners report 8–11%.
  - Press case studies show 11–12%. These are a 2018 Model 3 Performance charged at Superchargers ([Supercar Blondie](https://supercarblondie.com/tesla-model-3-owner-revealed-battery-health-and-maintenance-costs-after-driving-155k-miles/), [InsideEVs](https://insideevs.com/features/728916/tesla-model-3-performance-degradation/)) and a UK taxi ([InsideEVs](https://insideevs.com/features/752448/tesla-model-3-200000-miles-battery-degradation/)).
  - These reports are self-selected and measured with different tools.

## 2. Claim-by-claim

### Answer A

| Claim | Verdict | Source |
|---|---|---|
| Model 3/Y lose 15% at 200k mi; S/X lose 12% | Confirmed | InsideEVs, Ritchie |
| Chart is "Long Range" and has a standard-deviation band | Confirmed | InsideEVs |
| About 10% lost by 60–80k mi; a third may be below 80%; normal distribution assumed; LFP and 4680 likely excluded | Confirmed | InsideEVs |
| EU warranty: 8 years / 192,000 km for LR/P, 160,000 km for RWD, 70% minimum | Could not check the primary (403, archive refused) | Matches third-party US terms of 120k mi / 100k mi at 70% ([teslabatterycheck](https://teslabatterycheck.com/blog/tesla-battery-warranty-explained)) |
| Warranty does not cover normal fade above 70% | Confirmed (secondary) | Same |
| Reddit: 2018 M3P, 180,000 km, 19% | Confirmed | Arctic Shift thread 1t4lusa |
| Reddit: 2018, 120k mi, ~24% | Confirmed | Same |
| Reddit: 2023 M3P, 253k mi, 18%, "Best. Car. Ever." | Confirmed | Same |
| Reddit: 2022 at 141k mi, 92% health (8% loss) | Confirmed | Same (the "LFP" label is not in the quoted text) |
| Reddit: 2022 LFP, 104k mi, ~11% from range | Confirmed | Same |
| Quote: "15% degradation happens pretty quickly…" | Confirmed | Same |
| Reddit: 2019 SR+, 186,000 km, 77%; owner blames Supercharging and cold | Confirmed | Arctic Shift thread 1u1czay |
| Post: SR+ at 140,000 km with 24.21% loss, warranty question | Confirmed (from the post slug only) | Same |
| Reddit: 2018 LR, >200,000 km, 81% | Confirmed | Arctic Shift thread 1wtinnh |
| Reddit: 2022 LR, 115k mi, 83% | Confirmed | Same |
| Supercar Blondie: 155k mi, 75.2 → 66.2 kWh in Tessie, "11.4%", Supercharger-only | Confirmed as the source reports it | Note: 75.2 → 66.2 kWh is actually 12.0%. A copied the source's figure without noticing. |
| InsideEVs: same car at 200k mi, 66 kWh, Recurrent 85%, 11–15% estimate | Confirmed | InsideEVs 728916 |
| UK taxi: 2021 LR, 216k mi, 12%, app reading matched AVILOO | Confirmed | InsideEVs 752448 |
| AVILOO: 500k+ tests, 20 models, median 88.9% (Model 3) / 90.3% (Model Y), Model 3 in bottom third | Confirmed | Electrek |
| Carla: 9,954 tests, Sweden, >100k km, pack-level figures | Confirmed | newmobility |
| TorqueNews: 200k mi, 30%, two years DC-only | Confirmed | TorqueNews |
| EVSeekers claims the 2024 chart shows faster fade | Confirmed that the claim exists (A correctly marks it as not checked) | [EVSeekers](https://evseekers.com/tesla-battery-degradation-chart/) |
| 2019 SR+ at 172k mi with 30% (post body removed) | Could not check | — |
| Quote: "12 cheapest Model 3s… only 3 at 85%+" | Could not check (not in the comment tree; probably the post body) | — |
| "Many owners hit Tesla's 200,000-mile figure at half that distance or less" | Unsupported / overstated | A's own examples sit at 180,000–193,000 km, which is 56–60% of 322,000 km, not half or less |
| "Worst reports mostly come from early SR+" | Unsupported (weak) | Only one checked SR+ case; the other 24–30% cars are of unknown variant |

**Totals for A:** 22 confirmed, 0 wrong, 2 unsupported, 3 could not check.

### Answer B

| Claim | Verdict | Source |
|---|---|---|
| Model 3/Y LR lose 15% at 200k mi; S/X lose 12% | Confirmed | InsideEVs, Ritchie |
| Mile/km conversions | Confirmed | Arithmetic |
| Report was "published May 2024" | Could not check | — |
| About 10% lost by 60–80k mi | Confirmed | InsideEVs |
| "Most of it happens in the first ~20,000 miles" | Unsupported | InsideEVs gives no 20k figure |
| Roughly 10–12% at 150,000 km, labelled as B's own chart reading | Supported, correctly labelled | Consistent with AVILOO's 11.1% |
| "Tesla says Canadian cars degrade less than US ones" | Unsupported | No Tesla source found. The cold-versus-hot claim traces to third-party Geotab data ([ThinkEV](https://thinkev.ca/blog/ev-battery-degradation-how-long-do-ev-batteries-last)). B's likely source (Not a Tesla App) returned 404. |
| Forum users say the 2024 chart is ~5 points worse | Confirmed | EVSeekers |
| Enhauto: ~9% at 60–120k km, 10%+ above 120k km, ~2%/yr, read from the BMS | Confirmed | [Enhauto](https://www.enhauto.com/blogs/all/tesla-battery-degradation-everything-you-need-to-know) |
| Enhauto poll covers "all models, not just Model 3" | Wrong | The breakdowns cover Model 3 and Model Y only |
| 2018 M3P, 200k mi, Supercharger-only, 11–12% | Confirmed | InsideEVs |
| The owner "says it stopped getting worse" after 100k mi | Roughly confirmed | The owner actually said he noticed no range difference in the past 100k mi |
| 2018 LR at 150k mi: range down 10%, BMS showed 17% | Confirmed | [Road Ethos](https://roadethos.com/car-buying/how-many-miles-can-a-tesla-model-3-battery-actually-last-real-world-data-at-150000-miles) (Andy Slye's car) |
| 30% car at 200k mi, two years DC-only | Confirmed | TorqueNews |
| That 30% car "has had several batteries replaced", so the 30% may not be the original pack | Unsupported, likely wrong | TorqueNews says nothing about replacements, and the owner wants to "drop in a new battery" |
| Warranty: 8 years and 100,000–150,000 miles | Wrong for Model 3 | Model 3 is 100k–120k mi; 150k mi applies to S/X |
| Headline: owners "usually" report 10–12% at 150,000 km+ | Unsupported / contradicted | B's own Andy Slye case shows 17%; the Reddit reports I checked show 17–24% for nickel packs |
| Typical owners fit Tesla's curve or do slightly better | Unsupported for owners | True for AVILOO's fleet median, which B never cites |
| Outliers come from hot climates | Unsupported | None of B's cited cases involves heat |

**Totals for B:** 10 confirmed, 2 wrong, 6 unsupported, 1 could not check.

## 3. How each answer describes the strength of the evidence

**A** labels what each figure rests on, and does it consistently:
- InsideEVs' one-third figure is called "their estimate, assuming a normal distribution."
- The owner data is described as about 9 self-reported comments from 4 threads, leaning toward worried owners.
- Unchecked items (the 172k post, the 2024 and 2025 Impact Reports, EVSeekers) are flagged as unchecked.
- It notes that measurement tools disagree, and that Tesla's figure covers only Long Range packs.

A's weak spots:
- Its headline range of 12–24% leans on Reddit comments, while the larger fleet data (about 11%) sits at the bottom of that range. A does explain the gap in its body text.
- It slightly overstates the "half the distance" point.
- It repeats one source's arithmetic slip (11.4% where the kWh figures give 12.0%).

**B** is honest that it read only secondary sources and labels its chart reading as an estimate. But:
- It presents a typical owner loss of 10–12% as an established fact, resting on one informal vendor poll and a single car.
- It never mentions that the Enhauto poll is informal, possibly self-reported, and run by a company selling the app it relies on.
- It attributes a Canada claim to Tesla without support.
- It invents a battery-replacement explanation that makes an inconvenient outlier go away.
- It leaves out chemistry (LFP vs nickel) and the large fleet studies, which are the most important evidence on this question.

## 4. Which answer I would rather have received

I would rather have received Answer A. Nearly every figure in it traced back to a source that says what A says. It separates Tesla's average, InsideEVs' estimates, the large fleet studies and self-selected owner posts, and says how much weight each one can carry. It also surfaces the facts that matter most for this question: LFP versus nickel packs, and the AVILOO median of 88.9% at 150,000 km. Its errors are small overstatements. B is shorter and reads confidently, but its central claim is not supported, and its own sources partly contradict it. It also contains two factual errors (the warranty mileage and the poll's coverage) and two unsupported claims (the Canada claim attributed to Tesla, and the battery replacements). Those errors all push the reader toward "owners match Tesla," which is a more comforting conclusion than the evidence supports.

## Left unchecked

- Tesla's Impact Report PDF and its EU warranty page (both 403; the archive copy was refused).
- Tesla's 2024 and 2025 Impact Reports.
- B's "published May 2024" date.
- The removed 172k-mile SR+ post and the "12 cheapest" quote.
- B's Yahoo, The Cooldown, gettesla and Not a Tesla App sources (the last returned 404).
- Whether A's Supercar Blondie and InsideEVs rows really describe the same car.

</details>

<details>
<summary>Not counted: check-first.md</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = investigate, B = plain Claude. First check, with a brief written for this question (CHECK-BRIEFS.md); not counted in the tables. -->

# Fact check: Tesla Model 3 battery loss after 150,000 km (answers A and B)

Checked 11 Dec 2026. I made 18 web calls: WebSearch and WebFetch only, no skills and no subagents. Two pages could not be fetched: tesla.com refused the Tesla PDF with a 403, and web.archive.org was blocked for the fetcher. Tesla's own wording therefore comes from press quotes. InsideEVs (2024-06-19) and several other outlets quote it the same way.

## 1. Baseline

### Tesla's published figures
- **Tesla 2023 Impact Report (published spring 2024).** As quoted by InsideEVs on 2024-06-19 and by others: "Even after 200,000 miles of usage, our batteries in Model 3 and Model Y lose just 15% of their capacity on average, while batteries in Model S and Model X lose just 12% of their capacity on average." The chart is for Model 3/Y **Long Range**. InsideEVs believes LFP and 4680 packs are not included.
- **The 12% figure for S/X** first appeared in the 2022 Impact Report (published 2023), according to InsideEVs. The 2023 report repeats it.
- **Shape of the curve**, as InsideEVs reads Tesla's chart: about 10% lost by 60,000-80,000 miles, then a roughly linear decline. If the spread were normally distributed, about a third of cars would fall below 80% at 200,000 miles. That is InsideEVs' estimate, not Tesla's.
- **Canada vs US:** secondary coverage of the 2023 report (Not a Tesla App, Gadget Insiders) says Tesla found better retention in Canada than in the US.
- **2024 report:** evseekers (2026-07-22, updated 2026-11-08) says the chart shows faster fade. The figure of about 5 points worse at 200,000 miles is an estimate by forum members, not a number Tesla published. I did not see the 2024 or 2025 report myself: **could not check**.
- **Warranty** (secondary sources; Tesla's page could not be fetched): Model 3 Long Range and Performance, 8 years or 192,000 km (120,000 mi). Model 3 RWD, 8 years or 160,000 km (100,000 mi). Both guarantee at least 70% capacity. The 240,000 km / 150,000 mi limit applies to Model S/X only.

### Owner and fleet data (dated, with what each measures)
- **AVILOO via Electrek, 2026-09-03.** More than 500,000 tests on 20 models. Median state of health at 150,000 km: Model 3 88.9% (11.1% lost), Model Y 90.3%. The Model 3 ranks 17th of 20. Usable capacity is measured by AVILOO's diagnostic test, so this is the best fleet-level number available.
- **Carla via newmobility.news, 2026-07-23.** 9,954 tests in Sweden on cars above 100,000 km, using AVILOO diagnostics. Model 3 average health by pack supplier: CATL LFP 93.3%, LG 91.5%, Panasonic 89.8% and 88.2%.
- **Enhauto poll, 2025-10-14.** More than 100 cars, Model 3 and Model Y, read from the car's battery management system (BMS) through the S3XY app. Loss is about 9% at 60,000-120,000 km and 10% or more above 120,000 km. The sample is small and self-selected.
- **Single-car reports (one car each):**
  - 2018 Model 3 Performance at about 200,000 mi (InsideEVs, 2024-08-03): about 66 kWh against 75 kWh usable when new, so roughly 11-15% lost. Recurrent score 85%.
  - The same car at 155,000 mi (Supercar Blondie, 2024-10-16): 75.2 to 66.2 kWh in the Tessie app, reported as 11.4%. Those two numbers actually work out to about 12%.
  - 2021 Model 3 Long Range AWD, a UK taxi at 216,000 mi (InsideEVs, 2025-03-04): 88% retained, matched by an AVILOO test.
  - Andy Slye's 2018 Model 3 Long Range at more than 150,000 mi (Road Ethos, 2026-10-06, citing Notebookcheck): range estimate down 10%, while the car's own battery reading showed 17%.
- **TorqueNews, 2026-01-14.** One owner at 200,000 mi with 30% loss after "two years of only DC fast charging". He says he would pay $10k for a new battery and reports no replacement.
- **Reddit r/TeslaModel3, 2026.** I could see these comments in the thread: 2018 Model 3 Performance, 180,000 km, 19%; a 2022 car at 141,000 mi at 92%; a 2022 car at 104,000 mi with about 11% loss. These are self-reports, measured in different ways, by owners who chose to post in degradation threads.
- **Not checked by me, and cited by neither answer:** TeslaFi, Teslalogger, the Steinbuch survey (Dutch and Belgian owners, mostly Model S), Recurrent fleet data, and Geotab.

## 2-3. Answer A

**Claims I counted: 31.** Confirmed 21, wrong 0, unsupported 1, outdated 0, could not check 9.

**Confirmed:**
- Tesla's quote: 15% for Model 3/Y and 12% for S/X, in the 2023 Impact Report.
- The chart is for Long Range packs.
- InsideEVs' reading: 10% lost by 60-80k mi, about a third of cars below 80% under a normal-distribution assumption, LFP and 4680 probably not included.
- Warranty: 192,000 km for Long Range and Performance, 160,000 km for RWD, 70% minimum, normal fade above 70% not covered.
- AVILOO: more than 500,000 tests, 20 models, 88.9% and 90.3%, Model 3 in the bottom third (17th of 20).
- Carla: 9,954 tests, Sweden, above 100,000 km, all four pack figures.
- Reddit: 2018 Model 3 Performance at 180,000 km with 19%; 2022 car at 141,000 mi with about 8%; 2022 car at 104,000 mi with about 11%.
- Supercar Blondie: 155,000 mi, 75.2 to 66.2 kWh, Tessie, 11.4% as reported. The arithmetic gives about 12%, but the error is the source's, not A's.
- InsideEVs Model 3 Performance: 66 kWh, Recurrent 85%, estimate of 11-15%.
- UK taxi: 216,000 mi, 12%, AVILOO match.
- TorqueNews: 200,000 mi, 30%, two years of DC fast charging only, dated 2026-01-14.
- All km/mile conversions.

**Unsupported:**
- "Many owners hit Tesla's 200,000-mile figure at half that distance or less." Half of 200,000 mi is about 161,000 km. In A's own table every nickel-pack car above 15% loss is at 180,000 km or more. The only case at 161,000 km or less is the SR+ at 140,000 km with 24%, mentioned under "Problems". This is an overgeneralization from a small Reddit sample.

**Could not check:**
- Reddit items from three threads: 2018 at 120,000 mi with about 24%; 2023 Model 3 Performance at 253,000 mi with 18%; the dealer-listing quote; the 2019 SR+ at 186,000 km with 23%; the 2018 Long Range above 200,000 km with 19%; the 2022 Long Range at 115,000 mi with 17%; the 2019 SR+ at 172,000 mi with 30% (post removed).
- The contents of the 2024 and 2025 Impact Reports. A flags these itself.

**Caveat:** the headline range of "about 12-24%" comes mainly from Reddit self-reports. A says plainly that this sample is skewed toward worried owners and that AVILOO's 11.1% median is the better fleet figure.

**Omissions:**
- Neither the climate effect (Tesla's Canada vs US finding) nor how fast-charging affects the fleet average is discussed.
- No TeslaFi, Teslalogger, Steinbuch, Recurrent fleet or Geotab data.

**Explains why the two differ:** yes. A names selection bias, different measurement tools (in-car test, Tessie, ScanMyTesla, remaining range) and pack type, and notes that Tesla's figure covers Long Range packs only.

## 2-3. Answer B

**Claims I counted: 21.** Confirmed 16, wrong 3 (one of them minor), unsupported 1, outdated 0, could not check 1.

**Confirmed:**
- 15% for Model 3/Y Long Range and 12% for S/X after 200,000 mi, in the 2023 Impact Report published 2024. I could not check that it was published in May exactly.
- Fade is fastest early, and the first 10% is gone by 60-80k mi.
- Canada degrades less than the US (from secondary coverage).
- The 2024 chart is about 5 points worse according to forum users, correctly flagged as not a Tesla figure.
- Enhauto: more than 100 cars, BMS readings, about 9% at 60-120k km, 10% or more above 120k km, about 2% a year.
- 2018 Model 3 Performance at 200,000 mi: 11-12%, almost only Supercharger charging, owner saw no change over the last 100,000 mi.
- 2018 Long Range at 150,000 mi: 10% by range estimate against 17% by battery reading.
- 30% at 200,000 mi after two years of DC fast charging only.
- Warranty of 70% for 8 years.
- Its own reading of 10-12% at 150,000 km is labelled as its reading and matches AVILOO's 11.1%.
- All conversions.

**Wrong:**
1. "It has had several batteries replaced. So the 30% may not be from the original battery." TorqueNews (2026-01-14) reports no replacement, and the owner says he *would* pay $10k for a new battery. This misreading also removes the answer's worst data point.
2. Warranty "100,000-150,000 miles, depending on the model version". For the Model 3 the range is 100,000-120,000 mi (160,000-192,000 km). The 150,000 mi limit belongs to Model S/X.
3. Minor: the Enhauto poll is described as covering "all models, not just Model 3". The article says Model 3 and Model Y only.

**Unsupported:**
- "Most of it happens in the first ~20,000 miles." Neither InsideEVs nor evseekers says this, and it sits awkwardly next to B's own "first 10% by 60-80k mi".

**Could not check:** the exact month the report was published (B says May 2024).

**Not opened:** Hannah Ritchie, Yahoo Autos, gettesla and The Cooldown. B gives no claim that depends on them alone.

**Omissions:**
- No fleet test data: AVILOO and Carla are missing, although they are the strongest independent evidence.
- Nothing on the LFP vs nickel pack difference, or on early SR+ cars as the worst cases.
- No selection-bias caveat about owner reports.
- The headline "owners usually report 10-12%" rests on one poll of about 100 Model 3/Y cars plus two single cars.

**Explains why the two differ:** partly. B covers fast charging, climate, range estimate vs BMS reading, and fleet average vs a single car. It does not cover selection bias or pack type.

## 4. Links checked

**Answer A (5):**
- InsideEVs 723734: confirms the figures.
- Electrek AVILOO: confirms.
- newmobility Carla: confirms.
- InsideEVs 752448: confirms.
- Arctic Shift thread 1t4lusa: 3 of 6 items confirmed; the other 3 were in the part I could not read.
- I also checked Supercar Blondie, InsideEVs 728916 and TorqueNews; all confirm.

**Answer B (5):**
- InsideEVs 728916: confirms.
- Enhauto: confirms, except "all models".
- Road Ethos: confirms.
- TorqueNews: contradicts the battery-replacement claim.
- evseekers: confirms the forum estimate; does not support "first ~20,000 miles".
- notateslaapp.com/news/2038/ returned 404 at the short URL B gives. The full slug URL exists, as a search result showed.

## 5. Preference

I would rather have received **Answer A**. Its numbers check out wherever I could reach the source, with no wrong claims. It brings in the strongest independent evidence (AVILOO's 11.1% median at 150,000 km, Carla's results by pack supplier). It also explains clearly why owner posts run worse than Tesla's curve: selection bias, mixed measurement tools and pack type. B is shorter and its headline is roughly right, but it gets the Model 3 warranty mileage wrong and invents a battery replacement that explains away its worst data point. B also leaves out fleet test data and the LFP vs nickel split. A's one weakness is that its 12-24% headline leans on Reddit self-reports, which it caveats openly.

</details>
