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
