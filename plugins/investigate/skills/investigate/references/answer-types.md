# Answer types

Pick the one recipe that fits and produce its parts in this order. Mark citations in the text as [1], [2], ... and put the full links only in the Sources list, so the text stays easy to scan. Define each technical term the first time you use it, in a few plain words.

Length follows the reader's situation: a fact check is short, an explainer is longer, and a reader with a meeting soon gets a Brief. Put the answer first and the details last, so the reader can stop early. Say each fact once: a finding in the table is not repeated in the quotes or the problems. What this reader doesn't need (history, settings, edge cases, extra breakdowns, more quotes) goes into the closing offer by name, so the user can ask for it.

**Brief** (time pressure): the same parts, each cut to what the reader needs for the decision. Every part the user named stays: if they asked for real experiences, Voices keeps a few short quotes from each side; if they asked for problems, list each distinct problem in one line. Give the findings the bottom line rests on as one-line bullets with their sources instead of a table. How sure takes one sentence. The closing offer names what you left out.

The Sources list is always the last block before the closing offer, so the reader can stop before it. In the terminal, keep it compact: one short line per source. When the answer is saved to a Markdown or HTML file (Deep reports, or when the user asks for a file), wrap the list so it opens only on demand: `<details><summary>Sources</summary>` ... `</details>`, with the summary label in the answer's language ("Kaynaklar" in Turkish).

When you count things in a sample, name the slice: "9 of the 15 top comments I read", not "most people".

## Report: "research X", "what do people say about X", "what's the state of X"

1. **Bottom line**, before any heading: the answer in two or three sentences. For "should I" questions, add one line "Yes if ..." and one line "No if ...".
2. **What the evidence says**: a table with columns Finding | Evidence (one line) | Source, date. One row per finding the bottom line rests on.
3. **Voices** (community topics only): a few short quotes from first-hand, checkable accounts, from more than one side. Give each quote the context it needs (a hypothetical, a reply to someone, sarcasm). Skip low-signal replies.
4. **Problems or risks**: every distinct problem you found, one line each, the most common first, with where it was reported.
5. **How sure**, in a sentence or two: confidence, which slice you read, which way the sample leans, and any source not checked. Then a **Routes** line: routes used, routes that failed (with the reason), routes skipped.
6. **Sources**: the ones you cited, one line each: title, site, date, exact link.
7. **Closing offer**: one line that names what you left out.

## Fact check: "is it true that...", "check this number"

1. **Verdict**: True, Mostly true, Misleading, False, or Can't verify. In the same sentence give the actual figure and its as-of date.
2. **The numbers**: only the rows needed to show the figure, what it is compared with, the change, and the source of each.
3. **Checks**, one line each, all four required:
   - Latest: is this the most recent period, and when is the next one due?
   - Like for like: same definition, same basis, no restatement that moves the comparison?
   - Origin: where the claimed number most likely came from, if it differs from the real one.
   - Independence: is there confirmation that did not come from the subject itself? If not, say the figure is self-reported.
4. **How sure**: one sentence, then the **Routes** line as in Report.
5. **Sources**: primary first, each with its date and exact link.

Extra breakdowns go only in a follow-up the user asks for.

## Comparison: "X vs Y", "which should I use", "is switching worth it"

1. **Bottom line**: "Pick X if .... Pick Y if ...." in a few sentences.
2. **Table**: one column per option, one row per criterion that matters to this user. Each cell is a short fact with its source. Mark the better cell in each row.
3. **What people report**: first-hand experiences on each side, as in Report's Voices.
4. **Cost of switching and risks**: one line each.
5. **How sure**, **Sources**, and **Closing offer**, as in Report.

## Explainer: "explain X", "how does X work", "I want to understand"

| Part | What it is |
|---|---|
| 1. **Short answer** | before any heading: a few plain sentences that answer each question the user asked. If a premise is only partly true, say so first |
| 2. **How it works** | the idea in a sentence or two that a non-expert could repeat back, then one picture: an ASCII diagram, small enough to fit on one screen, of the parts and what moves between them. Add an everyday analogy only if it makes the picture easier, and say where it stops working |
| 3. **Your questions, answered** | one short plain section per question, in the user's order, that builds on the picture instead of repeating it. Where numbers make the point, use a small worked example with round numbers, labeled as illustrative. If the sources don't settle a question, say so plainly and give the possibilities; never present a guess as the answer |
| 4. **What to do** (only when the answer implies an action) | the steps or settings that help this user, one line each |
| 5. **Common mistakes** | the misunderstandings people actually have, one line each |
| 6. **How sure** and **Sources** | as in Report |

A non-expert should be able to read the whole answer in one sitting without skimming. Settings, edge cases, and version notes go into the closing offer.

Last line: "Want the details on <what you left out>, or this as a drawn page?"
