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
