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
