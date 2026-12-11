<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = plain Claude, B = investigate. -->

# Fact-check: how often people check their phones (answer A vs answer B)

**The evidence.** There are two kinds of number, and they rest on very different evidence.

- **Self-report surveys** from companies with something to sell:
  - Asurion 2019: 96 a day.
  - Asurion 2022: 352 "reaches for the device" a day.
  - Reviews.org: 344, then 144, 205 and now 186 a day.
  - These swing widely from year to year, so they are not measurements.
- **Logged studies** are small but are real measurements:
  - Andrews et al. 2015: 23 people, mean 84.68 uses a day, SD 55.
  - Shaw et al. 2020: 46 Android users averaged 133.18; 199 iPhone users averaged 85.76 pickups.
  - dscout 2016: 94 people, 76 sessions a day.
  - Company device data: RescueTime about 58 pickups a day; Apple said about 80 unlocks a day in a 2016 press briefing.
- **Guessing is poor.** In the logged studies, people guessed about 37–55% of their real pickups. The Parry 2021 meta-analysis found pooled r = 0.38 between self-reported and logged use.

## Primary sources I opened

- **Asurion/PR Newswire 2022 release:** 352 figure; footnotes give the method for both the 2019 and 2022 surveys.
- **Andrews et al., *PLOS ONE* 2015.**
- **Shaw et al. 2020:** the full Bristol PDF.
- **dscout 2016 PDF.**
- **Parry et al. 2021:** full PDF (gwern copy).
- **Fox 5, 2021.**
- **Reviews.org:** the 2026 and 2022 pages.
- **RescueTime blog.**
- **VentureBeat 2013:** on the Meeker/Ahonen 150 figure.

**Pages that refused me:**
- nature.com redirected to a login page.
- The Bath and VU university repositories returned 403.
- I used the gwern copy of the Parry paper instead.

