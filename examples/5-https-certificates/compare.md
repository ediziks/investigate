# How do HTTPS certificates work? I want to understand what actually happens when my browser shows the padlock.

Checker preferred: **investigate** · Accuracy (investigate / plain): 100% / 85% · Wrong claims: 0 / 0 · Time: 66 s / 23 s · Cost: $0.56 / $0.19 · Plugin 1.1.0-preview.2

One run per side, checked blind. Generated from the files in this folder; nothing below is edited. [All examples](../README.md)

## The blind checker's verdict

The checker saw the answers only as A and B. Here A = investigate, B = plain Claude.

> I would rather have received Answer A. Both explain the mechanism correctly, and I found nothing wrong in either. The difference is that A lets me check its claims: each important statement comes with a primary source and a date, it says where it is unsure, and it updates the question itself by noting that Chrome no longer shows a padlock.

## Full answers and checks

<details>
<summary>plain Claude (912 words)</summary>

When the padlock appears, your browser has checked two things: that it's talking to the real owner of the domain, and that everything sent between you is now encrypted. Here is how it gets there.

## The problem certificates solve

Encryption alone isn't enough. You could set up a perfectly encrypted channel with an attacker who is pretending to be your bank. So before encrypting, the browser needs proof that the public key it received really belongs to `yourbank.com`. A certificate is that proof.

## What a certificate is

A certificate is a small signed document that says, in effect:

> "The public key **K** belongs to `yourbank.com`. Valid from Jan 1 to Apr 1. Signed, *Some Certificate Authority*."

It contains:
- **Subject / SAN**: the domain names it covers, such as `yourbank.com` and `*.yourbank.com`
- **The site's public key**
- **The issuer**: the Certificate Authority (CA) that signed it
- **Validity period**: today, usually 90 days or less
- **The CA's digital signature** over all of the above

The site keeps the matching **private key** secret on its servers. The certificate itself is public, and anyone can see it.

## The chain of trust

Your browser can't know every website, so it trusts a small set of **root CAs**. Their certificates ship with your OS or browser (on macOS, open Keychain Access → System Roots). The chain usually looks like this:

```
Root CA (pre-installed, trusted)
  └─ signs → Intermediate CA
               └─ signs → yourbank.com's certificate
```

The server sends its own certificate plus the intermediate. The browser checks each signature up the chain until it reaches a root it already trusts. Roots stay offline in vaults, and intermediates do the daily signing. That way, if an intermediate is compromised, it can be revoked without replacing roots on billions of devices.

## What happens when you connect (the TLS 1.3 handshake)

1. **Client Hello**: your browser says "I want `yourbank.com`" (this field is called SNI). It also lists the ciphers it supports and sends its half of a key exchange, an ephemeral Diffie-Hellman share.
2. **Server Hello**: the server picks a cipher and sends its own DH share. Both sides can now compute the same shared secret, and everything after this point is encrypted.
3. **Certificate**: the server sends its certificate chain.
4. **CertificateVerify**: the server signs a hash of the whole handshake so far with its **private key**. This step is the one that matters most. Anyone can copy a public certificate, but only the real owner can produce this signature.
5. **Browser checks**:
   - Does the chain lead to a trusted root, with every signature valid?
   - Does the domain in the certificate match the one in the URL bar?
   - Is today's date inside the validity period?
   - Has the certificate been revoked? (This check is often loose in practice; see below.)
   - Was the certificate logged in public **Certificate Transparency** logs? Chrome and Safari require this.
   - Does the CertificateVerify signature check out against the certificate's public key?
6. **Finished**: both sides confirm the handshake wasn't tampered with. From here, HTTP traffic flows encrypted with symmetric keys (AES-GCM or ChaCha20) derived from the DH secret.

If every check passes, you get the padlock. If any check fails, you get the full-page "Your connection is not private" warning.

## Why the DH key exchange matters

The certificate's key is used only to **prove identity** by signing. It is not used to encrypt your data. The session keys come from fresh Diffie-Hellman values that are thrown away after each connection. This gives **forward secrecy**: if someone records your traffic today and steals the server's private key next year, they still can't decrypt it.

## How a site gets a certificate

The CA has to confirm the requester controls the domain. This is called **domain validation**, and it usually means one of:
- placing a specific file at `http://domain/.well-known/acme-challenge/...` (HTTP-01)
- adding a specific DNS TXT record (DNS-01)

Let's Encrypt automates this with the ACME protocol, which is why most sites now use short-lived, auto-renewed certificates. Domain validation proves control of the domain and nothing else. It says nothing about who runs the site.

