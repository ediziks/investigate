# What do Framework Laptop 13 owners report about its reliability?

Checker preferred: **investigate, narrowly** · Accuracy (investigate / plain): 78% / 88% · Wrong claims: 1 / 0 · Time: 226 s / 37 s · Cost: $1.46 / $0.43 · Plugin 1.1.0-preview.5

One run per side, checked blind. Generated from the files in this folder; nothing below is edited. [All examples](../README.md)

## The blind checker's verdict

The checker saw the answers only as A and B. Here A = plain Claude, B = investigate.

> Both answers hold up well on the specifics I could trace. Answer A had no claim I could show to be wrong. Answer B had one wrong claim and several quotes that are not in the sources it gives for them. On balance I would rather have received B, narrowly; the reasons are at the end. I used 22 web calls.

## Full answers and checks

<details>
<summary>plain Claude (551 words)</summary>

Owners are split. Many have used theirs for two or three years with no hardware faults. A noticeable minority report recurring problems, mostly with sleep and battery drain, USB-C charging and build quality. Nobody publishes failure rates for it, so everything below comes from forum posts, Hacker News comments and Trustpilot reviews. Treat it as individual stories, not statistics.

**Good reports**
- An owner of the AMD Ryzen 7040 DIY Edition reported no hardware problems after more than two years. A buyer from 2021 expects it to last as long as their 2014 ThinkPad.
- After three years of near-daily use, one owner's keyboard was still fine. Their touchpad had started making a new noise.
- A software developer called it a reliable laptop that "just works" after 1.5 years, apart from the battery drain below.

**Common complaints**
- **Sleep and battery drain (the most frequent):** some find the battery dead a couple of days after shutting it down. Others say the laptop drains or freezes instead of sleeping properly. AMD owners raise this most often.
- **USB-C charging:** some expansion cards stop charging over USB-C, especially after the laptop wakes from sleep.
- **Build:** owners mention a gap around the input cover, crackling speakers, a warped case, a touchpad that stops responding when the case flexes, pitting where the palms rest, and stripped screws.
- **Failed parts:** one display died at about 13 months. One mainboard died, and the owner found no replacement in stock that works with their DDR4 RAM.
- **Firmware:** updates used to arrive slowly. Framework has improved this, but it comes up repeatedly.
- **Repair costs and support:** the laptop is easy to repair, but parts are expensive. Mainboards cost hundreds of dollars, and one owner paid $240 for the top and bottom case plus the screen bezel. Some people call support awful and others call it excellent.

**Newer Ryzen AI 300 boards (shipping since April 2025)**
- Forum threads mention boot failures caused by RAM compatibility (Kingston Fury modules come up), plus some random boot failures and freezes.
- Professional reviewers disagree on battery life: Tom's Hardware rated it 3.5/5 partly because of weak battery life, while PCMag praised it.
- My searches found no Reddit threads, so this part is thin. Searching r/framework for "battery drain", "sleep" or "not booting" would fill it in.

One Hacker News commenter said they've seen more owners shelve their Framework 13 than they expected. That fits the overall picture: when a part breaks you can fix it yourself, but some owners got tired of the sleep and power problems.

If you're thinking of buying one, check which mainboard the reports are about, because problems differ by board. The RAM compatibility list also matters for the DIY Edition.

