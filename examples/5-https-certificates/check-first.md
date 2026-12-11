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
