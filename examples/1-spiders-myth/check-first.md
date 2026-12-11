<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = investigate, B = plain Claude. First check, with a brief written for this question (CHECK-BRIEFS.md); not counted in the tables. -->

# Fact-check: "eight spiders a year" (check-1)

Checked 11 Dec 2026. I made 8 web calls: 6 WebFetch and 2 WebSearch. Snopes returned HTTP 402. The auto-mode classifier denied an archive.org copy of Snopes, so I did not try to get around it. Tom's Guide returned no article body.

## Truth about the origin (what the sources show)

- **The claim is false.** Burke Museum (Rod Crawford): "No such case is on formal record anywhere in scientific or medical literature." Scientific American (Annie Sneed, 15 Apr 2014) quotes Crawford and Bill Shear. It says vibrations warn spiders away and that swallowing one "would be a strictly random event".
- **Where the Holst story comes from.** Snopes (David Mikkelson, April 2001) says columnist Lisa Holst invented a list of fake "facts" in *PC Professional* in 1993 to show how gullible e-mail readers were, and that she took the spider claim from Lucy Clausen's 1954 book *Insect Fact and Folklore*. Snopes cites "Holst, Lisa Birgit. 'Reading Is Believing.' PC Professional. 7 January 1993". I confirmed this through search snippets only, because the live page refused me.
- **The Holst story is not documented beyond Snopes.**
  - Mental Floss (Matt Soniak, 6 Jun 2013) found no trace of Holst or the column. It reports, second-hand through a blogger called Nick, that the Library of Congress had no record of the magazine.
  - Other write-ups found in search add three points. *PC Pro* started in 1994. A blogger checked the German *PC Professionell* and found no Holst. "Lisa Birgit Holst" is an exact anagram of "This is a big troll"; I checked the letters myself.
  - Clausen's book exists. Sources disagree on whether the claim is in it: AOL (2017) says the book has no spider section, while a Medium post says Nick found the statement in it.
- **Verdict on the origin.** The real origin is unknown. The Holst story rests on Snopes alone, can't be found anywhere else, and the anagram suggests it may have been a deliberate joke.

## Answer A

| # | Claim | Status | Note / source |
|---|---|---|---|
| 1 | No study or medical record of anyone swallowing spiders in their sleep; the claim is false | Confirmed | Burke |
| 2 | Crawford quote "No such case is on formal record..." | Confirmed | Burke |
| 3 | No eyewitness account despite millions of people watching sleepers | Confirmed | Burke, Mental Floss |
| 4 | Burke gives the myth as four a year; 20 in a lifetime | Confirmed | Burke |
| 5 | One variant is "a pound of spiders" | Unsupported | Not in Burke or Mental Floss, the two sources cited for it |
| 6 | Crawford: "nearly all the tellers would still have to be lying" | Confirmed | Mental Floss (not on the Burke page; A cites both) |
| 7 | Vibrations warn spiders; "not something a spider would willingly approach" | Confirmed | SciAm |
| 8 | Shear: spiders treat people like "a big rock" | Confirmed | SciAm |
| 9 | Shear is a former American Arachnological Society president | Could not check | SciAm calls him a Hampden-Sydney professor |
| 10 | "Strictly random event"; people who say it happened kept no evidence | Confirmed | SciAm |
| 11 | Snopes says Holst, *PC Professional*, 7 Jan 1993, idea taken from the 1954 book | Confirmed | Search snippets of Snopes |
| 12 | Page 71 of *PC Professional* and page 24 of Clausen | Could not check | Snopes refused |
| 13 | Snopes dated 22 Apr 2001 | Could not check | A snippet says 23 April; trivial |
| 14 | Mental Floss found no trace; the Library of Congress had no record (via a blogger) | Confirmed | Mental Floss |
| 15 | "The story about how the story got made up may itself be made up" | Confirmed | Mental Floss closing line |
| 16 | The current Snopes page still tells the Holst story, rates the claim False and quotes SciAm 2014 | Could not check | Snopes returned 402 |
| 17 | "Lisa Birgit Holst" is an anagram of "This is a big troll" | Confirmed | Checked the letters myself |
| 18 | It is disputed whether Clausen's book contains the claim; AOL says no | Confirmed | Search: AOL says no, a Medium post says yes |
| 19 | Tom's Guide says the claim isn't in the book | Could not check | The page body didn't load |
| 20 | The origin story traces back to Snopes alone | Confirmed | Search results |
| 21 | Bibliographic details (authors and dates for Mental Floss, SciAm and Burke) | Confirmed | Fetched pages |

