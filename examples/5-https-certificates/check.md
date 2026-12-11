<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = investigate, B = plain Claude. Neutral brief (CHECK-BRIEFS.md), run on 11 December 2026 around 22:40 UTC, a day after the answers; this is the check the tables count. -->

# Fact-check report: two answers to "How do HTTPS certificates work?"

**Summary:** Neither answer contains a factual claim I found to be wrong. Answer A is better sourced: 15 of its 19 claims are confirmed, and it says where each one comes from. Answer B cites no sources. Its two weakest claims are the generalisations about how long certificates usually last.

**Method:** I used 19 web calls (11 page fetches, 8 searches). Several pages refused or failed:
- **Chromium blog:** the fetch returned only the post's title and date, not the text. I used news articles that quote it word for word instead.
- **The Register:** it redirected to a paywall for automated readers (tollbit), so I did not follow it.
- **crt.sh** (a search site for certificate logs): it returned a 502 error, so I could not see the live example.com certificate.
- **TLS 1.3 standard (RFC 8446):** I read §1.2 and §2 (overview) and §4.4.3–4.4.4 (CertificateVerify and Finished), but not Appendix B.4, which lists the cipher suites.

## 1. What the primary evidence shows

- **Let's Encrypt, "How It Works" (updated 2 Aug 2025):**
  - Domain control is proven with a DNS record or an HTTP resource at a well-known address.
  - The CA checks the challenge "from multiple network perspectives".
  - The CA "will also submit the certificate to numerous public Certificate Transparency (CT) logs."
- **Let's Encrypt challenge types:**
  - HTTP-01 uses `http://<domain>/.well-known/acme-challenge/<TOKEN>` and only works on port 80.
  - DNS-01 uses a TXT record at `_acme-challenge.<domain>`.
- **RFC 8446 (TLS 1.3):**
  - §1.2: "All handshake messages after the ServerHello are now encrypted."
  - §4.4.3: CertificateVerify gives "explicit proof that an endpoint possesses the private key corresponding to its certificate". The signature is over the handshake transcript hash.
  - §4.4.4: Finished is an HMAC (a keyed hash) over the transcript. It is "essential for providing authentication of the handshake and of the computed keys."
- **certificate.transparency.dev:** "Both Safari and Chrome user agents require at least 2 SCTs, depending on certificate lifetimes." (An SCT is a receipt showing the certificate was logged.)
- **Chrome CT policy:** 2 SCTs for certificates valid 180 days or less, 3 for longer ones.
- **Chrome Security FAQ:** Chrome only checks CT for publicly trusted roots. Private trust anchors, such as those used by company inspection proxies, are exempt.
- **Let's Encrypt OCSP posts (5 Dec 2024 and 6 Aug 2025):** the OCSP service was turned off on 6 Aug 2025. Revocation is now published only through CRLs (revocation lists). The main reason given was privacy.
- **Chromium blog, 2 May 2023:** I got the body text only through news articles quoting it word for word:
  - "nearly all phishing sites use HTTPS"
  - "only 11% of study participants correctly understood" the lock
  - The lock was replaced with a "tune" icon in Chrome 117, released in early September 2023.
  - The quotes "secure channel between the browser and site" and "cannot be tampered with or eavesdropped on by third parties" match.
- **The underlying Google study:** it was published in 2022 (SecWeb/IEEE) with 1,880 respondents. It reports that 89% had misconceptions; the 11% figure is simply 100% minus that.
- **Certificate lifetimes:**
  - The CA/Browser Forum ballot SC-081v3 sets the maximum at 200 days from 15 Mar 2026, 100 days from 2027 and 47 days from 2029. Before that the limit was 398 days.
  - Let's Encrypt's default is still 90 days. It moves to 64 days on 10 Feb 2027 and 45 days in 2028.
  - These lifetime figures come from secondary summaries that agree with each other. I did not open the CA/Browser Forum or Let's Encrypt originals.

## 2. Claim-by-claim

