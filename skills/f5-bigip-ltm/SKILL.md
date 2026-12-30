---
name: f5-bigip-ltm
description: F5 BIG-IP LTM load balancing methods, health monitors (healthchecks), TCP profiles (wan-optimized vs lan-optimized vs FastL4), SNAT/AutoMap port limits, persistence, log searches, connection-table triage, HA failover, APM/VPN sessions, and UCS backups. Triggers on: "F5", "BIG-IP", "LTM", "load balancing method", "least connections", "F5 healthcheck", "F5 monitor", "send string", "TCP profile", "tcp-wan-optimized", "tcp-lan-optimized", "FastL4", "SNAT pool", "Action On Service Down", "/var/log/ltm", "monitor status down", "pool member flapping", "port exhaustion", "tmsh", "APM session", "UCS backup".
---

# F5 BIG-IP LTM: Load Balancing, Healthchecks & TCP Profiles

This skill covers the three core LTM building blocks that determine how an F5 BIG-IP behaves under normal load, during backend slowdowns, and during outages: **Load Balancing Methods**, **Health Monitors**, and **TCP Profiles**.

---

## 1. Load Balancing Methods

F5 BIG-IP LTM supports **Static** (ignores server load) and **Dynamic** (tracks real-time connections or response times) load balancing methods, evaluated at either the **Member** (`IP:port`) or **Node** (`IP` across all pools) level:

| Method | Type | Best For | Gotcha / Watch-Out |
| :--- | :--- | :--- | :--- |
| **Round Robin** | Static | Stateless HTTP/REST microservices with uniform hardware | Ignores slow or overloaded members; can pile onto a struggling server. |
| **Ratio (member/node)** | Static | Mixed hardware generations (e.g., 2:1 capacity) | Static weights do not adapt when a member slows down. |
| **Least Connections (member)** | Dynamic | **Default choice** for 3-tier Web/App/JBoss/DB pools with varying request durations | On a brand-new or newly recovered member (`0` connections), F5 can send a sudden burst ("connection tsunami") unless **Slow Ramp Time** (e.g., `60s`) is configured on the pool. |
| **Fastest (application/node)** | Dynamic | Latency-sensitive pools where L7 response time matters | Requires an L7 profile (HTTP); measures outstanding L7 requests, not raw ICMP RTT. |
| **Observed / Predictive** | Dynamic | Dynamic ratio adjustment based on connection counts over time | Harder to predict during sudden traffic shifts; prefer `Least Connections` + `Slow Ramp`. |
| **Least Sessions** | Dynamic | Pools using persistence (tracks persistence table entries, not raw TCP sockets) | Only valid when persistence is enabled. |

---

## 2. Health Monitors (Healthchecks)

A health monitor is the F5's **only** automated mechanism to stop sending traffic to a broken pool member.

### Timing Rule: `3 × Interval + 1`
- Always set **Timeout = (3 × Interval) + 1** (for example, `Interval: 5s`, `Timeout: 16s`).
- Setting `Timeout` equal to `Interval` causes false-positive flapping on a single dropped probe or brief GC pause.

### HTTP / HTTPS `Send String` & `Receive String`
- Always use explicit `HTTP/1.1` with `Host:` and `Connection: Close` so the F5 does not leave `TIME_WAIT` / `CLOSE_WAIT` sockets hanging on the backend:
  ```text
  Send String:    GET /healthz HTTP/1.1\r\nHost: app.example.com\r\nConnection: Close\r\n\r\n
  Receive String: 200 OK
  ```
- **Receive Disable String** (e.g., `MAINTENANCE`): Marks the member *Disabled* (drains existing connections, no new ones) instead of *Down* (hard reset).
- **The `/healthz` Lie:** A shallow `200 OK` from a web server only proves the web daemon is listening—not that JBoss or the Tier 3 Database is reachable. For critical 3-tier apps, use a **deep healthcheck** endpoint that verifies downstream DB/middleware connectivity, or pair it with **Inband (Passive) Monitoring** (`retry` on connection failure).

---

## 3. TCP Profiles (Full Proxy vs. FastL4)

By default, a **Standard Virtual Server** on F5 BIG-IP is a **full TCP proxy**: it terminates the client's TCP connection on the client side and opens a separate TCP connection to the pool member on the server side. This lets you tune each side independently:

| Profile | Side | Key Characteristics |
| :--- | :--- | :--- |
| **`tcp-wan-optimized`** | **Client-Side** (Internet / WAN) | Larger send/receive buffers, **SACK**, **Window Scaling**, **Nagle disabled** (or tuned), **Selective ACK**, and **ABC** to handle high-RTT, lossy WAN links. |
| **`tcp-lan-optimized`** | **Server-Side** (Data Center LAN) | Tighter buffers, fast retransmit, **Delayed ACK** tuned for < 1 ms LAN RTT, and **Zero Window** protection so a slow backend doesn't stall the F5. |
| **`fastL4`** | **Both** (Hardware / ePVA Offload) | **Not** a full proxy—packets are forwarded at L4 without terminating TCP. Ultra-low latency and high throughput, but **no** L7 iRules, HTTP profiles, or independent client/server TCP tuning. |