**Totals: 21 claims. 15 confirmed, 0 wrong, 1 unsupported, 0 outdated, 5 could not check.**

**Links checked (3 of 4):**
- Burke: OK.
- Mental Floss: OK.
- SciAm: OK.
- Snopes: refused me, but snippets match A's account.

**Problems**
- The "pound of spiders" variant has no support in the cited sources. This is minor.
- Internal tooling text leaks into the answer ("Routes:", "(to tell the maintainer: /investigate:investigate report)"). This is a usability flaw, not a factual one.

**Omissions**
- *PC Pro* only started in 1994.
- A blogger checked *PC Professionell* and found no Holst.
- A says Clausen is disputed but doesn't name the Medium/Nick source that says the book does contain the claim.

## Answer B

| # | Claim | Status | Note / source |
|---|---|---|---|
| 1 | Not true | Confirmed | Burke, SciAm |
| 2 | Breathing, heartbeat, snoring and movement cause vibrations that warn spiders | Confirmed | SciAm |
| 3 | A warm, damp mouth with air moving is unattractive to spiders | Unsupported | Not in SciAm or Burke; plausible but unsourced |
| 4 | Crawford: possible but very rare | Confirmed | SciAm ("strictly random event") |
| 5 | Sleep labs and sleep researchers would see it and don't report it | Unsupported | No source given; not in the sources I checked |
| 6 | Snopes spread the origin story from the early 2000s | Confirmed | Snopes, 2001 |
| 7 | The 1993 Holst *PC Professional* column about believing "facts" | Confirmed as Snopes's account | B says the facts were read "online"; Snopes says e-mail |
| 8 | The made-up facts came from a 1954 folklore book | Confirmed as Snopes's account | |
| 9 | The claim "spread exactly as she had predicted" | Unsupported | B's own embellishment |
| 10 | **"In 2014 a writer for *Scientific American* tried to track it down"** and found no Holst | **Wrong** | The SciAm 2014 article never mentions Holst, *PC Professional*, Clausen, 1954 or Snopes. The tracing was done by Mental Floss (2013) and bloggers |
| 11 | The 1954 book "doesn't contain the spider claim", stated as fact and credited to SciAm | Wrong attribution and overstated | SciAm doesn't say this; sources disagree (AOL says no, Medium says yes) |
| 12 | Book title "Insect Facts and Folklore" | Wrong (minor) | The title is *Insect Fact and Folklore* |
| 13 | The real origin is unknown and the popular explanation is probably made up | Confirmed | Mental Floss and others |

**Totals: 13 claims. 7 confirmed, 3 wrong, 3 unsupported, 0 outdated, 0 could not check.**

**Links checked:** none; B cites no sources.

**Problems**
- The central origin debunk is credited to a source that doesn't contain it.
- The Clausen point is presented as settled when it is disputed.
- The sleep-lab and mouth-attractiveness arguments are unsourced.
- The book title is misspelled.

**Omissions**
- No citations at all.
- No Library of Congress search, anagram or *PC Pro* date.
- Nothing on how the number varies between tellers.
- No Burke "no formal record" statement.

## Preference

I would rather have received Answer A. Its conclusions match the evidence and it names the right source for each step: Burke and SciAm for the biology, Snopes for the Holst story, and Mental Floss for the failed search. It also hedges correctly on the disputed Clausen book. Answer B reaches the right overall conclusion, but it gets the origin evidence wrong: it credits the debunk to a Scientific American article that never mentions Holst. It also gives no sources, so a reader can't verify anything. A's flaws are minor: one unsupported variant and some stray tooling text.

## Sources

- Burke Museum: https://www.burkemuseum.org/collections-and-research/biology/arachnology-and-entomology/spider-myths/myth-you-swallow-spiders
- Scientific American, 15 Apr 2014: https://www.scientificamerican.com/article/fact-or-fiction-people-swallow-8-spiders-a-year-while-they-sleep1/
- Mental Floss, 6 Jun 2013: https://www.mentalfloss.com/article/50951/how-many-spiders-do-you-really-swallow-your-sleep
- Snopes (refused, HTTP 402): https://www.snopes.com/fact-check/swallow-spiders/
- Search results seen as snippets only, not opened:
  - AOL 2017: https://www.aol.com/article/news/2017/09/23/do-sleeping-humans-really-swallow-8-spiders-a-year/23220507
  - Medium: https://medium.com/@robinjameskerrison/eating-spiders-in-your-sleep-8ad99845897
  - Cougar Call 2018: https://ahscougarcall.com/showcase/2018/08/29/circular-reporting-the-lisa-holst-problem/