### Answer A

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Chrome shows a tune icon instead of the padlock since v117 (Sept 2023) | Confirmed | Blog as quoted by news articles; Chromium blog post date |
| 2 | Google says nearly all phishing sites use HTTPS | Confirmed | Word-for-word quotes of the blog |
| 3 | Chrome's wording "secure channel… tampered with or eavesdropped on" | Confirmed | Word-for-word quotes |
| 4 | Google's 2021 study: only 11% understood the lock | Confirmed (with a nuance) | Blog quote. The paper (2022) reports 89% with misconceptions |
| 5 | example.com chain: SSL.com TLS ECC Root CA 2022 → SSL.com Transit ECC CA R2 → Cloudflare TLS Issuing ECC CA 3 | Confirmed by secondary sources | SSLShopper and issue reports from Nov 2026. The server also sends a cross-signed root issued by "AAA Certificate Services", which A's diagram leaves out |
| 6 | Leaf valid 24 Nov 2026 – 22 Feb 2027, SANs `example.com` and `*.example.com`, 2 SCTs | Could not check | crt.sh returned 502 |
| 7 | Let's Encrypt validates with an HTTP file or a DNS record | Confirmed | LE How It Works |
| 8 | Checked "from multiple network perspectives" | Confirmed | LE How It Works |
| 9 | The CA submits the certificate to CT logs | Confirmed | LE How It Works |
| 10 | Chrome and Safari require at least 2 SCTs | Confirmed | CT site; Chrome CT policy |
| 11 | CertificateVerify is a signature over the handshake hash; the quote | Confirmed | RFC 8446 §4.4.3 |
| 12 | Finished is a keyed hash over the handshake | Confirmed | RFC 8446 §4.4.4 |
| 13 | A's own test connection used TLS 1.3 with AES-256-GCM | Could not check | It was a local test |
| 14 | Let's Encrypt is CRL-only; OCSP off on 6 Aug 2025; privacy was the main reason | Confirmed | LE posts from 2024 and 2025 |
| 15 | CT monitoring can spot certificates issued without permission | Confirmed | CT site |
| 16 | The certificate key only proves identity; session keys encrypt the traffic | Confirmed | RFC 8446 §2 and §4.4.3 |
| 17 | HTTPS still exposes the domain name (for example through DNS) | Could not check | A says itself that it didn't check this. It is correct textbook knowledge |
| 18 | A self-signed certificate gives no vouching | Could not check | Reasoning, not a sourced fact |
| 19 | LE page "updated 2 Aug 2025" | Confirmed | LE How It Works |

**Totals for A:** 15 confirmed, 0 wrong, 0 unsupported, 0 outdated, 4 could not check.

### Answer B

| # | Claim | Verdict | Source |
|---|---|---|---|
| 1 | Certificate fields: SAN, public key, issuer, validity, CA signature | Could not check | Textbook X.509; I did not open RFC 5280 |
| 2 | Validity "today, usually 90 days or less" | Unsupported | The legal maximum is 200 days (SC-081). Let's Encrypt is 90 days. "Usually" has no basis given |
| 3 | Roots ship with the OS; macOS Keychain Access → System Roots | Could not check | Not opened |
| 4 | The server sends its certificate plus the intermediate | Confirmed | Served-chain reports for example.com |
| 5 | Roots are kept offline and intermediates do the daily signing | Could not check | Not opened |
| 6 | ClientHello carries SNI, cipher list and an ephemeral DH share | Confirmed | RFC 8446 §2 and the extension table |
| 7 | Everything after ServerHello is encrypted | Confirmed | RFC 8446 §1.2 |
| 8 | CertificateVerify signs the handshake hash with the private key | Confirmed | RFC 8446 §4.4.3 |
| 9 | Chrome and Safari require CT | Confirmed | CT site; Chrome CT policy |
| 10 | Finished confirms the handshake wasn't altered | Confirmed | RFC 8446 §4.4.4 |
| 11 | Traffic uses AES-GCM or ChaCha20 | Could not check | Appendix B.4 not read |
| 12 | Forward secrecy from throwaway DH keys | Could not check | The relevant part of §1.2 was not covered by what I read |
| 13 | HTTP-01 path `/.well-known/acme-challenge/`; DNS-01 TXT record | Confirmed | LE challenge types |
| 14 | "Most sites now use short-lived, auto-renewed certificates" | Unsupported | No source given, and I found none |
| 15 | Domain validation proves domain control only | Confirmed | LE How It Works |
| 16 | A look-alike phishing domain can easily get a valid certificate | Confirmed in substance | Google: "nearly all phishing sites use HTTPS" |
| 17 | Revocation checks often fail open ("soft-fail") because of privacy and speed concerns | Could not check | Plausible, but not opened |
| 18 | The industry is moving to very short certificate lifetimes | Confirmed | SC-081; LE 45-day plan |
| 19 | Company-installed roots let a proxy read traffic while the padlock still shows | Confirmed | Chrome Security FAQ |
| 20 | Chrome's warning is "Your connection is not private" | Could not check | Not opened |
| 21 | Click the padlock or tune icon → Connection is secure → Certificate is valid | Could not check | Not opened |
| 22 | crt.sh searches the CT logs | Could not check | The site returned 502 |

