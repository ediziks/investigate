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
