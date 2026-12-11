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
