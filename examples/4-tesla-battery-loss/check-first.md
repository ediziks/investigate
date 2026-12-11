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
