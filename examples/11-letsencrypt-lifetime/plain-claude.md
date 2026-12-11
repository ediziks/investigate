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