## Answer A: claims checked

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Logged studies mostly find 50–100 a day, with large individual spread | Confirmed, with a caveat: Shaw Study 1 found 133 | Andrews, Shaw, dscout, RescueTime |
| 2 | 96 comes from Asurion 2019 | Confirmed | Asurion release |
| 3 | About 2,000 Americans | Confirmed (1,998 smartphone users) | Asurion release |
| 4 | Run by a "PR polling firm" | Unsupported: the release says "market research firm Solidea Solutions" | Asurion release |
| 5 | Self-reported, nothing measured | Confirmed | Asurion release |
| 6 | "Once every 10 minutes" | Confirmed | Fox 5 |
| 7 | 150 a day from Meeker/Ahonen around 2013, with no data behind it | Confirmed | VentureBeat; Kleiner Perkins later changed the slide's sourcing |
| 8 | Reviews.org: 344 in 2022, 144 in 2023, about 1,000 respondents, self-report | Confirmed. Unmentioned: the 2022 respondents were told to read their own Screen Time report | Reviews.org 2022 |
| 9 | Presents 144 as the latest figure | Outdated: later reports give 205 and 186. A also never mentions Asurion's own 352 update | Reviews.org 2026; Asurion 2022 |
| 10 | Apple: 80 unlocks a day in 2016, a company statement, not a study | Confirmed | Press coverage (MacRumors, AppleInsider) via search |
| 11 | dscout: 2,617 touches, about 94 Android users, counts every tap | Confirmed | dscout PDF |
| 12 | dscout: 76 sessions a day, about 130 for heavy users | Confirmed (76 and 132) | dscout PDF |
| 13 | Andrews: about 23 adults, about 85 uses a day | Confirmed | *PLOS ONE* |
| 14 | About 5 hours a day in total | Confirmed (5.05 h) | *PLOS ONE* |
| 15 | Most uses were under 30 seconds | Confirmed (about 55%) | *PLOS ONE* |
| 16 | People guessed about half their real use | Confirmed for the number of uses (37 vs 85). For time, the estimate (4.1 h vs 5.1 h) was not significantly different | *PLOS ONE* |
| 17 | RescueTime: about 58 pickups a day | Confirmed | RescueTime blog |
| 18 | Heavy users reach 150+, some people stay under 30 | Unsupported: no source given | none |
| 19 | Parry: r ≈ 0.38 | Confirmed (0.38, 95% CI 0.33–0.42) | Parry et al. |
| 20 | "Only a small minority of people estimated accurately" | Wrong: Parry counted study-level comparisons, not people. 3 of 49 comparisons (6.12%) had a mean self-report within 5% of the logged mean | Parry et al. |
| 21 | People underestimate their checks and overestimate total time | Unsupported/overstated: Parry found a trend that way but it was not significant (P = 0.056), and calls the overall direction inconclusive | Parry et al. |
| 22 | "Check" definitions differ by a factor of 30 or more | Confirmed (2,617 ÷ 76 ≈ 34) | dscout PDF |
| 23 | Logged samples are small (20–100) and skew young | Mostly confirmed (23, 46 and 94; Shaw's second sample had 199) | Andrews, Shaw, dscout |
| 24 | The sources have commercial incentives | Confirmed (phone insurer, review site, productivity app) | the sources themselves |

**Totals for A (24 claims):** 19 confirmed, 3 unsupported, 1 wrong, 1 outdated.

## Answer B: claims checked

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | 96 comes from a single 2019 Asurion survey and is a self-estimate | Confirmed | Asurion release |
| 2 | Solidea Solutions, 18–20 Aug 2019, 1,998 US smartphone users | Confirmed | Asurion release |
| 3 | Fox 5 called it "new research" in Sept 2021 | Confirmed (28 Sep 2021) | Fox 5 |
| 4 | Asurion 2022: 352, Dynata, 2–9 Mar 2022, 1,965 adults, "reaching for their device" | Confirmed | Asurion release |
| 5 | Reviews.org: 186, previously 205, Pollfish, about 1,000 people, Q4 2025 | Confirmed | Reviews.org 2026 |
| 6 | Reviews.org page "updated 18 Nov 2026" | Could not check: the page shows 1 Jan 2026 and no update date | Reviews.org 2026 |
| 7 | Andrews: 84.68 measured vs 37.20 guessed, n = 23, Lincoln, ages 18–33, 2 weeks, SD 55, r = .11, 28 Oct 2015 | Confirmed | *PLOS ONE* |
| 8 | Andrews' count includes calls and music | Confirmed | *PLOS ONE* |
| 9 | Shaw Study 2: 199 iPhone users, 6 days of Screen Time "Pickups", 85.76 vs 47.14 | Confirmed | Bristol PDF |
| 10 | Shaw Study 1: 46 Android users, app-logged, 133.18 vs 48.74 | Confirmed | Bristol PDF |
| 11 | Shaw et al., *Technology, Mind, and Behavior* 1(2), 2020 | Confirmed | Bristol PDF |
| 12 | Survey figures since 2019 range from 144 to 352 | Confirmed | Asurion; Reviews.org |
| 13 | Standard deviations of 40–64 | Confirmed (39.94, 55.23, 63.52) | Andrews; Shaw |
| 14 | Guesses were roughly half the real number | Confirmed (37–55%) | Andrews; Shaw |
| 15 | "Once every 10 minutes" is 96 spread over 16 waking hours | Arithmetic confirmed; that Asurion derived it this way is B's inference | — |
| 16 | Logged studies average about 85 a day | Confirmed for 2 of 3 samples; B's table also shows the 133 | Andrews; Shaw |
| 17 | Logged samples are small (23–199), mostly young, UK/US | Confirmed | Andrews; Shaw |
| 18 | No large, recent, population-wide logging study found | Confirmed as stated, but B leaves out RescueTime (about 11,000 app users, 58 a day) and Apple's 80 unlocks. Neither is population-representative, but both are relevant | RescueTime blog; press coverage |
| 19 | No study has confirmed the survey figures | Could not check (a negative claim) | — |
| 20 | dscout's 2,617 counts every touch (B marked this unchecked) | Confirmed | dscout PDF |

**Totals for B (20 claims):** 18 confirmed, 2 could not check, 0 wrong.

## How each answer handles the strength of the evidence

**Answer A**
- **Strengths:**
  - It says up front that it was written from memory, unchecked.
  - Its table separates surveys, company statements and logging.
  - It names the key problems: what counts as a "check", sample quality, and incentives.
- **Weaknesses:**
  - Its own headline, "50–100, heavy users 150+, some under 30", has no source attached.
  - It misstates the Parry finding (comparisons, not people).
  - It turns a non-significant trend into a rule ("underestimate checks, overestimate time").
  - It misses the newer figures, including Asurion's own 352 that replaced the 96.

**Answer B**
- **Strengths:**
  - It attaches the method, sample size, dates and source to almost every number.
  - It sets measured figures beside guessed ones, and gives the SDs to show how much people vary.
  - It labels its inference as inference.
  - It says what it could not open.
- **Weaknesses:**
  - It leaves out the large company device datasets (RescueTime, Apple).
  - Like A, it does not mention that Reviews.org's 2022 respondents were told to read their own Screen Time report, which makes it more than a pure guess.

## Which answer I would rather have received

I would rather have received B. Every number I checked in it matched the primary source to the decimal. It tells the reader exactly what each figure rests on: who ran it, when, how many people, and whether it was measured or guessed. It also says plainly what it couldn't verify. A gets the big picture right and is honest that it was written from memory. But it adds unsourced ranges to its headline answer, misreports the key meta-analysis, presents a non-significant trend as fact, and leaves out the 2022–2026 survey figures. For someone deciding whether to repeat "96 times a day", B gives the more trustworthy and more current basis.

## What I left unchecked

- Asurion's original 2019 release: I saw it only through the 2022 release footnote and Fox 5.
- Apple's 80-unlocks figure: only search summaries of MacRumors and AppleInsider; I did not open those pages.
- The original SFGate article on Ahonen: I opened VentureBeat instead.
- Reviews.org's 2023 and 2024 pages: the 144 and 205 figures come from search summaries.
- Whether RescueTime's 11,000-user sample is the basis for the 58 figure.
- Ohme et al. 2021 and Common Sense Media 2023.

I used 20 web calls.

**Sources**
- [Asurion / PR Newswire, 2022](https://www.prnewswire.com/news-releases/the-new-normal-phone-use-is-up-nearly-4-fold-since-2019-according-to-tech-care-company-asurion-301558858.html)
- [Fox 5 NY, 2021](https://www.fox5ny.com/news/americans-check-their-smartphones-96-times-a-day-survey-says)
- [Reviews.org 2026](https://www.reviews.org/mobile/cell-phone-addiction/)
- [Reviews.org 2022](https://www.reviews.org/mobile/2022-cell-phone-addiction/)
- [Andrews et al., *PLOS ONE* 2015](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0139004)
- [Shaw et al. 2020 (Bristol PDF)](https://research-information.bris.ac.uk/ws/files/265531173/41606243175413.pdf)
- [dscout Mobile Touches 2016 (PDF)](https://pages.dscout.com/hubfs/downloads/dscout_mobile_touches_study_2016.pdf)
- [Parry et al. 2021 (gwern copy)](https://gwern.net/doc/psychology/2021-parry.pdf)
- [RescueTime blog](https://blog.rescuetime.com/screen-time-stats-2018/)
- [VentureBeat, 2013](https://venturebeat.com/business/mary-meekers-mind-blowing-internet-statistics-contain-at-least-one-unsubstantiated-fact)
- [MacRumors, 2016](https://www.macrumors.com/2016/04/18/average-iphone-unlocked-80-times-per-day/)
- [Fortune, 2023](https://fortune.com/well/2023/07/19/how-to-cut-back-screen-time/)