## What the padlock does *not* mean

- **The site isn't necessarily trustworthy.** `paypa1-login.com` can get a valid certificate in seconds. The padlock means "you're privately connected to whoever controls this domain."
- **Revocation is weak.** OCSP and CRL checks often "soft-fail" because of privacy and latency concerns. The industry is moving to very short certificate lifetimes so that a stolen certificate expires quickly anyway.
- **Your device's trust store can be changed.** Corporate laptops often have an extra root installed so a proxy can inspect traffic. Your browser will show a padlock while your company can read everything.

## See it yourself

- In the browser, click the padlock (or the tune icon) → Connection is secure → Certificate is valid. This shows the chain, the domain names, and the dates.
- In a terminal:
  ```sh
  openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
    | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
  ```
- [crt.sh](https://crt.sh) lets you search the Certificate Transparency logs for every certificate ever issued for a domain.

**In one line:** a trusted CA signed a statement binding the domain to a public key, the server proved it holds the matching private key, and a fresh key exchange set up encryption that nobody in the middle can read or tamper with.

</details>

<details>
<summary>investigate (1140 words)</summary>

When the padlock appears, your browser has checked three things. First, the site sent a certificate for exactly the name in the address bar. Second, that certificate traces back, signature by signature, to an authority your browser or operating system already trusts. Third, the server proved during the connection that it holds the secret key that matches the certificate. After that, everything you send and receive is encrypted and protected against tampering.

The padlock does **not** mean the site is honest. Google says nearly all phishing sites use HTTPS and so show the lock too [1]. That misunderstanding is why Chrome has not shown a padlock since version 117 (September 2023). It shows a neutral "tune" (settings) icon instead and only warns you when a connection is *not* secure [1]. Your question still applies to any browser that shows a lock.

## How it works

A **certificate** is a small signed file that says: "the public key K belongs to example.com, valid from date A to date B." A **certificate authority (CA)** signs it. A CA is a company your browser has agreed to trust. The site keeps the matching **private key** secret. Anything signed with that private key can be checked by anyone using the public key.

Here is the chain I got from example.com today:

```
  Your browser / OS ships a list of trusted "root" CAs
                │
                ▼
  SSL.com TLS ECC Root CA 2022 ......... trusted anchor
                │ signs
  SSL.com TLS Transit ECC CA R2 ........ intermediate
                │ signs
  Cloudflare TLS Issuing ECC CA 3 ...... intermediate
                │ signs
  Leaf certificate: "example.com, *.example.com"
     public key K · valid 24 Nov 2026 – 22 Feb 2027 · 2 CT receipts
                │
                ▼
  Server proves "I hold the private key for K"
  by signing this exact handshake (TLS 1.3 CertificateVerify)
                │
                ▼
  Shared session keys → encrypted connection → padlock
```

An analogy: a passport. The government (the CA) vouches for the photo and the name. Checking the photo against the face is the key proof. The analogy stops working in one place. A passport says *who you are*, but a basic web certificate only says *who controls this domain name*.

## Your questions, answered

**1. How does a site get a certificate?**
The site proves to a CA that it controls the domain. With Let's Encrypt, the site's software either puts a file at a special address on `http://example.com/` or adds a DNS record. The CA checks it "from multiple network perspectives" [2]. Then the site sends a signing request containing its public key. The CA issues the certificate and submits it to public **Certificate Transparency (CT) logs** [2]. These are append-only public records of every certificate issued.

**2. What happens when you open the page?**
- **The server sends its certificate chain.** In my test, example.com sent the leaf certificate plus its intermediates (`openssl s_client`, run today).
- **The browser checks the chain.**
  - Each signature must verify against the next certificate up, ending at a root the browser already trusts.
  - The dates must be valid.
  - The name in the address bar must be listed in the certificate (here `example.com` and `*.example.com`).
  - Chrome and Safari also require at least 2 CT receipts, called SCTs [3]. The example.com certificate carries two.
- **The server proves it holds the key.** A certificate is public, so anyone could copy and replay it. That is why TLS 1.3 requires the server to send a *CertificateVerify* message. This is a signature over a hash of the whole handshake so far, made with the private key. It gives "explicit proof that an endpoint possesses the private key corresponding to its certificate" [4]. An impostor with a copied certificate cannot produce it.
- **Encryption starts.** Both sides derive the same session keys. A final *Finished* check, a keyed hash over the whole handshake, confirms that nobody altered the messages in transit [4]. My test connection used TLS 1.3 with AES-256-GCM.

If any of these checks fails, you get a full-page warning instead of the page.

**3. What does the padlock actually promise?**
Chrome's own wording: the connection "is a secure channel between the browser and site" and "cannot be tampered with or eavesdropped on by third parties" [1]. It says nothing about whether the company behind the site is real or honest. In Google's 2021 study, only 11% of participants understood the lock correctly [1].

**4. What if a certificate is stolen or wrongly issued?**
- **Revocation.** A CA can revoke a certificate. Let's Encrypt now publishes revocation lists (CRLs) only. It turned off its OCSP service, the older way of checking a single certificate, on 6 August 2025. It gave privacy as the main reason: each OCSP check told the CA which site you were visiting [5].
- **Transparency.** Every certificate is in the CT logs. So a certificate issued for your domain behind your back can be spotted by monitoring those logs [3].

## Common mistakes

- "Padlock = safe site." No. Phishing sites routinely have valid certificates [1].
- "HTTPS hides which site I visit." The content and the full URL path are encrypted. The domain name can still be visible to your network, for example through DNS lookups. This one is my addition from general knowledge; I did not check a source for it in this run.
- "The certificate encrypts the traffic." The certificate's key only *proves identity* during the handshake. The traffic is encrypted with fresh session keys made for each connection [4].
- "A self-signed certificate is equally secure." The encryption is the same, but nobody you trust vouches for it. An attacker could present their own self-signed certificate and you couldn't tell them apart.

**How sure:** High. The mechanism comes from the TLS 1.3 standard and the Let's Encrypt, Chrome and CT project pages, and I confirmed it on a live connection to example.com. I did not check Firefox's or Safari's current address-bar icons, or the detailed path-validation rules in RFC 5280.
**Routes:** read_url.py (direct) for Let's Encrypt, RFC 8446 and the CT site; the Jina reader for the Chromium blog, because the direct read missed the post's text. I also ran a local `openssl s_client` test against example.com (a few seconds, files in `/tmp/inv-https`). I skipped community routes because this is a mechanism question.

**Sources**
1. Chromium Blog, "An Update on the Lock Icon", 2 May 2023. https://blog.chromium.org/2023/05/an-update-on-lock-icon.html
2. Let's Encrypt, "How It Works", updated 2 Aug 2025. https://letsencrypt.org/how-it-works/
3. certificate.transparency.dev, "How CT works", undated (read 11 Dec 2026). https://certificate.transparency.dev/howctworks/
4. RFC 8446, TLS 1.3, §4.4.3 and §4.4.1, Aug 2018. https://www.rfc-editor.org/rfc/rfc8446.html
5. Let's Encrypt, "Ending OCSP Support in 2025", 5 Dec 2024. https://letsencrypt.org/2024/12/05/ending-ocsp/

Want the details on the shrinking certificate lifetimes, EV certificates, how the session keys are agreed, or what Firefox and Safari show today, or this as a drawn page?

</details>

<details>
<summary>Blind check report</summary>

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

</details>

<details>
<summary>Not counted: check-first.md</summary>

<!-- Blind check. The checker saw the two answers only as A and B. Unblinded afterwards: A = investigate, B = plain Claude. First check, with a brief written for this question (CHECK-BRIEFS.md); not counted in the tables. -->

# Check 1: HTTPS certificates, Answer A vs Answer B

Reviewer: independent, 11 Dec 2026. Sources checked: Chromium Blog "An Update on the Lock Icon" (2 May 2023, via search snippets, since the direct fetch returned no body text), Let's Encrypt "Ending OCSP Support in 2025" (fetched), CA/Browser Forum ballot SC-081v3 (through secondary reports and the Sectigo press release, not the cabforum.org text), Mozilla CT enforcement announcement and MozillaWiki (Firefox 135), Mozilla Hacks CRLite post (Firefox 137/142). RFC 8446 handshake facts are checked from knowledge of the standard (ClientHello/key_share, ServerHello, EncryptedExtensions, Certificate, CertificateVerify over the transcript hash, Finished as an HMAC over the transcript).

## 1. Accuracy

### Answer A

Checkable claims (17):
1. The padlock means the name matches, the chain leads to a trusted root, and the server proved it holds the key. Confirmed (the summary leaves out the revocation and CT checks; see 9).
2. Google: "nearly all phishing sites use HTTPS" and so show the lock. Confirmed (quoted in the Chromium post).
3. Chrome replaced the lock with the "tune" icon in Chrome 117 (Sept 2023) and still warns on insecure connections. Confirmed.
4. In a 2021 Google study only 11% understood the lock correctly. Probably right (I recall it from the post), but the search snippets did not show the figure. Could not check directly.
5. A certificate binds a public key to a name with validity dates and is signed by a CA. Confirmed.
6. Example.com chain: SSL.com TLS ECC Root CA 2022 → SSL.com Transit ECC CA R2 → Cloudflare TLS Issuing ECC CA 3, valid 24 Nov 2026 to 22 Feb 2027, 2 SCTs. Could not check (live observation; plausible, since Cloudflare issues through SSL.com chains and the dates span 90 days).
7. Let's Encrypt HTTP-01/DNS-01 validation, checked from several network perspectives, CSR, CT submission. Confirmed.
8. CT logs are append-only public records. Confirmed.
9. Chrome and Safari require at least 2 SCTs. Confirmed, but incomplete: Firefox has required CT on desktop since version 135 (Feb 2025), and on Android since 145, so all three major engines require it.
10. TLS 1.3 CertificateVerify is a signature over the handshake transcript hash and proves possession of the key (RFC 8446 §4.4.3 quote). Confirmed.
11. Finished is a keyed hash over the handshake that confirms it was not altered (§4.4.4). Confirmed.
12. Any failed check gives a full-page warning. Confirmed.
13. Chrome's wording on what the lock promises. Confirmed (from the post, via snippets and memory).
14. Let's Encrypt turned off OCSP on 6 Aug 2025 for privacy reasons and now publishes CRLs only. Confirmed (fetched).
15. A wrongly issued certificate can be spotted by monitoring CT logs. Confirmed. ("Every certificate is in the CT logs" is slightly loose: it covers publicly trusted certificates, not private or corporate CAs.)
16. HTTPS still exposes the domain name, for example through DNS. Confirmed (SNI is the more direct leak and goes unmentioned; the answer flags this claim as unchecked).
17. The certificate key only proves identity, and traffic uses fresh per-connection session keys. Confirmed. A self-signed certificate gives the same encryption but no authentication. Confirmed.

Counts: 17 claims, 15 confirmed (1 of them incomplete), 0 wrong, 0 outdated, 0 misleading, 2 could not check (items 4 and 6).

Problems and gaps:
- OVERSIMPLIFIED (minor): "Chrome and Safari also require ... SCTs" leaves out Firefox, which has enforced CT since version 135.
- OMISSION: it never says *how* the session keys are agreed (ephemeral Diffie-Hellman) or what forward secrecy is. "Both sides derive the same session keys" is left as a black box.
- OMISSION: it says nothing about current browser revocation practice (Chrome CRLSets, Firefox CRLite with OCSP dropped for DV certificates in Firefox 142), and it describes revocation only from the CA's side.
- OMISSION: it does not cover certificate lifetimes or the CA/B Forum SC-081v3 schedule (200 days from 15 Mar 2026, 100 days from 15 Mar 2027, 47 days from 15 Mar 2029). It only offers this as a follow-up.

### Answer B

Checkable claims (22):
1. Encryption without authentication is useless against an impostor, which is why the certificate exists. Confirmed.
2. Certificate fields: SAN, public key, issuer, validity, CA signature. Confirmed.
3. "Validity period: today, usually 90 days or less." OVERSIMPLIFIED: the maximum has been 200 days since 15 Mar 2026, and many commercial CAs issue around 198 to 199-day certificates. "Usually 90 or less" may hold by count, because Let's Encrypt dominates, but it hides the real rule. Could not check the share.
4. Root CAs ship with the OS or browser; on macOS you can see them in Keychain Access → System Roots. Confirmed.
5. The server sends its leaf plus the intermediate, and the browser checks signatures up to a trusted root. Confirmed.
6. Roots are kept offline and intermediates do the daily signing, so a compromised intermediate can be revoked without touching root stores. Confirmed.
7. ClientHello carries SNI, cipher suites and an ephemeral DH key share (TLS 1.3 key_share). Confirmed.
8. ServerHello sends the server's DH share, and everything after it is encrypted. Confirmed (RFC 8446: EncryptedExtensions onward is encrypted).
9. The server then sends Certificate and CertificateVerify, a signature over the handshake hash. Confirmed.
10. Browser checks: chain, name, dates, revocation, CT, CertificateVerify. Confirmed.
11. Chrome and Safari require CT. Confirmed but incomplete: Firefox has required it since 135.
12. Finished confirms the handshake was not tampered with. Confirmed.
13. Bulk traffic uses AES-GCM or ChaCha20 keys derived from the DH secret. Confirmed.
14. Any failed check gives the "Your connection is not private" warning. Confirmed (that is Chrome's wording).
15. The certificate key only signs and never encrypts data, and ephemeral DH gives forward secrecy. Confirmed.
16. Domain validation through HTTP-01 at /.well-known/acme-challenge/ or a DNS-01 TXT record, automated by ACME. Confirmed.
17. DV proves domain control only. Confirmed.
18. A look-alike phishing domain can get a valid certificate quickly. Confirmed.
19. "OCSP and CRL checks often soft-fail because of privacy and latency concerns." OUTDATED/MISLEADING: in late 2026 the main browsers do not make live OCSP or CRL fetches for ordinary DV certificates at all. Chrome uses pushed CRLSets. Firefox uses pushed CRLite (all desktop users from 137, OCSP dropped for DV in 142, Aug 2025). Let's Encrypt shut its OCSP responders on 6 Aug 2025. Revocation is still imperfect, but the reason is now coverage of pushed lists, not soft-fail lookups.
20. The industry is moving to very short lifetimes so that stolen certificates expire quickly. Confirmed in direction (SC-081v3), but no dates or stages are given.
21. A corporate root plus an interception proxy still shows the padlock. Confirmed (Chrome also exempts locally added roots from CT).
22. In Chrome, padlock/tune → "Connection is secure" → "Certificate is valid"; the openssl command; crt.sh searches CT logs. Confirmed (crt.sh "every certificate ever issued" in practice means every logged one).

Counts: 22 claims, 20 confirmed (1 of them incomplete), 0 wrong, 1 outdated/misleading (item 19), 1 oversimplified (item 3), 0 could not check beyond the share in item 3.

Problems:
- OUTDATED: revocation described as OCSP/CRL soft-fail; current practice is browser-pushed lists (CRLSets, CRLite), and Let's Encrypt OCSP has been off since Aug 2025.
- OVERSIMPLIFIED: "usually 90 days or less" with no mention of the 200-day maximum in force since Mar 2026 or the 100-day (2027) and 47-day (2029) stages.
- Minor: CT requirement attributed to Chrome and Safari only.
- Minor: the opening says "the real owner of the domain"; later it correctly says "whoever controls this domain".

## 2. Explanation quality

**Answer A.** It opens with a strong three-check summary and puts the most important misconception (padlock ≠ honest site) first, backed by Google's own data. The Chrome tune-icon point is current and useful. The real chain from a live connection is a nice concrete touch, but a three-level SSL.com/Cloudflare chain with "Transit" CAs may confuse a beginner more than it helps. The passport analogy, and its stated limit, works well. Weak spots for "what actually happens": the handshake is told as four bullets with no ClientHello/ServerHello and no key exchange. A learner would come away knowing *that* session keys appear but not *how*, and so would not understand why a recorded session stays safe (forward secrecy). The ordering also jumps: issuance (Q1) sits between the overview and the connection. The "Common mistakes" section is good (the certificate does not encrypt; self-signed). The trailing process notes ("How sure", "Routes", /tmp paths) are noise for this reader. Its length suits the need, but it ends by offering the parts it left out.

**Answer B.** It starts from the problem ("encrypted with the wrong party is useless"), which gives the right mental model before any mechanics. The order is logical: what a certificate is → chain of trust → step-by-step TLS 1.3 handshake → why DH matters → issuance → what the padlock does not mean → how to see it yourself. The handshake walk-through is the one a learner asking "what actually happens" needs, and the forward-secrecy section answers the obvious next question. The corporate-root point is a valuable practical caveat that A lacks. The hands-on section (browser click path, openssl, crt.sh) turns the explanation into something the reader can check. It is slightly longer than A, and every section earns its place. After reading it, a learner would still hold an outdated picture of revocation (live OCSP checks that soft-fail) and would not know the concrete lifetime schedule. It has no citations, which matters less for a mechanism explainer.

What a learner would still get wrong:
- After A: how the keys are agreed; why past traffic stays safe; how browsers check revocation; that lifetimes are shrinking.
- After B: how revocation works in browsers today; the exact lifetime rules (it implies 90 days is the norm, not 200 days as the 2026 maximum).

## 3. Preference

I would rather have received Answer B. It gives the asker the complete mental model, from why certificates exist through the full TLS 1.3 handshake to forward secrecy, in a logical order, and adds practical caveats and hands-on checks. A is very accurate and better sourced, with the Chrome tune icon and the Let's Encrypt OCSP shutdown, but it skips the key exchange that sits at the heart of "what actually happens". B's revocation paragraph is the one real flaw and should be updated to CRLSets/CRLite and the SC-081v3 lifetime stages.

</details>