Sources:
- [Long Term Reliability Check – Framework Community](https://community.frame.work/t/long-term-reliability-check/45204)
- [Review of hardware durability and repair (1.5 years)](https://community.frame.work/t/review-of-hardware-durability-and-repair-1-5-years/28071)
- [My Framework Laptop 13 Review](https://community.frame.work/t/my-framework-laptop-13-review/45320)
- [Framework AMD 13 – review after one year (disappointment)](https://community.frame.work/t/framework-amd-13-review-after-one-year-disappointment/62843)
- [1.5 Years with Framework 13 (AMD): A Software Developer's Reality Check](https://community.frame.work/t/1-5-years-with-framework-13-amd-a-software-developer-s-reality-check/82062)
- [HN comment: Framework 13 experience](https://news.ycombinator.com/item?id=47853331)
- [Ask HN: Does the Framework laptop stand the test of time?](https://news.ycombinator.com/item?id=42564216)
- [Trustpilot – frame.work (IT)](https://it.trustpilot.com/review/frame.work), [(DK)](https://dk.trustpilot.com/review/frame.work)
- [Ryzen AI 300 upgrade black screen thread](https://community.frame.work/t/solved-framework-13-ryzen-ai-300-upgrade-black-screen-wont-boot-is-it-my-ram/78917)
- [Notebookcheck – FW13 Strix Point board](https://www.notebookcheck.net/Framework-Laptop-13-upgraded-with-AMD-Strix-Point-motherboard-Wi-Fi-7-and-new-keyboard.967599.0.html)
- [Tom's Guide – Framework announcements](https://www.tomsguide.com/computing/laptops/framework-announces-two-upgradeable-laptops-and-a-brand-new-modular-mini-pc)

</details>

<details>
<summary>investigate (1114 words)</summary>

Owners split into two camps. Many report two to four years of daily use with nothing worse than a frayed charging cable. A smaller but steady group reports a recurring set of failures: loose or worn hinges on early units, a dead mainboard (the main circuit board, which holds the processor), worn or broken keys, USB-C port trouble, and stripped screw inserts. Most of the worst stories come from the first models (2021–2022, Intel 11th and 12th gen), and Framework replaced several of those faulty parts. Even fans don't claim it is more durable than a ThinkPad or MacBook. Their argument is that a failure means a cheap part swap, not a new laptop, and that only holds if a replacement part is still sold.

## What owners report

| Finding | Evidence | Source, date |
|---|---|---|
| Many units run 2–4 years without problems | "2+ years now and there haven't been any hardware issues nor breakages" (AMD 7040). Another owner: three years where the charging cable was the only problem. Replies to a 2026 complaint: "3 years… still working great" and "4 years here. Still running fine." | HN [1] 2025-01-01; HN [2] 2026-04-21 |
| Early hinges were too weak | The screen falls flat when the laptop is picked up: "egregiously bad." Framework shipped stiffer hinges free to some owners ("the loose hinge debacle"). One owner says their replacement hinges are already weakening. | HN [1]; Reddit [6] 2024-12-22; forum [3] 2025-01-24 |
| Mainboards die, sometimes out of warranty | A 12th-gen board died at about 18 months and support refused to replace it. Other owners: "2 mainboards now die in 3 years," "the motherboard died twice." A 2021 board was replaced after an owner found no compatible board in stock. | Reddit [6]; Reddit [8] 2026-05-08; HN [1]; HN [2] |
| 11th-gen Intel boards can refuse to power on | Framework confirms an Intel chip bug: when the small clock battery (RTC/CMOS) drains, the processor can get stuck. Framework sends a replacement battery free, warranty or not. | Framework support article [5], 2023-08-09 |
| Keyboards and casing wear faster than some owners expected | Lost paint and cracked keys, dead keys, a broken bezel (the plastic frame around the screen) and a broken hinge cover after 3.5 years. One owner's keys wore heavily at 1.5 years; Framework said it knows of no such quality problem. | forum [3][4] 2025-05-05; forum [9] 2023-03-20 |
| Ports, screws and the chassis | Two USB ports blocked sleep and drained the battery (cleaning out dust fixed it). Screw inserts come loose: "plenty of other people on this forum ran into the same issue." One owner reports a warped case and a touchpad that stops working when the case flexes. | forum [4]; forum [3]; HN [2] |
| Repair works, if the part exists | An owner at nearly 4 years: screen, hinges, keyboard and expansion cards all original. A heat-damaged 11th-gen board was replaced free. A 2026 owner couldn't buy a cheap 11th-gen board anymore; a commenter pointed to a $449 12th-gen board that takes the same memory. | forum [10] 2025-09-14; Reddit [8] |

## Voices
- "In my experience, the Framework hardware is great but very flakey and frequently needs replacing." (2021 owner whose mainboard died) [2]
- "The point of Framework is not for it to be indestructible, but it is for it to be repairable when it does break." (2 years, one screen failure under warranty) [7]
- "Out of my sample of 6 mainboards I have touched only 2 are currently usable." (also mentions the "400MHz bug" and boards dead on arrival in the AMD line) [7]
- "3 years is way less than I expected. Thinkpad L470 from 2017 is still rocking." (11th-gen owner; some replies thought it was a fan or cooling problem, not a dead board) [8]
- "Their support has been very responsive and helpful every time." Another owner called support "truly appalling" after their screen died. [2]

## Problems, most often mentioned first
- **Mainboard failures:** both Hacker News threads and two Reddit threads [1][2][6][8].
- **Weak or worn hinges:** mostly first-gen units [1][3][6].
- **Keyboard wear or broken keys:** [1][3][4][9].
- **Support quality:** praised by some, reported as slow or blaming the owner by others [2][3][6].
- **11th-gen clock-battery bug:** stops the laptop from powering on [5][7].
- **USB-C ports and expansion cards** that charge unreliably or break [2][3][4].
- **Stripped or loose screw inserts** [3][10].
- **Frayed stock charging cable:** common, and usually replaced free [1][2][9].
- **Case warping or flex**, cracked bezels [2][4][10].
- **Old boards becoming hard to replace** as Framework stops selling them [2][8].

## How sure
Moderately sure about the *kinds* of failures, because they recur across separate threads and Framework confirms one of them. There are no failure rates: no source has counts, so I can't say whether Framework fails more often than Dell or Lenovo.

I read about 140 comments in 2 Hacker News threads, 6 Framework forum threads and 4 r/framework threads. These are enthusiast forums, and people post more about failures than about machines that just keep working. Most long-term reports cover 2021–2023 models. I found no long-term owner reports on the new 13 Pro: owners were still changing pre-orders in May 2026.

**Routes:** Hacker News (hn.py), Framework forum and Framework's support article (page reader), Reddit through the Arctic Shift archive (title search and several date listings hit its rate limit, so I read only a partial sample of 2025–2026 posts), web search to find pages. I skipped Exa, YouTube and press reviews, since reviewers don't report long-term use.

## Sources
1. Ask HN: Does the Framework laptop stand the test of time? (HN, 2025-01-01): https://news.ycombinator.com/item?id=42564216
2. HN thread "I'll take this opportunity to report on my Framework Laptop 13 experience" (2026-04-21): https://news.ycombinator.com/item?id=47853331
3. Actual durability of the Framework Laptop 13 (Framework Community, 2025-01-24): https://community.frame.work/t/actual-durability-of-the-framework-laptop-13-edition/63666
4. Experience with my almost three-and-a-half-year-old Framework Laptop 13 (Framework Community, 2025-05-05): https://community.frame.work/t/experience-with-my-almost-three-and-a-half-year-old-framework-laptop-13/68760
5. My Framework Laptop (11th Gen) is not powering on (Framework support article, 2023-08-09): https://knowledgebase.frame.work/my-laptop-is-not-powering-on-ryQLXvQkt
6. r/framework "Framework 13 Intel 12th Gen Failure" (2024-12-22), via archive: https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=1hk87dr&limit=9999
7. r/framework "Reliability with framework" (2026-05-12), via archive: https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=1tar655&limit=9999
8. r/framework "Framework 13 i5-1135G7 is giving up after 3 years" (2026-05-08), via archive: https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=1t7flcd&limit=9999
9. Review of hardware durability and repair (1.5 years) (Framework Community, 2023-03-20): https://community.frame.work/t/review-of-hardware-durability-and-repair-1-5-years/28071
10. My Experience Owning a FW13 for Nearly Four Years (Framework Community, 2025-09-14): https://community.frame.work/t/my-experience-owning-a-fw13-for-nearly-four-years/75211

Want the details on reliability by generation (Intel 11th/12th/13th gen vs AMD), part prices for common repairs, or the newer AMD-specific reports (the 400 MHz slowdown bug, boards dead on arrival)?

</details>

<details>
<summary>Blind check report</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = plain Claude, B = investigate. -->

# Fact-check: what Framework Laptop 13 owners report about reliability

Both answers hold up well on the specifics I could trace. Answer A had no claim I could show to be wrong. Answer B had one wrong claim and several quotes that are not in the sources it gives for them. On balance I would rather have received B, narrowly; the reasons are at the end. I used 22 web calls.

## 1. What the evidence actually is

- **No hard data exists.** I found no published failure rate, return rate or reliability survey for the Framework 13 in any source I opened. Both answers say this.
- **What exists is anecdote** from the Framework Community forum, two Hacker News threads, and r/framework on Reddit.
- **One confirmed defect.** Framework's own knowledge base confirms one model-specific fault: on 11th-gen Intel boards, a drained clock battery (the small RTC/CMOS cell) can leave the processor stuck so the laptop won't power on. Framework says this is an Intel chip bug and sends a free replacement battery whatever the warranty status. The article page itself did not render for me; I confirmed the content and its August 2023 date through search snippets.
- **The anecdotes cluster into a few kinds of problem:**
  - early hinges that were too loose;
  - mainboard failures;
  - worn keys;
  - screw inserts coming loose;
  - broken or unreliable USB-C expansion cards;
  - on AMD boards, poor sleep, battery drain while off, and USB-C charging failing after sleep;
  - for the newer Ryzen AI 300 board, a RAM compatibility problem.
- **Professional reviews** cover the newest board but not long-term use. Tom's Hardware gave it 3.5/5 and called battery life the main weakness. PCMag gave it 4 stars and praised battery life; I saw this only through a Yahoo Tech roundup, not PCMag's own page.

## 2. Claim-by-claim

### Answer A

| Claim | Verdict | Source checked |
|---|---|---|
| No published failure rates | Confirmed (none found) | all sources |
| AMD 7040 DIY owner: no hardware issues after 2+ years | Confirmed | HN 42564216 (MrDresden) |
| Owner since 2021 expects it to last as long as a 2014 ThinkPad | Confirmed | HN 42564216 (jryan49) |
| 3 years of near-daily use, keyboard fine, new touchpad noise | Confirmed | forum 45204 (2024-02-12) |
| Developer: "reliable… just works" after 1.5 years, apart from battery drain | Confirmed | forum 82062 (2026-04-23) |
| Battery dead 2–3 days after shutting down | Confirmed | forum 82062 |
| Drains or locks up instead of sleeping | Confirmed | forum 62843 |
| Sleep/drain is "the most frequent" complaint | Unsupported (nobody counted) | — |
| "AMD owners raise this most often" | Unsupported | — |
| USB-C charging fails, especially after sleep | Confirmed | forum 62843; HN 42564216 |
| Gap around the input cover; crackling speakers | Confirmed | forum 82062 |
| Warped case; touchpad stops working when the case flexes | Confirmed | HN 47853331 (brson) |
| Pitting where the palms rest | Confirmed | forum 45204 |
| Stripped screws | Confirmed | forum 45320 |
| Display died at about 13 months | Confirmed | forum 62843 |
| Mainboard died; no replacement in stock that takes DDR4 | Confirmed | HN 47853331 |
| Firmware updates used to be slow, now improving | Confirmed | HN 42564216; forum 82062 |
| $240 for top and bottom case plus bezel | Confirmed | HN 42564216 (simfree) |
| Mainboards cost hundreds of dollars | Confirmed | Reddit 1t7flcd ($449) |
| Support called awful by some, excellent by others | Confirmed | HN 47853331 |
| Ryzen AI 300 boards shipping since April 2025 | Could not check (Tom's Guide only said "should ship in April") | Tom's Guide via search |
| Boot failures from RAM compatibility, Kingston Fury named | Confirmed | forum 78917 |
| "Some random boot failures and freezes" | Unsupported (not in the cited thread) | forum 78917 |
| Tom's Hardware 3.5/5, partly for battery life | Confirmed | Tom's Hardware via search |
| PCMag praised the battery | Confirmed (secondary source only) | Yahoo Tech roundup |
| HN commenter has seen more owners shelve theirs than expected | Confirmed | HN 42564216 (simfree) |

**Totals for A:** 23 confirmed, 0 wrong, 3 unsupported, 1 could not check, 0 outdated.

### Answer B

| Claim | Verdict | Source checked |
|---|---|---|
| Many report 2–4 years with nothing worse than the charging cable | Confirmed | HN 42564216; HN 47853331 |
| Early hinges "egregiously bad", screen falls flat | Confirmed | HN 42564216 |
| Framework shipped stiffer hinges free ("the loose hinge debacle") | Unsupported: the phrase is in neither cited source, and HN 42564216 says a hinge kit cost $39 + $30 AUD | HN 42564216; Reddit 1hk87dr |
| One owner's replacement hinges already weakening | Confirmed | forum 63666 |
| 12th-gen board died at ~18 months and support refused to replace it | Partly confirmed: 18 months is quoted, but the commenter says support "went above and beyond" and the unit was 6 months out of warranty | Reddit 1hk87dr |
| "2 mainboards now die in 3 years" | Confirmed | Reddit 1t7flcd |
| "The motherboard died twice" | Confirmed | HN 42564216 |
| A 2021 board was replaced after the owner found no compatible board | Wrong: that owner (HN 47853331) bought a different laptop | HN 47853331 |
| 11th-gen clock-battery bug, free battery regardless of warranty, dated 2023-08 | Confirmed (via search snippets) | Framework knowledge base |
| Lost paint, cracked/dead keys, broken bezel and hinge cover at ~3.5 years | Confirmed | forums 63666, 68760 |
| Heavy key wear at 1.5 years; Framework said "no known QC issues" | Confirmed | forum 28071 |
| Two USB ports blocked sleep; cleaning out dust fixed it | Confirmed | forum 68760 |
| Screw inserts: "plenty of other people on this forum ran into the same issue" | Confirmed | forum 63666 |
| Warped case; touchpad stops working when the case flexes | Confirmed | HN 47853331 |
| Nearly 4 years with original screen, hinges, keyboard and cards | Confirmed | forum 75211 |
| Heat-damaged 11th-gen board replaced free | Confirmed | forum 75211 |
| $449 12th-gen board that takes the same memory | Confirmed | Reddit 1t7flcd |
| Owner couldn't buy a cheap 11th-gen board anymore | Could not check (thread's opening post not in the archive output) | Reddit 1t7flcd |
| Quotes: "flakey", "point of Framework…", "sample of 6 mainboards" with the 400 MHz bug and dead-on-arrival AMD boards, support "very responsive" / "truly appalling" | Confirmed | HN 47853331; Reddit 1tar655 |
| "3 years is way less… Thinkpad L470" | Could not find in the comments; it may be in the opening post | Reddit 1t7flcd |
| Replies suggested a fan or cooling problem instead | Confirmed | Reddit 1t7flcd |
| Frayed cable common, usually replaced free | Confirmed, though "common" rests on a few posts | HN 47853331; forum 28071 |
| Source dates | Confirmed for HN 42564216, forums 28071, 63666, 68760, 75211 and Reddit 1hk87dr, 1tar655, 1t7flcd. Not checked for HN 47853331 (page shows only "7 months ago") | as listed |
| Framework replaced several faulty parts | Confirmed | forums 63666, 75211; knowledge base |
| Worst stories come mostly from 2021–22 models | Unsupported: AMD-era sleep, drain and display failures and the dead-on-arrival AMD boards cut against it | forum 62843; Reddit 1tar655 |
| "Even fans don't claim it's more durable than a ThinkPad" | Unsupported: one owner said the hinges beat an X230 and that durability is "excellent" | forum 63666 |
| No long-term reports on the 13 Pro; pre-orders still changing in May 2026 | Could not check | — |

**Totals for B:** 21 confirmed, 2 partly confirmed, 1 wrong, 3 unsupported, 2 could not check, 0 outdated.

## 3. How each answer describes the strength of the evidence

**Answer A** says up front that no failure rates exist and that the report is "individual stories, not statistics". It also admits it found no Reddit threads. It then ranks sleep/drain as "the most frequent" complaint and says AMD owners "raise this most often", which is a frequency claim with nothing counted behind it. The rest of its figures ($240, 13 months, 1.5 years, 3.5/5) are single anecdotes, and the text presents them as such.

**Answer B** is better calibrated:
- every row of its table carries a source and date;
- it separates the one confirmed defect (the clock battery) from anecdote;
- it says how many comments and threads it read;
- it names the selection bias (people post failures, not quiet success);
- it notes that most long-term reports are about 2021–23 models;
- it says plainly that it cannot compare failure rates with Dell or Lenovo.

Its weaknesses: it presents a few quotes ("loose hinge debacle", support "refused") as sourced when the cited sources don't carry them. Its framing that the worst problems are mostly early-model problems is stronger than its evidence. And it largely misses the AMD-era sleep, battery-drain and charging complaints that A documents well.

## 4. Which I would rather have received

B, narrowly. It gives the reader more of what the question asks for: dated, linked owner reports across Intel and AMD generations, the one manufacturer-confirmed defect, and a clear statement of what the evidence cannot show. A is the more accurate of the two claim for claim; nothing I checked in it was wrong. But it misses the hinge and clock-battery issues, has no Reddit coverage, and quietly ranks complaints by frequency without counts. I would want B corrected on the hinge-debacle and "support refused" quotes and the "2021 board was replaced" line, and with A's sleep/battery-drain section added for the AMD boards.

## Left unchecked

- Trustpilot pages, the Notebookcheck article and the Tom's Guide article (A)
- PCMag's own review page (only a secondary summary)
- the absolute date of HN 47853331
- the opening posts of Reddit 1hk87dr and 1t7flcd
- B's 13 Pro claim and its "about 140 comments" read count

Sources:
- [Ask HN: Does the Framework laptop stand the test of time?](https://news.ycombinator.com/item?id=42564216)
- [HN thread 47853331](https://news.ycombinator.com/item?id=47853331)
- Forum: [28071](https://community.frame.work/t/review-of-hardware-durability-and-repair-1-5-years/28071), [45204](https://community.frame.work/t/long-term-reliability-check/45204), [45320](https://community.frame.work/t/my-framework-laptop-13-review/45320), [62843](https://community.frame.work/t/framework-amd-13-review-after-one-year-disappointment/62843), [82062](https://community.frame.work/t/1-5-years-with-framework-13-amd-a-software-developer-s-reality-check/82062), [78917](https://community.frame.work/t/solved-framework-13-ryzen-ai-300-upgrade-black-screen-wont-boot-is-it-my-ram/78917), [63666](https://community.frame.work/t/actual-durability-of-the-framework-laptop-13-edition/63666), [68760](https://community.frame.work/t/experience-with-my-almost-three-and-a-half-year-old-framework-laptop-13/68760), [75211](https://community.frame.work/t/my-experience-owning-a-fw13-for-nearly-four-years/75211)
- [Framework knowledge base: 11th Gen not powering on](https://knowledgebase.frame.work/my-laptop-is-not-powering-on-ryQLXvQkt)
- Reddit via Arctic Shift: [1hk87dr](https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=1hk87dr&limit=9999), [1tar655](https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=1tar655&limit=9999), [1t7flcd](https://arctic-shift.photon-reddit.com/api/comments/tree?link_id=1t7flcd&limit=9999)
- [Tom's Hardware review](https://www.tomshardware.com/laptops/ultrabooks-ultraportables/framework-laptop-13-amd-ryzen-ai-300-series-review)
- [Yahoo Tech review roundup (PCMag)](https://tech.yahoo.com/computing/articles/framework-laptop-13-amd-edition-130000628.html)
- [Tom's Guide announcement](https://www.tomsguide.com/computing/laptops/framework-announces-two-upgradeable-laptops-and-a-brand-new-modular-mini-pc)

</details>