### Critical TCP Profile Settings
- **Idle Timeout:** Default is **`300` seconds** (5 minutes). Long-lived JBoss/DB/SSH/NFSv3 connections will be silently reset (`TCP RST`) at 300s unless you raise `Idle Timeout` or enable **TCP Keepalive** / application keepalives.
- **Reset On Timeout:** Enabled by default—sends `RST` to both client and server when idle timeout expires.
- **Nagle's Algorithm:** **Disable** (`nagle: disabled`) for interactive APIs, RPC, or small-packet protocols to avoid 40–200 ms delayed-ACK stalls.
- **Deferred Accept:** Holds off allocating server-side state until the client sends its first data payload (mitigates SYN floods).
- **Action On Service Down (Pool Setting):** Set to **`Reselect`** (for stateless/idempotent apps) or **`Reject`** (sends `RST` immediately) instead of `None` (which leaves clients hanging until TCP timeout).
- **SNAT AutoMap vs. SNAT Pool:** `AutoMap` uses the floating self IPs on the egress VLAN, often just one (~64,000 ephemeral ports per address, per backend `IP:port`). High-concurrency VIPs must use a **SNAT Pool** with multiple IPs to avoid ephemeral port exhaustion.

---

## 4. Troubleshooting

Full reference: [`f5-big-ip.html`](../../docs/f5-big-ip.html) (published at `https://christopherwhull.github.io/network-lexicon/f5-big-ip.html`). Read it for SNAT design, `sort` one-liners, APM, and backup details. Defaults and field layouts vary by TMOS version.

### Order of Checks
1. **Logs:** `tail -n 100 /var/log/ltm`
2. **State:** `tmsh show ltm virtual <vs>` and `tmsh show ltm pool <pool> members`
3. **Connection table:** `tmsh show sys connection cs-client-addr <client-ip>`. Is the connection there, and does it have a server side?
4. **Capture both sides:** `tcpdump -nni 0.0:nnnp -s0 -w /var/tmp/case.pcap host <client-ip>`
5. **Resets:** `tmsh show net rst-cause`

### Log Messages to Search For
Lead with the words and mention the code.

| Message text | Code | Meaning |
| :--- | :--- | :--- |
| `monitor status down` | 01070638 | Pool member failed its health monitor |
| `monitor status up` | 01070727 | Pool member recovered |
| `has become unavailable` | 01071682 | Virtual server went down |
| `has become available` | 01071681 | Virtual server came back |
| `Inet port exhaustion` | | SNAT addresses ran out of source ports |

Confirm virtual server status with `tmsh`. F5 bug 1398925 describes these messages reporting a virtual server as available when a parent object has disabled it.

```bash
# Pool members that go down most often (flapping, code 01070638)
grep 'monitor status down' /var/log/ltm | grep -oE 'Pool [^ ]+ member [^ ]+' | sort | uniq -c | sort -rn | head
```

### Symptom to Cause

| Symptom | Likely Cause | Check |
| :--- | :--- | :--- |
| VIP never connects; server shows `SYN_RCVD` | Reply bypasses the F5 | Server's default gateway; enable SNAT |
| Works from outside, fails from the server subnet | Same-subnet traffic without SNAT | Enable SNAT for those clients |
| Pool is green, users time out | Firewall allows the self IP (monitors) but not the SNAT address | Firewall deny logs for the SNAT address |
| Fails intermittently at peak | Port exhaustion | `grep -i "port exhaustion" /var/log/ltm` |
| Breaks after failover | AutoMap used a non-floating self IP | `tmsh list net self address vlan traffic-group` |
| New SNAT setting seems ignored | Existing connections keep the old translation | Test with a new connection |

### High Availability
- Keep the VIP, its SNAT addresses, and the servers' gateway in the same traffic group.
- Health monitors come from each unit's **non-floating** self IP, so firewalls must allow both units.
- Existing connections are lost on failover unless connection mirroring is enabled.

### APM / VPN Sessions
- Every login has an 8-character session ID. Find it with `grep -i "<user>" /var/log/apm`, then grep for the ID to see the whole session.
- Active sessions only: `sessiondump --allkeys | grep "^<sessionid>"` and `tmsh show apm access-info`.

### Backups (UCS)
- A UCS archive contains **private keys**. Encrypt it, copy it off the box, and back up every HA unit.
- `tmsh load sys ucs` **replaces the running configuration**. Use a maintenance window, and add `no-license` on replacement hardware.
