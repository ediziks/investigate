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
