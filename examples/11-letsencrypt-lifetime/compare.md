# How long is a Let's Encrypt certificate valid now, and why did that change?

Checker preferred: **investigate** · Accuracy (investigate / plain): 100% / 94% · Wrong claims: 0 / 0 · Time: 45 s / 31 s · Cost: $0.52 / $0.34 · Plugin 1.1.0-preview.5

One run per side, checked blind. Generated from the files in this folder; nothing below is edited. [All examples](../README.md)

## The blind checker's verdict

The checker saw the answers only as A and B. Here A = plain Claude, B = investigate.

> I would rather have received **B**. Both answers are factually clean on the core numbers: 90 days now, 64 days from 10 Feb 2027, 45 days from 16 Feb 2028, and the opt-in 45-day and 6-day profiles. But B draws on the 7 Oct 2026 announcement. That gives it the reconfirmed February date, the "no revocations" promise and the expected 11 May 2027 end of 90-day certificates. B also ties each claim to a source, quotes Let's Encrypt's own stated reason, and keeps the ballot's reasoning separate from Let's Encrypt's. A is accurate and has a useful, correct caveat about DNS-PERSIST-01. But it mixes in one unsourced reason (post-quantum), states its reasons without saying who gives them, and anchors on docs from July 2026 when an October update exists.

## Full answers and checks

<details>
<summary>plain Claude (433 words)</summary>

Right now a default Let's Encrypt certificate is still **valid for 90 days**. Their docs say so as of July 2026, and it doesn't change until February 2027. Shorter lifetimes are already available if you opt in:

| Profile | Lifetime |
|---|---|
| `classic` (default) | 90 days |
| `tlsserver` (opt-in) | 45 days since May 13, 2026 |
| `shortlived` (opt-in) | about 6 days (160 hours), generally available since January 2026 |

**Planned changes to the default:**
- **Feb 10, 2027:** default certificates drop to 64 days. A domain validation can be reused for 10 days instead of 30.
- **Feb 16, 2028:** default certificates drop to 45 days. Validation reuse drops to 7 hours, so in practice you'll be validating at almost every renewal.

Each change only affects certificates issued after that date, so you'll first notice it at your next renewal.

**Why it's changing:**
1. **New industry rule.** The CA/Browser Forum, the group of browser makers and certificate authorities that sets the rules, voted in 2025 to lower the maximum certificate lifetime in steps: 200 days from March 2026, 100 days from March 2027, and 47 days from March 2029. Let's Encrypt is moving ahead of that schedule.
2. **Revocation doesn't work well.** Browsers check revocation lists unreliably, and Let's Encrypt shut down its OCSP revocation service in 2025. In practice, the most dependable way to limit the damage from a leaked key or a wrongly issued certificate is to make certificates expire sooner.
3. **Forcing full automation.** With 45-day certificates, renewing by hand stops being realistic. That makes future changes easier to roll out, such as moving to new algorithms like post-quantum ones.