**Totals for B:** 11 confirmed, 0 wrong, 2 unsupported, 0 outdated, 9 could not check.

## 3. How each answer describes the strength of its evidence

**Answer A** ties almost every claim to a numbered, dated primary source. It marks the one claim it did not check ("my addition from general knowledge"). It gives an overall confidence rating and says what it left out (Firefox and Safari icons, RFC 5280).

It has two weaknesses:
- It presents "Google's 2021 study, only 11%" as a plain fact. It doesn't say the figure comes from the blog's summary of a 2022 paper that actually reports 89% with misconceptions. The number is still correct.
- Its live example.com details rest on a local test that a reader cannot see. They are plausible, and the chain matches outside reports, but I could not reproduce the leaf details.

**Answer B** cites nothing and states everything as settled fact. Most of it is correct textbook material, so this rarely matters. But its two generalisations, "usually 90 days or less" and "most sites now use short-lived… certificates", are stated with the same certainty as the RFC-backed mechanics, with nothing behind them.

B also treats Chrome's change of icon only as an aside ("or the tune icon"). Its revocation section doesn't mention that the largest CA has stopped running OCSP altogether.

## 4. Which answer I would rather have received

I would rather have received Answer A. Both explain the mechanism correctly, and I found nothing wrong in either. The difference is that A lets me check its claims: each important statement comes with a primary source and a date, it says where it is unsure, and it updates the question itself by noting that Chrome no longer shows a padlock.

B is a smoother lesson, and it covers useful points that A leaves out or only touches on: forward secrecy, the full handshake order, and company inspection proxies that read your traffic behind a padlock. Its company-proxy point is the most practically important thing either answer says. But B mixes those well-founded points with unsourced generalisations at the same level of confidence, and gives me no way to tell which is which.

## Left unchecked

- The leaf certificate details for example.com (crt.sh returned 502).
- RFC 8446 Appendix B.4 (cipher suites) and the forward-secrecy wording in §1.2.
- RFC 5280 certificate fields.
- Current Chrome UI wording and menu paths.
- macOS Keychain Access paths.
- Practices for keeping root keys offline.
- How often revocation checks fail open in practice.
- Whether "most" certificates are 90 days or shorter.
- The Chromium blog itself; I relied on word-for-word quotes in news coverage.
- The primary CA/Browser Forum and Let's Encrypt pages on certificate lifetimes; I relied on secondary summaries that agree with each other.

**Sources**
- [Let's Encrypt – How It Works](https://letsencrypt.org/how-it-works/)
- [Let's Encrypt – Challenge Types](https://letsencrypt.org/docs/challenge-types/)
- [Let's Encrypt – Ending OCSP Support in 2025](https://letsencrypt.org/2024/12/05/ending-ocsp/)
- [Let's Encrypt – OCSP Service Has Reached End of Life](https://letsencrypt.org/2025/08/06/ocsp-service-has-reached-end-of-life)
- [RFC 8446 (TLS 1.3)](https://www.rfc-editor.org/rfc/rfc8446.html)
- [certificate.transparency.dev – How CT works](https://certificate.transparency.dev/howctworks/)
- [Chrome CT policy](https://googlechrome.github.io/CertificateTransparency/ct_policy.html)
- [Chrome Security FAQ](https://chromium.googlesource.com/chromium/src/+/refs/heads/main/docs/security/faq.md)
- [Chromium Blog – An Update on the Lock Icon](https://blog.chromium.org/2023/05/an-update-on-lock-icon.html) (body did not load)
- [Google Research – padlock perception paper](https://research.google/pubs/it-builds-trust-with-the-customers-exploring-user-perceptions-of-the-padlock-icon-in-browser-ui/)
- Word-for-word quotes of the Chromium blog: [cybersecurity-help.cz](https://www.cybersecurity-help.cz/blog/3268.html), [Chrome Unboxed](https://chromeunboxed.com/https-on-chrome-will-sing-to-a-different-tune/)
- example.com chain: [SSLShopper](https://www.sslshopper.com/ssl-checker.html?hostname=example.com), [ssl-tools.net](https://ssl-tools.net/subjects/f0e907d20c31f211f5311c95a317fa0b9e01cb6c)
- Certificate lifetimes (secondary): [ssl.sh SC-081 summary](https://ssl.sh/ballots/sc-081), [certkit.io on LE 45-day certificates](https://www.certkit.io/blog/45-day-certificates)
