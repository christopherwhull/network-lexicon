---
name: tls-handshake-diagnostics
description: Diagnoses TLS/SSL handshake failures across certificates, trust stores, mTLS client certificates, network/MTU/proxy interruptions, and cipher/protocol negotiation. Triggers on: "TLS handshake", "SSL error", "bad_certificate", "unknown_ca", "handshake_failure", "protocol_version", "openssl s_client", "mTLS", "cacerts", "intermediate CA", "SNI", "ClientSSL", "ServerSSL".
---

# TLS Handshake Diagnostics

Systematic triage for TLS/SSL connection failures, grouped by failure domain: **Bad Cert**, **Bad Trust**, **Bad Client Cert (mTLS)**, **Bad Connection**, and **Bad Cipher / Protocol**.

---

## 1. Quick Triage Commands

```bash
# Full handshake + certificate chain + TLS state machine
openssl s_client -connect host:443 -servername host -showcerts -state

# Verbose HTTP/TLS client view (shows ALPN, cert subject/SAN, verify result)
curl -vvv https://host/

# Packet capture filter for TLS handshake & alerts
tshark -r capture.pcap -Y "tls.handshake or tls.alert_message"
```

### F5 BIG-IP ClientSSL / ServerSSL Profile Checks

```bash
# Inspect ClientSSL / ServerSSL profile settings (ciphers, options, chain, client-auth)
tmsh list ltm profile client-ssl <profile_name>
tmsh list ltm profile server-ssl <profile_name>

# Live TLS/SSL statistics and handshake errors
tmsh show ltm profile client-ssl <profile_name>
tmsh show ltm profile server-ssl <profile_name>

# Capture with F5 :nnn/:nnnp noise & peer-flow flags
tcpdump -nni 0.0:nnnp -s0 -w /var/tmp/tls_debug.pcap "host <client_ip> and port 443"
```

---

## 2. Failure Domains & Symptoms

### A. Bad Cert (Leaf Certificate Issues)

| Symptom / Error | Root Cause | Verification |
| :--- | :--- | :--- |
| `certificate has expired` / `alert 45 certificate_expired` | `notAfter` is in the past (or client clock is ahead) | `openssl s_client ... \| openssl x509 -noout -dates` |
| `certificate is not yet valid` | `notBefore` is in the future (or client clock is behind / NTP drift) | Check `date -u` on client and server |
| `Hostname mismatch` / `SSL: no alternative certificate subject name matches` | Requested hostname not in Subject Alternative Name (`SAN`); modern clients ignore `CN` | `openssl x509 -noout -ext subjectAltName` |
| `certificate revoked` / `alert 44 certificate_revoked` | Leaf cert is on CRL or OCSP responder returns `revoked` | `openssl s_client -status` (OCSP stapling) |

### B. Bad Trust (Chain & Truststore Issues)

| Symptom / Error | Root Cause | Verification |
| :--- | :--- | :--- |
| `unable to get local issuer certificate` / `Verify return code: 21 (unable to verify the first certificate)` | Server omitted **intermediate CA** cert(s) in `Certificate` message | `openssl s_client -showcerts` shows only 1 cert (depth=0) instead of full chain |
| `self-signed certificate in certificate chain` / `Verify return code: 19` | Root CA is not in client truststore (internal PKI / corporate proxy) | Import root CA into OS truststore or pass `-CAfile` |
| Works in `curl` / browser, fails in Java (`PKIX path building failed`) | Java uses its own `$JAVA_HOME/lib/security/cacerts` instead of the OS truststore | `keytool -list -keystore $JAVA_HOME/lib/security/cacerts` |

> [!TIP]
> On F5 BIG-IP `ClientSSL` profiles, always set `chain` to the intermediate CA bundle (not just `cert` and `key`), or non-browser clients (Java, Go, Python, `curl`) will fail with `unable to get local issuer certificate`.

### C. Bad Client Cert / mTLS

| Symptom / Wire Evidence | Root Cause | Fix |
| :--- | :--- | :--- |
| Server sends `CertificateRequest`, client sends `Certificate` with length `0` (empty) | Client has no matching cert, or client cert's issuer is not in server's `CertificateRequest` `Distinguished Names` list | Verify client keystore/cert and server's `client-cert-ca` / `trusted-ca` bundle |
| `alert 42 bad_certificate` | Client cert failed validation (expired, wrong EKU `clientAuth`, or missing) | Check `Extended Key Usage` includes `TLS Web Client Authentication` |
| `alert 48 unknown_ca` | Server (or client) does not trust the CA that signed the peer's certificate | Add peer's signing/root CA to the verifier's truststore |

### D. Bad Connection (Network, MTU, & Middleboxes)

| Symptom / Wire Evidence | Root Cause | Fix |
| :--- | :--- | :--- |
| TCP `RST` immediately after `ClientHello` or `ServerHello` | Firewall/IPS blocking SNI, TLS version, or policy; or F5 virtual server has no `ClientSSL` / pool member down | Trace RST `TTL` + `MAC` across segments (see `packet-capture-and-tls`) |
| Handshake stalls right after `ServerHello` / `Certificate` (retransmissions, no `ClientKeyExchange` / `Finished`) | **MTU / PMTUD blackhole**: large `Certificate` chain (>1500B) fragmented/dropped with `DF=1` and ICMP `Fragmentation Needed` blocked | Lower interface/tunnel MTU or clamp TCP MSS (`1360`–`1400`) |
| Unexpected Root CA (e.g., corporate proxy / Zscaler / Palo Alto) | TLS-inspecting proxy terminating and re-signing traffic | Expected on corporate egress; breaks cert-pinning apps unless bypassed |

### E. Bad Cipher / Protocol

| Symptom / Wire Evidence | Root Cause | Fix |
| :--- | :--- | :--- |
| `alert 40 handshake_failure` | No overlapping cipher suite, key exchange group (e.g. `x25519` vs `secp256r1`), or signature algorithm | Compare `ClientHello` cipher suites vs server's allowed ciphers (`openssl s_client -cipher ...`) |
| `alert 70 protocol_version` | Client and server share no supported TLS version (e.g., legacy TLS 1.0/1.1 client vs TLS 1.2/1.3-only server) | Upgrade client or check F5 `ClientSSL` `options` (`no-tlsv1`, `no-tlsv1.1`, `no-tlsv1.3`) |
| Wrong cert returned or `alert 112 unrecognized_name` | **SNI missing** (e.g. `openssl s_client -connect IP:443` without `-servername host`, or legacy client) | Always pass `-servername <fqdn>` in `openssl s_client` |
| TLS 1.2 vs 1.3 cipher mismatch | TLS 1.3 uses `TLS_AES_*` / `TLS_CHACHA20_*` (`-ciphersuites` in OpenSSL), while TLS 1.2 uses `-cipher` | Use `-ciphersuites` for TLS 1.3 and `-cipher` for TLS 1.2 |

### F. Quick OpenSSL Connect Test & Self-Signed Certificate

```bash
# 1. Quick TLS connect test (with SNI and full cert chain)
openssl s_client -connect app.example.com:443 -servername app.example.com -showcerts </dev/null

# 2. Create a quick self-signed certificate (for lab / F5 / nginx testing)
openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -sha256 -days 365 -nodes -subj "/CN=app.example.com" -addext "subjectAltName=DNS:app.example.com"
```
