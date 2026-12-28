# NTP, Keepalives, TTL & F5 `iQuery`

## 1. NTP (`pool.ntp.org`), Anycast Time & Successor Protocols
- **`pool.ntp.org`:** Volunteer Stratum 1/2 cluster using **GeoDNS** (short-TTL nearby unicast IPs) rather than one global Anycast VIP, avoiding BGP route-flap jitter. (`time.cloudflare.com` and `time.google.com` use true Anycast VIPs.)
- **NTPv4 (RFC 5905, UDP `123`):** Stratum `0–15`, `T1–T4` offset/delay math.
- **Successors:** **NTS** (RFC 8915: TLS 1.3 on TCP `4460` + AEAD NTP on UDP `123`), **PTP** (IEEE 1588v2: sub-microsecond hardware timestamping on UDP `319/320` or L2 `0x88F7`), **Roughtime**.

## 2. Keepalives Across Every Layer
- **TCP Keepalive:** `2 hr` idle default (`SO_KEEPALIVE`); detects dead peers / refreshes FW state.
- **HTTP Keep-Alive:** Reuses one TCP socket across requests.
- **BGP Keepalive:** `60s / 180s` hold over TCP `179`.
- **GRE Keepalive:** `keepalive 10 3` brings `Tunnel0` down if return path fails.
- **IPsec DPD:** On-demand `R-U-THERE` when idle.
- **F5 Monitors & Idle Timeout:** Health probes (`5s/16s`) + profile idle timeout (`300s`).
- **BFD (RFC 5880):** Sub-second UDP `3784` paired with OSPF/BGP/static/SD-WAN.

## 3. TTL & DNS Cache Flushing (`webdig`)
- **IP Packet TTL:** `64` (Linux/macOS/Junos), `128` (Windows), `255` (Cisco).
- **Flush DNS:** Windows `ipconfig /flushdns`, macOS `sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder`, Linux `resolvectl flush-caches`, Chrome `chrome://net-internals/#dns`.
- **`webdig`:** External browser-based `dig` (`https://toolbox.googleapps.com/apps/dig/`, `https://www.digwebinterface.com/`) for Split-Horizon, DNSSEC, and GeoDNS/Anycast checks.

## 4. F5 `iQuery` (TCP `4353`)
- TLS-authenticated control plane between **BIG-IP DNS (GTM)** and **BIG-IP LTM** (`bigip_add`, `tmsh show gtm iquery`, `iqdump <ltm-self-ip>`). Blocked TCP `4353` or expired device certs cause GTM to mark LTM Virtual Servers unknown/down.