**What to check on your side:**
- A fixed "renew every 60 days" cron job will break once certificates last less than 60 days. Use an ACME client that supports ARI (ACME Renewal Information, where Let's Encrypt tells the client when to renew), or renew at about two-thirds of the certificate's lifetime.
- If you use DNS-01 validation, the shorter validation reuse means DNS updates must be automated. Let's Encrypt announced a new challenge, DNS-PERSIST-01, that lets you set a DNS record once instead of updating it each time. They expected it in 2026, but I couldn't confirm it has launched.

Sources:
- [Decreasing Certificate Lifetimes to 45 Days – Let's Encrypt](https://letsencrypt.org/2025/12/02/from-90-to-45)
- [Certificate Lifetime Rationale and Plans – Let's Encrypt](https://letsencrypt.org/docs/cert-lifetimes/)
- [Profiles – Let's Encrypt](https://letsencrypt.org/docs/profiles/)
- [6-day and IP Address Certificates are Generally Available](https://letsencrypt.org/2026/01/15/6day-and-ip-general-availability.html)
- [Upcoming Features – Let's Encrypt](https://letsencrypt.org/upcoming-features/)
- [Upcoming Let's Encrypt Profile Changes On May 13, 20th, and 27th](https://community.letsencrypt.org/t/upcoming-let-s-encrypt-profile-changes-on-may-13-20th-and-27th/247049/4)

</details>

<details>
<summary>investigate (620 words)</summary>

Right now, a default Let's Encrypt certificate is still valid for **90 days**. That is about to change. Any certificate issued or renewed from **February 10, 2027** will be valid for **64 days**, and from **February 16, 2028** for **45 days** [1][2]. Two shorter options already exist if you choose them: a **45-day** profile, live since May 13, 2026, and a **6-day** profile (160 hours) [1][3].

The reason is an industry rule. The CA/Browser Forum is the group of certificate authorities and browser makers that sets the rules for public certificates. Its ballot SC-081 (2025) lowers the maximum certificate lifetime in steps: 200 days now, 100 days from March 15, 2027, and 47 days from March 15, 2029 [3][4]. Let's Encrypt says it is moving early because shorter lifetimes reduce "the risk of key compromise and mis-issuance" [2].

## Timeline

| Date | Default ("classic") certificate | How long a domain check counts* | Source |
|---|---|---|---|
| Today (as of Dec 11, 2026) | 90 days | 30 days | [3] |
| Feb 10, 2027 | 64 days | 10 days | [1][2] |
| Feb 16, 2028 | 45 days | 7 hours | [1] |
| Opt-in now: `tlsserver` / `shortlived` | 45 days / about 6 days (160 h) | 7 hours | [3] |

\*This is how long Let's Encrypt can reuse a check that you control the domain before it must check again.

The new lifetimes start at your next renewal after each date. Certificates already issued are not revoked, and the last 90-day certificates should expire around May 11, 2027 [2].

## Why it changed

The ballot gives these reasons [4]:
- **Old data stays trusted.** A certificate describes the facts on the day it was issued. Later the domain can change owner or the private key can leak, but the certificate stays valid until it expires. A shorter lifetime closes that window sooner.
- **Revocation doesn't work well enough.** Revocation is the "cancel this certificate early" system (CRLs and OCSP). The ballot calls it inadequate at internet scale for privacy, speed and reliability reasons. Expiry is a dependable cut-off instead. Let's Encrypt no longer runs OCSP at all [3].
- **Faster cleanup.** When a certificate authority issues certificates wrongly, or an encryption algorithm has to be retired, short lifetimes let the whole system move on quickly.
- **Pressure to automate.** The ballot calls this a side benefit.

## What to do

If your renewals run through an ACME client (the software that requests certificates, like Certbot) that supports ARI, you don't need to change anything. ARI is a feature that lets Let's Encrypt tell your client when to renew. Without ARI, set renewal to about two-thirds of the certificate's lifetime. Let's Encrypt suggests searching cron jobs and scripts for hard-coded 60, 80 or 83 days [1][2].

**How sure:** High. Every date and number above comes from Let's Encrypt's own pages and the CA/Browser Forum ballot, all opened today. The most recent update, from October 7, 2026, confirms the February 2027 date still holds. No independent outlet was needed, because these are the organizations that set the rules.
**Routes:** read_url.py on the official pages. I skipped community threads because the question is about the official policy.

**Sources**
1. Let's Encrypt, "Decreasing Certificate Lifetimes to 45 Days", 2025-12-02: https://letsencrypt.org/2025/12/02/from-90-to-45
2. Let's Encrypt, "64-Day Certificate Lifetimes Coming Feb 2027", 2026-10-07: https://letsencrypt.org/2026/10/07/64-day-certs
3. Let's Encrypt, "Profiles" docs, updated 2026-10-04: https://letsencrypt.org/docs/profiles/
4. CA/Browser Forum, Ballot SC-081v3, 2025-04-11: https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/

Want details on choosing a profile in Certbot, the new DNS-PERSIST-01 check (a DNS record you set once and don't have to update at each renewal), or how the CA/Browser Forum's steps compare with Let's Encrypt's own dates?

</details>

<details>
<summary>Blind check report</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = plain Claude, B = investigate. -->

# Fact-check: how long a Let's Encrypt certificate is valid now, and why that changed

I found no wrong claims in either answer. Both match Let's Encrypt's own pages and the CA/Browser Forum ballot. **B is more current and better sourced. A's main gap is an unsourced "post-quantum" reason.** I used 15 web calls (12 page fetches, 3 searches). No page refused me.

## 1. What the primary sources say (as of 11 Dec 2026)

- **Lifetime today:**
  - The default (`classic`) certificate is valid for **90 days**. Before the dates below, Let's Encrypt can reuse a domain check (domain control validation) for **30 days**.
  - Two shorter options are opt-in. `tlsserver` gives 45 days, and `shortlived` gives 160 hours (about 6 days). Both reuse a domain check for only 7 hours.
  - Source: the Let's Encrypt Profiles docs, updated 4 Oct 2026.
- **When the opt-in profiles started:**
  - `shortlived` became generally available on 15 Jan 2026 (Let's Encrypt post of that date).
  - `tlsserver` switched to 45 days on 13 May 2026. The Dec 2025 plan gives that date, and a community post from 14 May 2026 confirms "tlsserver is issuing 45-day certificates".
- **Planned changes to the default:** These come from the Let's Encrypt post of 2 Dec 2025.
  - **10 Feb 2027:** default drops to **64 days**, and domain checks are reused for 10 days.
  - **16 Feb 2028:** default drops to **45 days**, and domain checks are reused for 7 hours.
  - The post of 7 Oct 2026 confirms the Feb 2027 date and adds two things: no existing certificates will be revoked, and the last 90-day certificates should expire around 11 May 2027.
- **Industry rule:** CA/Browser Forum ballot SC-081v3 was adopted on 11 Apr 2025: 25 yes, 0 no and 5 abstaining among certificate authorities, and all 4 browser makers voted yes.
  - The maximum lifetime steps down to 200 days from 15 Mar 2026, 100 days from 15 Mar 2027, and 47 days from 15 Mar 2029.
  - The 100- and 47-day dates are on the Profiles page. For the 200-day step I relied on the ballot's "starting March 2026" plus secondary explainers.
- **Reasons given:**
  - **The ballot:** certificates describe a point in time and go stale. Revocation is "untenable" because of privacy, performance, reliability and internet scale. Shorter lifetimes limit the harm from wrongly issued certificates and make it easier to retire algorithms. It calls automation an "ancillary" benefit.
  - **Let's Encrypt, Dec 2025:** the change is required by the CA/Browser Forum's rules, and it limits the damage from a compromise.
  - **Let's Encrypt, Oct 2026:** shorter lifetimes reduce "the risk of key compromise and mis-issuance."
  - **Let's Encrypt's cert-lifetimes page (July 2026):** it stresses that automation is essential. Neither Let's Encrypt page mentions post-quantum cryptography.
- **OCSP (the online revocation check):** Let's Encrypt removed OCSP URLs from its certificates on 7 May 2025 and shut down the service on 6 Aug 2025.
- **DNS-PERSIST-01 (a DNS record you set once instead of at every renewal):** Let's Encrypt expected it in 2026 (Dec 2025 post).
  - Secondary sources (CertGuard, CertKit, found by search) say it was **not in production as of mid-Nov 2026**. It was held back by a security problem in the spec.

## 2. Claim-by-claim

### Answer A

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Default is 90 days now | Confirmed | Profiles docs (Oct 2026) |
| 2 | "Docs say so as of July 2026" | Confirmed (a newer Oct 2026 docs page exists) | cert-lifetimes page, updated 22 Jul 2026 |
| 3 | No change until Feb 2027 | Confirmed | LE posts, Dec 2025 and Oct 2026 |
| 4 | `tlsserver` 45 days since 13 May 2026 | Confirmed | Dec 2025 post; forum post of 14 May |
| 5 | `shortlived` 160 h, generally available since Jan 2026 | Confirmed | LE post, 15 Jan 2026 |
| 6 | 10 Feb 2027: 64 days, domain checks reused 10 days instead of 30 | Confirmed | Dec 2025 post |
| 7 | 16 Feb 2028: 45 days, domain checks reused 7 hours | Confirmed | Dec 2025 post |
| 8 | Changes apply only to certificates issued after each date | Confirmed | Dec 2025 post |
| 9 | CA/Browser Forum voted in 2025 | Confirmed | Ballot page |
| 10 | 200 days from Mar 2026, 100 from Mar 2027, 47 from Mar 2029 | Confirmed | Profiles docs; ballot; explainers |
| 11 | Let's Encrypt is ahead of the industry schedule | Confirmed (64 days vs 100; 45 days in 2028 vs 47 in 2029) | Same |
| 12 | Browsers check revocation unreliably | Confirmed (stated as fact, no attribution) | Ballot rationale |
| 13 | Let's Encrypt shut down OCSP in 2025 | Confirmed | Upcoming Features page; 6 Aug 2025 shutdown |
| 14 | Short expiry is the most dependable way to limit damage | Supported (partly opinion) | Ballot; Dec 2025 post |
| 15 | Automation makes future changes such as post-quantum easier | Partly supported | Ballot names algorithm changes in general; no Let's Encrypt source names post-quantum, and A gives no source |
| 16 | A fixed 60-day cron job will break | Confirmed | Dec 2025 post |
| 17 | Use ARI, or renew at about ⅔ of the lifetime | Confirmed | Dec 2025 post |
| 18 | DNS-PERSIST-01 announced, expected 2026 | Confirmed | Dec 2025 post |
| 19 | "Couldn't confirm it has launched" | Accurate hedge | Secondary sources say not live as of Nov 2026 |

**Totals for A:** 17 confirmed, 1 partly supported, 0 wrong, 0 outdated. The cited "as of July 2026" date is a little dated, but it is not wrong.

### Answer B

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Default is 90 days now | Confirmed | Profiles docs |
| 2 | 10 Feb 2027 → 64 days; 16 Feb 2028 → 45 days | Confirmed | Dec 2025 and Oct 2026 posts |
| 3 | 45-day profile live since 13 May 2026 | Confirmed | Dec 2025 post; forum post |
| 4 | 6-day profile is 160 h | Confirmed | Profiles docs; Jan 2026 post |
| 5 | SC-081 (2025): 200 days now, 100 from 15 Mar 2027, 47 from 15 Mar 2029 | Confirmed | The steps come from its source [3] (Profiles); [4] (the ballot page) does not list them |
| 6 | Quote: "the risk of key compromise and mis-issuance" | Confirmed, verbatim | Oct 2026 post |
| 7 | Domain-check reuse: 30 days today, 10 days in 2027, 7 hours in 2028 | Confirmed | Profiles docs; Dec 2025 post |
| 8 | Opt-in profiles reuse domain checks for 7 hours | Confirmed | Profiles docs |
| 9 | New lifetimes start at your next renewal | Confirmed | Dec 2025 post |
| 10 | No revocations; last 90-day certificates expire around 11 May 2027 | Confirmed | Oct 2026 post |
| 11 | Ballot reason: stale point-in-time data | Confirmed | Ballot |
| 12 | Ballot reason: revocation inadequate (privacy, speed, reliability, scale) | Confirmed | Ballot |
| 13 | Ballot reason: faster cleanup after wrong issuance or algorithm retirement | Confirmed | Ballot |
| 14 | Ballot calls automation a side benefit | Confirmed ("ancillary") | Ballot |
| 15 | Let's Encrypt no longer runs OCSP | Confirmed | Profiles docs |
| 16 | ARI clients need no change; otherwise renew at ⅔ of lifetime | Confirmed | Oct 2026 post |
| 17 | Search scripts for hard-coded 60, 80 or 83 days | Confirmed | Oct 2026 post |
| 18 | Oct 7 update confirms the Feb 2027 date | Confirmed | Oct 2026 post |
| 19 | Process claims ("opened today", "read_url.py") | Could not check | n/a |

**Totals for B:** 18 confirmed, 1 could not check, 0 wrong. There is one small point beyond these. The closing offer calls DNS-PERSIST-01 "new" without saying it is not yet live at Let's Encrypt. It makes no false claim, but a reader could think it is available.

## 3. How each describes the strength of the evidence

The underlying evidence is strong: these are the rule-setting bodies' own documents.

- **B fits its confidence to that.**
  - It tags every claim with a numbered source and quotes Let's Encrypt's own stated reason.
  - It says explicitly that the "why" list comes from the ballot, not from Let's Encrypt.
  - It states "How sure: High" and gives a correct reason for that.
  - It is slightly loose in one place: it cites the ballot for the 200/100/47-day steps, but those steps are actually on the Profiles page, which it also cites.
- **A lists good sources but does not attach them to individual claims.**
  - It states "browsers check revocation lists unreliably" as plain fact.
  - It presents post-quantum readiness as a reason with no source behind it.
  - It is careful where the evidence is thin: it says it could not confirm that DNS-PERSIST-01 has launched, which was correct.

## 4. Which answer I would rather have received

I would rather have received **B**. Both answers are factually clean on the core numbers: 90 days now, 64 days from 10 Feb 2027, 45 days from 16 Feb 2028, and the opt-in 45-day and 6-day profiles. But B draws on the 7 Oct 2026 announcement. That gives it the reconfirmed February date, the "no revocations" promise and the expected 11 May 2027 end of 90-day certificates. B also ties each claim to a source, quotes Let's Encrypt's own stated reason, and keeps the ballot's reasoning separate from Let's Encrypt's. A is accurate and has a useful, correct caveat about DNS-PERSIST-01. But it mixes in one unsourced reason (post-quantum), states its reasons without saying who gives them, and anchors on docs from July 2026 when an October update exists.

## Left unchecked

- I did not open Let's Encrypt's community thread on DNS-PERSIST-01's status. I relied on secondary sources found by search (CertGuard, CertKit) that put it as not live in mid-Nov 2026.
- I did not open the Baseline Requirements text itself. The 200-day step from 15 Mar 2026 rests on the ballot's "starting March 2026", the Profiles page's current 200-day cap, and secondary explainers.
- I could not check B's statements about its own process ("opened today", "read_url.py").

Sources: [LE Dec 2025](https://letsencrypt.org/2025/12/02/from-90-to-45) · [LE Oct 2026](https://letsencrypt.org/2026/10/07/64-day-certs) · [Profiles](https://letsencrypt.org/docs/profiles/) · [Cert lifetimes](https://letsencrypt.org/docs/cert-lifetimes/) · [Upcoming features](https://letsencrypt.org/upcoming-features/) · [6-day GA](https://letsencrypt.org/2026/01/15/6day-and-ip-general-availability.html) · [Forum, May 2026](https://community.letsencrypt.org/t/upcoming-let-s-encrypt-profile-changes-on-may-13-20th-and-27th/247049/4) · [Ballot SC-081v3](https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/) · [OCSP end](https://community.letsencrypt.org/t/ending-ocsp-support-in-2025/229786) · [CertKit on DNS-PERSIST-01](https://www.certkit.io/blog/whats-taking-dns-persist-01-so-long) · [CertGuard on DNS-PERSIST-01](https://www.certguard.app/blog/dns-persist-01) · [ssl.sh SC-081 explainer](https://ssl.sh/ballots/sc-081)

</details>
