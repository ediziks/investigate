# People often say we check our phones 96 times a day. How often do people really check their phones, and how reliable are the numbers that get quoted?

Checker preferred: **investigate** · Accuracy (investigate / plain): 100% / 79% · Wrong claims: 0 / 1 · Time: 123 s / 29 s · Cost: $1.31 / $0.22 · Plugin 1.1.0-preview.5

One run per side, checked blind. Generated from the files in this folder; nothing below is edited. [All examples](../README.md)

## The blind checker's verdict

The checker saw the answers only as A and B. Here A = plain Claude, B = investigate.

> I would rather have received B. Every number I checked in it matched the primary source to the decimal. It tells the reader exactly what each figure rests on: who ran it, when, how many people, and whether it was measured or guessed. It also says plainly what it couldn't verify. A gets the big picture right and is honest that it was written from memory. But it adds unsourced ranges to its headline answer, misreports the key meta-analysis, presents a non-significant trend as fact, and leaves out the 2022–2026 survey figures. For someone deciding whether to repeat "96 times a day", B gives the more trustworthy and more current basis.

## Full answers and checks

<details>
<summary>plain Claude (624 words)</summary>

**Short answer:** Studies that log phone use directly mostly find that people pick up or unlock their phones about **50 to 100 times a day**, and individuals vary hugely. So the 96 figure is in a plausible range, but the survey it comes from isn't good evidence for it. The more striking numbers you see quoted, like 150, 344 or 2,600, come from weak sources or count something different.

I wrote this from memory and didn't search the web this time. The studies and the main figures are ones I'm confident about, but check the exact numbers against the original papers before you quote them.

## Where the popular numbers come from

| Figure | Source | What it really is |
|---|---|---|
| **96/day** ("once every 10 minutes") | Asurion, 2019 | A marketing survey of about 2,000 Americans run by a PR polling firm. People guessed how often they check; nothing was measured. |
| **150/day** | Mary Meeker / Tomi Ahonen, around 2013 | An industry estimate from a slide deck, often repeated with no clear underlying data. |
| **344/day**, later **144/day** | Reviews.org, 2022 and 2023 | Self-report surveys of about 1,000 people. The number swinging that much from one year to the next tells you how noisy these surveys are. |
| **80 unlocks/day** | Apple, 2016 | Device data from Apple's own users. It's real logging, but it comes from a company statement and was never published as a study. |
| **2,617 touches/day** | dscout, 2016 | Logged on about 94 Android users. It counts every tap and swipe, not checks. The same data showed about **76 sessions a day** (around 130 for heavy users). |

## What measured studies find

- **Andrews et al., 2015 (PLOS ONE):** an app logged use for about 23 adults. They averaged about **85 uses a day**, roughly 5 hours in total. Most uses were under 30 seconds. Participants guessed about **half** of their real usage.
- **RescueTime, 2019 (user data):** about **58 pickups a day** on average.
- **Logging studies generally:** daily checks or sessions cluster around 50 to 100. Heavy users reach 150 or more, and some people stay under 30.

## Why the quoted numbers are shaky

1. **Self-report is unreliable.** A 2021 meta-analysis in *Nature Human Behaviour* (Parry et al.) found that self-reported and logged media use correlate only moderately, at about r ≈ 0.38. Only a small minority of people estimated accurately. People tend to underestimate short, habitual checks and overestimate total time.
2. **"Check" isn't defined.** Unlocks, screen-on events, pickups, sessions and touches can differ by a factor of 30 or more. A glance at a notification on the lock screen counts as a check in some studies and not in others.
3. **The samples are odd.** The surveys are commercial online panels. The logging studies are small, often 20 to 100 people, and skew toward young people, students or volunteers who agreed to install tracking apps.
4. **Habits change.** A 2013 or 2016 figure may not describe today. Smartwatches, lock-screen widgets and notification summaries change what counts as checking the phone.
5. **The sources have incentives.** The most quoted figures come from phone-insurance, review-site and productivity-app companies, and headline-friendly numbers serve their marketing.

## Bottom line

A fair statement is: "Logging studies typically find people pick up their phones somewhere between 50 and 100 times a day, with large individual differences, and people are poor at estimating their own usage." When you see a precise figure like 96 or 344, ask whether it was measured or surveyed, and what counted as a check.

If you want to cite any of this, I can look up the original papers and confirm the exact numbers.

</details>

<details>
<summary>investigate (821 words)</summary>

# How often do people really check their phones? The "96 times a day" figure is misleading

The "96 a day" figure comes from a single 2019 Asurion survey that asked people to guess how often they check their phones. It is a self-estimate, not a measurement. Asurion's own 2022 survey put the number at 352, and Reviews.org's 2026 survey says 186 [1][2][3]. Studies that logged phones directly found about 85 pickups a day on average, with very large differences between people [4][5].

## The numbers

| Figure | What it actually is | Source, date |
|---|---|---|
| 96 a day | Asurion survey run by Solidea Solutions, Aug 18–20, 2019, 1,998 US smartphone users, self-reported | Asurion release, footnote 2 [1]; repeated by Fox 5 as "new research" in Sept 2021 [2] |
| 352 a day | Asurion survey run by Dynata, Mar 2–9, 2022, 1,965 US adults; the release calls it "reaching for their device" | Asurion release, 1 Jun 2022 [1] |
| 186 a day (205 in the previous report) | Reviews.org online Pollfish survey, about 1,000 US adults, Q4 2025, self-reported | Reviews.org, updated 18 Nov 2026 [3] |
| 84.68 a day measured; 37.20 guessed | An app logged 23 young Android users (University of Lincoln, ages 18–33) for 2 weeks. The spread was wide (SD 55). Guesses did not correlate with actual use (r = .11) | Andrews et al., *PLOS ONE*, 28 Oct 2015 [4] |
| 85.76 pickups a day measured; 47.14 guessed | 199 iPhone users copied 6 days of Apple Screen Time "Pickups" | Shaw et al., *Technology, Mind, and Behavior*, 2020, Study 2 [5] |
| 133.18 a day measured; 48.74 guessed | 46 Android users, logged by an app | Same paper, Study 1 [5] |

## Checks

- **Is it the latest figure?** No. The 96 is from August 2019. The same company replaced it in 2022 with 352, and that is also only a self-estimate. Survey figures since then have moved between 144 and 352, which tells you more about how the question was asked than about real behaviour.
- **Are the numbers measuring the same thing?** No. They count different things:
  - survey "checks" or "reaches for the device"
  - screen-on events, where calls and music count too [4]
  - Apple's "Pickups"
  - dscout's 2016 "2,617 touches a day", which counts every tap and is a different metric altogether. I couldn't open the dscout page, so that figure is unchecked.

  Averages also hide a lot. In the logged studies the standard deviation is 40–64 around a mean of 85–133, so many people pick up their phone far less often than "average", and some far more.
- **Where does the 96 come from?** An online survey paid for by a phone-care company, published as a press release. News sites copied it, and Fox 5 still called it "new research" two years later [2]. "Once every 10 minutes" is just 96 spread over 16 waking hours.
- **Has it been checked independently?** No study has confirmed the survey figures. The logged studies are independent and land around 85 a day on average, close to 96 by coincidence. When those same studies asked people to guess, the guesses were roughly half the real number [4][5]. So people are bad at estimating how often they check. My inference: survey numbers like 96, 186 or 352 can be too low or too high depending on the wording, and shouldn't be treated as measurements.

**How sure:** Fairly sure about where the 96 comes from and how weak it is. Less sure about a "true" average. The logged samples are small (23 to 199 people) and mostly young or UK/US. I found no large, recent study that logged phones directly and reports a population-wide average. A 2021 iOS Screen Time study (Ohme et al.) and the dscout touch study are not checked.

**Routes:** WebSearch and the page reader used. Not checked: dscout blog (network error, then 404), SAGE journal page for Ohme et al. (bot check). The Common Sense Media 2023 teen report page didn't contain the figures, so I didn't use it. Exa and community routes were skipped because this is a fact check about data.

**Sources**
1. Asurion / PR Newswire, "The New Normal: Phone Use is Up Nearly 4-Fold Since 2019", 1 Jun 2022: https://www.prnewswire.com/news-releases/the-new-normal-phone-use-is-up-nearly-4-fold-since-2019-according-to-tech-care-company-asurion-301558858.html
2. Fox 5 NY, "Americans check their smartphones 96 times a day, survey says", 28 Sep 2021: https://www.fox5ny.com/news/americans-check-their-smartphones-96-times-a-day-survey-says
3. Reviews.org, "Cell Phone Usage Stats 2026", published 1 Jan 2026, updated 18 Nov 2026: https://www.reviews.org/mobile/cell-phone-addiction/
4. Andrews, Ellis, Shaw, Piwek, "Beyond Self-Report", *PLOS ONE*, 28 Oct 2015: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0139004
5. Shaw et al., "Quantifying smartphone 'use'", *Technology, Mind, and Behavior* 1(2), 2020 (Bristol repository PDF): https://research-information.bris.ac.uk/ws/files/265531173/41606243175413.pdf

Want the details on teen data (Common Sense Media, 2023), the dscout "2,617 touches" study, or how to read your own count in Screen Time or Digital Wellbeing?

</details>

<details>
<summary>Blind check report</summary>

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

</details>
