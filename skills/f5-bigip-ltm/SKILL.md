---
name: f5-bigip-ltm
description: F5 BIG-IP LTM reverse-proxy and full-proxy behavior, load balancing methods, health monitors (healthchecks), TCP profiles (wan-optimized vs lan-optimized vs FastL4), SNAT/AutoMap port limits, persistence, log searches, connection-table triage, HA failover, APM/VPN sessions, and UCS backups. Triggers on: "F5", "BIG-IP", "LTM", "reverse proxy", "full proxy", "load balancing method", "least connections", "F5 healthcheck", "F5 monitor", "send string", "TCP profile", "tcp-wan-optimized", "tcp-lan-optimized", "FastL4", "SNAT pool", "Action On Service Down", "/var/log/ltm", "monitor status down", "pool member flapping", "port exhaustion", "tmsh", "APM session", "UCS backup".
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
- **Dependency & Response-Time (`RT`) Diagnostic Page:** At very little programmatic and CPU cost, every app should expose a lightweight status/healthcheck page (e.g., `/healthz` or `/status`) that lists **every downstream dependency** and its **response time (`RT` in ms)**—for example: `{"status":"OK","deps":{"db_oracle":{"status":"UP","rt_ms":4.2},"ldap_ad":{"status":"UP","rt_ms":1.8},"nfsv4_mount":{"status":"UP","rt_ms":0.9}}}`. This turns F5 healthchecks and browser/curl triage into instant cross-tier fault isolation.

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

### TLS Negotiation Logger

Use handshake events to inventory what each connection actually negotiated. This is observation only; it does not block or change TLS settings.

```tcl
when CLIENTSSL_HANDSHAKE {
    log local0. "TLS side=client vip=[virtual name] peer=[IP::client_addr]:[TCP::client_port] version=[SSL::cipher version] cipher=[SSL::cipher name] bits=[SSL::cipher bits]"
}

when SERVERSSL_HANDSHAKE {
    log local0. "TLS side=server vip=[virtual name] member=[IP::server_addr]:[TCP::server_port] version=[SSL::cipher version] cipher=[SSL::cipher name] bits=[SSL::cipher bits]"
}
```

`CLIENTSSL_HANDSHAKE` reports the client-to-BIG-IP leg and needs a Client SSL profile. `SERVERSSL_HANDSHAKE` reports the BIG-IP-to-member leg and needs a Server SSL profile. A pass-through connection has no terminated TLS handshake to report. The log shows negotiated values, not the client's full offered cipher list; failed handshakes also have no negotiated cipher. `bits` is the cipher's secret-bit count, not a complete security-strength or compliance verdict. For TLS 1.3, the cipher suite name does not identify the negotiated key-exchange group or certificate signature algorithm. One line is emitted per completed handshake, so export `local0` to central logging for a measured inventory window and scope the iRule to relevant virtual servers. Do not add `SSL::tls13_secret` or session-secret logging.

**PCI history and what to measure:** In September 2019, the PCI Secure Software Standard v1.0 report template's 6.2.d test asked assessors to verify that all ingress and egress methods enforce a secure TLS version with endpoint authentication before sensitive data is transmitted. It did not establish a permanent cipher-suite allowlist. PCI DSS v3.2.1 had already moved the SSL/early-TLS deadline to June 30, 2018, with a narrow Appendix A2 allowance for qualifying POS/POI endpoints. Current PCI SSC FAQ 1491 says PCI DSS does not prescribe a TLS version; it requires strong cryptography and appropriate key exchange, cipher, and authentication choices, and expects strongest suites to be preferred. Treat the logger as evidence for your organization's current approved-cipher policy and trend review, not as a compliance verdict by itself.

References: F5 [`SSL::cipher`](https://clouddocs.f5.com/api/irules/SSL__cipher.html), [`CLIENTSSL_HANDSHAKE`](https://clouddocs.f5.com/api/irules/CLIENTSSL_HANDSHAKE.html), and [server-side SSL events](https://clouddocs.f5.com/api/irules/SSL.html); [RFC 8446, TLS 1.3 cipher suite definition](https://www.rfc-editor.org/rfc/rfc8446#section-4.1.1); PCI SSC [September 2019 Secure Software ROV template](https://listings.pcisecuritystandards.org/documents/PCI-Secure-Software-v1_0-ROV-Template-r1_0.pdf), [PCI DSS v3.2.1 release history](https://www.pcisecuritystandards.org/pdfs/PCI-DSS-3.2.1-Release.pdf), and [FAQ 1491 on TLS and strong cryptography](https://www.pcisecuritystandards.org/faqs/1491/).

## 4. Reverse Proxy Role vs. Full-Proxy Mechanics

A **reverse proxy** is defined by its position and role: it accepts client requests on behalf of one or more backend services and returns the backend responses to the client. It is the application’s client-facing endpoint. A reverse proxy can front a single server; distributing traffic across multiple servers is a **load-balancing function**, not the definition of a reverse proxy.

Keep these terms distinct:

| Term | Describes | F5 BIG-IP example |
| :--- | :--- | :--- |
| **Reverse proxy** | Where the intermediary sits and whose service it represents | A client connects to a public-facing Virtual Server (VIP), which represents an application pool. |
| **Load balancer** | The function that selects a backend from multiple eligible servers | LTM selects a healthy pool member according to the pool’s load-balancing method. |
| **Full proxy** | How transport connections are handled | A Standard Virtual Server terminates the client-side TCP connection and creates an independent server-side TCP connection. |

In a common BIG-IP application flow, the Standard Virtual Server is both a **reverse proxy** and a **full proxy**:

```text
Client -- TCP/TLS --> Virtual Server (VIP) / TMM -- TCP or TLS --> Pool Member
Client <-- response -- Virtual Server (VIP) / TMM <-- response -- Pool Member
```

- A **Client SSL** profile handles client-side TLS. A **Server SSL** profile can create a separate TLS session to the pool member. The two sessions can use different certificates, protocol settings, and cipher policies.
- HTTP profiles, local traffic policies, iRules, persistence, and a WAF can add application-aware routing or security. These functions apply only when the corresponding features are configured.
- **SNAT is not what makes a device a reverse proxy.** SNAT changes the source address on the server-side connection and helps ensure the pool member’s reply returns through BIG-IP. Without SNAT, the backend routing must still send the reply through BIG-IP.
- A reverse proxy does not by itself prevent clients from reaching backend addresses directly. Use network controls to restrict backend access to approved proxy paths.
- A FastL4 virtual server is not the Standard Virtual Server’s two-stack full-proxy model and does not provide the same HTTP-aware behavior. Select the virtual-server type and profiles based on the functions the application needs.

For packet and connection-table analysis, treat the client-side and server-side 4-tuples as separate flows. TCP sequence numbers and other transport details do not carry across the proxy. Use `tmsh show sys connection` and a capture on the relevant sides to correlate them.

### Trade-offs and Failure Modes

- **Centralized dependency:** If clients can reach an application only through one proxy/VIP, that data path and its capacity become critical dependencies. A single appliance can be a single point of failure. An HA pair reduces appliance-failure risk, but adds dependencies on failover, config synchronization, traffic-group ownership, and (when used) the mirroring path. HA does not remove shared network, bad-policy, or capacity failures.
- **Persistence couples routing to proxy state:** BIG-IP persistence can keep a client mapped to a pool member. If that mapping is lost or changes during failover, a client may land on a different member. If the application keeps user session data only in one member’s local memory, the user session may break. Prefer stateless applications or a shared application session store where possible; use the required persistence method when affinity is part of the app design.
- **Proxy state is not application state:** Connection mirroring can preserve selected transport flows, and persistence mirroring can preserve selected BIG-IP mappings. Neither replicates the application’s own session database or in-memory user state. Plan and test those layers separately.
- **Mirroring has a cost:** Connection mirroring can add CPU and network load. Mirror the flows that need continuity, size and isolate the mirror path, and test failover under realistic load. Persistence records and active TCP connections are different kinds of state.
- **Extra processing and visibility changes:** A full proxy adds a hop and consumes resources for connection handling, TLS, and any inspection or rewriting. SNAT also makes the backend see a BIG-IP source address; preserve client identity only through a controlled, trusted mechanism such as a sanitized `X-Forwarded-For` header.
- **Forwarded-header trust:** `X-Forwarded-For` and `Forwarded` are client-supplied unless the proxy strips/rebuilds them and the backend trusts only known proxy hops. Do not use an untrusted header for authorization or audit attribution.
- **Parser disagreement:** If the proxy and backend parse message boundaries differently, request smuggling or desynchronization can bypass routing/security assumptions. Keep HTTP parsing behavior aligned and test the whole proxy-to-origin path.
- **Routing exposure:** A proxy that accepts arbitrary destinations can become an open forward proxy; host-based or user-controlled routing can also expose internal services. Restrict destinations and validate routing inputs.

### Persistence: Source Address vs. Cookie vs. Custom Key

Persistence is BIG-IP's mapping from a persistence key to a pool member. It provides affinity; it does not copy application session data between members. Choose a key that is stable for the client/session and that the BIG-IP can observe reliably.

| Method | Key and layer | Advantages | Trade-offs | Typical fit |
| :--- | :--- | :--- | :--- | :--- |
| **Source Address Affinity** | Client source IP (or configured network mask); L3/L4 | No HTTP profile or application changes; works for TCP and UDP | Many users behind NAT, carrier gateways, or an upstream proxy can collapse to one key and overload one member. Client IP changes can break affinity; SNAT/XFF does not automatically change the BIG-IP source-address persistence key. | Non-HTTP protocols or environments where source addresses represent a suitably small/stable client population. |
| **Cookie** | HTTP cookie; L7 | Usually distinguishes browser sessions even when users share a NAT address; BIG-IP can insert a member-selection cookie or use an application cookie | Requires HTTP visibility (and TLS termination for HTTPS inspection). Clients that reject/clear cookies lose affinity. Cookie persistence can appear ignored when multiple clients share a keep-alive connection unless request-level processing such as OneConnect is configured appropriately. | Browser applications where cookies are supported and a stable per-session key is available. |
| **Custom / Universal (example: JSON `sessionId`)** | Application value extracted from HTTP; L7 | Can align persistence with the app's own session identifier across IP changes and proxy layers | Requires a reliable extraction rule and HTTP visibility. JSON may be split across TCP segments or use chunked bodies; body inspection needs buffering/limits and can add CPU/latency. Missing, malformed, reused, or attacker-controlled identifiers need explicit handling. Avoid PII/secrets as keys; prefer an opaque app-issued ID. | An app already provides a stable identifier and the standard source/cookie keys do not meet its affinity requirement. |

For a JSON body key, a Universal persistence iRule can extract and validate the identifier, then use `persist uie $session_id`; this is a design sketch, not a drop-in rule. Confirm request-body collection, size limits, parsing behavior, timeout, and fallback before deployment. Universal persistence stores the key value; hash persistence stores a hash of the selected data and may be preferable when the raw value should not be the persistence record. Do not treat arbitrary JSON fields such as a user-supplied `userId` as a trusted session key.

**OneConnect interaction:** Persistence and OneConnect solve different problems. Persistence selects/retains a pool member for a key; OneConnect pools and reuses idle server-side TCP connections between HTTP requests. Without OneConnect, BIG-IP commonly makes the selection at the start of a client TCP connection, so later keep-alive requests can retain that connection's member even if their cookie differs. OneConnect enables request-level server-side detachment/reuse, but its source mask controls which clients can share eligible server-side connections. A broad mask can allow cross-client reuse; with SNAT, the mask is applied to the translated source. Test cookie/custom persistence, OneConnect, SNAT, and keep-alive together, and verify actual member selection and backend identity logs.

### Force a Fresh Member Choice After a Code Release

For Universal persistence, include a deployment generation in the key. Keep the current generation in a BIG-IP string data group and update that value as part of the release. Existing records use the old key and no longer match; the next request creates a record under the new key after load balancing chooses a member. Old records age out according to the persistence timeout.

Example data group (update `active` from the release process):

```text
ltm data-group internal /Common/app_deploy_generation {
    records {
        active { data "release-42" }
    }
    type string
}
```

After the release is ready across the intended pool, update the record (for example, to `release-43`):

```bash
tmsh modify /ltm data-group internal /Common/app_deploy_generation records modify { active { data "release-43" } }
```

Example iRule (replace `APPSESSION` with a validated, opaque app session cookie name and attach an appropriate Universal persistence profile):

```tcl
when HTTP_REQUEST {
    set generation [class lookup active /Common/app_deploy_generation]

    if { $generation eq "" || ![HTTP::cookie exists "APPSESSION"] } {
        persist none
        return
    }

    set session_id [HTTP::cookie value "APPSESSION"]
    if { $session_id eq "" } {
        persist none
        return
    }

    # New generation means a new key and a fresh pool-member selection.
    persist uie "${generation}:${session_id}" 1800
    log local0. "App persistence uses deployment generation=$generation; session key redacted"
}
```

This is a new-key strategy, not a global table flush. It does not migrate or recreate app session data: if session state exists only in the old member's memory, the user's session can still fail after reselection. Use a shared session store or an app-supported reauthentication/recovery path. Make sure the release generation represents the pool's intended code generation; a mixed-version rolling deployment needs a deliberate rollout policy. Test with the actual persistence profile, OneConnect, and keep-alive behavior before production.

Syntax references: F5 [`persist`](https://clouddocs.f5.com/api/irules/persist.html), [`class`](https://clouddocs.f5.com/api/irules/class.html), and [internal data-group TMSH reference](https://clouddocs.f5.com/cli/tmsh-reference/latest/modules/ltm/ltm_data-group_internal.html).

### Connection and Persistence Mirroring

- **Connection mirroring** copies selected connection/flow state to the standby; **persistence mirroring** copies persistence records. They are separate settings/scopes and neither mirrors application memory or an external session store.
- Mirroring adds CPU, memory, and network work. Prioritize flows whose interruption is costly, size and isolate the mirror path for high volume, and test failover on the deployed TMOS/platform. Short-lived HTTP clients may recover by reconnecting; long-lived sessions may benefit more. Do not promise seamless failover solely because mirroring is enabled.
- After failover, validate established flows, persistence records, app session continuity, and client retry behavior separately.

### OneConnect

- OneConnect can reuse idle server-side connections for subsequent HTTP requests, reducing backend TCP connection churn. It is most useful with an HTTP profile and request-level load balancing needs; it changes what connection counts and server-side captures mean.
- `Source Prefix Length`/source mask determines which source addresses may reuse a pooled connection. A broad mask such as `0.0.0.0` allows a wider reuse group; a `/32` narrows eligibility to the source address. With SNAT, BIG-IP applies this decision to the translated source address, so clients may share the SNAT address.
- Without SNAT, a reused server-side connection can retain the source address from the client that originally created it. Do not assume backend socket source IP identifies every later HTTP requester; use a sanitized, trusted client-identity header where needed. SNAT also has ephemeral-port capacity implications.
- Reuse can affect apparent pool distribution, and persistence/keep-alive can make behavior look sticky. Review the OneConnect profile's source mask, idle/max-age/reuse limits, persistence profile, and pool method as one design.

F5 references: [Reverse Proxy glossary](https://www.f5.com/glossary/reverse-proxy), [BIG-IP persistence methods](https://my.f5.com/manage/s/article/K26898044), [OneConnect profile behavior](https://my.f5.com/manage/s/article/K7208), [OneConnect distribution effects](https://my.f5.com/manage/s/article/K2055), and [connection/persistence mirroring](https://my.f5.com/manage/s/article/K84303332). Independent references: [RFC 7239 Forwarded](https://www.rfc-editor.org/rfc/rfc7239), [MDN X-Forwarded-For security guidance](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For), [OWASP proxy/parser mismatch testing](https://owasp.github.io/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/01-Information_Gathering/10-Map_Application_Architecture), and [Apache mod_proxy warning](https://httpd.apache.org/docs/2.4/mod/mod_proxy.html). See the [network-lexicon reverse-proxy and full-proxy guide](../../docs/f5-client-vs-server-side.html#reverse-proxy-role) for the role comparison, paired-flow diagram, and capture workflow.

---

## 5. Troubleshooting

Full reference: [`f5-big-ip.html`](../../docs/f5-big-ip.html) (published at `https://christopherwhull.github.io/network-lexicon/f5-big-ip.html`). Read it for SNAT design, `sort` one-liners, APM, and backup details. Defaults and field layouts vary by TMOS version.

### Order of Checks
1. **Logs:** `tail -n 100 /var/log/ltm`
2. **State:** `tmsh show ltm virtual <vs>` and `tmsh show ltm pool <pool> members`
3. **Connection table:** `tmsh show sys connection cs-client-addr <client-ip>`. Is the connection there, and does it have a server side?
4. **Capture both sides:** `tcpdump -nni 0.0:nnnp -s0 -w /var/tmp/case.pcap host <client-ip>`
5. **Resets:** `tmsh show net rst-cause`

### Persistence Command Reference

Run these from the BIG-IP TMSH shell. Replace the examples with the full partition paths used on the device.

```bash
# See which persistence profiles are attached to a virtual server
tmsh list /ltm virtual /Common/<virtual-server>

# Inspect a profile's settings (choose the profile type in use)
tmsh list /ltm persistence source-addr /Common/<profile>
tmsh list /ltm persistence cookie /Common/<profile>
tmsh list /ltm persistence universal /Common/<profile>

# Show all current persistence records (runtime state)
tmsh show /ltm persistence persist-records

# Narrow records to a client or virtual server
tmsh show /ltm persistence persist-records client-addr <client-ip>
tmsh show /ltm persistence persist-records virtual /Common/<virtual-server>

# Filter by persistence type, pool, or selected member
tmsh show /ltm persistence persist-records mode source-address
tmsh show /ltm persistence persist-records pool /Common/<pool>
tmsh show /ltm persistence persist-records node-addr <member-ip> node-port <port>

# Inspect detailed fields when the normal output is insufficient
tmsh show /ltm persistence persist-records all-properties

# Check active flows separately; this is not the persistence table
tmsh show /sys connection cs-client-addr <client-ip>
```

Start with the virtual server configuration, then query runtime records for the client and virtual server. A configured profile does not prove a record was created: generate a request that should persist, then check again. For a custom/Universal key, filter with `mode universal key <key>` if the key is known. Treat `delete /ltm persistence persist-records ...` as a targeted state change; it removes live mappings and can send subsequent requests to a different member. Avoid clearing all records during diagnosis.

### Cookie Munger and Header Exchange Logging

Use a temporary, narrowly scoped iRule to see the request/response header exchange and make one explicit cookie change. This example rewrites only the `AppCookie` domain and path on responses. It logs header names, selected non-secret fields, cookie names, and the changed cookie attributes; it never logs cookie values or complete `Set-Cookie` headers.

```tcl
when HTTP_REQUEST {
    # Header names only: do not dump Cookie or Authorization values.
    log local0. "HDR request client=[IP::client_addr] method=[HTTP::method] host=[HTTP::host] path=[HTTP::path] names=[HTTP::header names] cookie_names=[HTTP::cookie names]"
}

when HTTP_RESPONSE {
    set cookie_name "AppCookie"

    # Names only, before BIG-IP sends the response to the browser.
    log local0. "HDR response client=[IP::client_addr] status=[HTTP::status] names=[HTTP::header names] cookie_names=[HTTP::cookie names]"

    if { [HTTP::cookie exists $cookie_name] } {
        log local0. "COOKIE before name=$cookie_name domain=[HTTP::cookie domain $cookie_name] path=[HTTP::cookie path $cookie_name]"

        # Example munger: scope this cookie for the public application host.
        HTTP::cookie domain $cookie_name ".app.example.com"
        HTTP::cookie path $cookie_name "/"

        log local0. "COOKIE after name=$cookie_name domain=[HTTP::cookie domain $cookie_name] path=[HTTP::cookie path $cookie_name]"
    }
}
```

This requires an HTTP profile; HTTPS must be terminated on BIG-IP for the client-side HTTP headers to be inspected. Change the cookie name/domain/path to match the application, or remove the mutation if no rewrite is needed. `HTTP_REQUEST` runs after BIG-IP parses the client request headers. `HTTP_RESPONSE` runs after it parses the server response headers and before that response is sent client-side. Attach the rule only to a test or narrowly scoped virtual server and remove it after diagnosis; even metadata logging adds load and can expose host/path information.

**Compare both views:**
1. On BIG-IP, watch `tail -f /var/log/ltm` and filter for `HDR` or `COOKIE`. Match the client address, host, path, status, and time. Request logs show what BIG-IP parsed from the browser; response logs show what BIG-IP parsed and the resulting attributes for the munged cookie.
2. In Chrome/Edge DevTools, open **Network**, enable **Preserve log**, clear the list, reproduce the request, select it, and inspect **Headers**. Compare **Request Headers** (`Cookie`) with **Response Headers** (`Set-Cookie`). Check the **Cookies** tab for blocked-cookie reasons. DevTools shows the client-facing exchange, not the separate BIG-IP-to-pool-member leg.
3. For the backend-side exchange, inspect backend request logs or take a controlled server-side capture. If BIG-IP uses TLS to the pool, a packet capture will not show HTTP headers unless that leg is decrypted in an authorized diagnostic workflow.

Do not log full `Cookie` or `Set-Cookie` values in production: they can contain session identifiers. Also avoid logging `Authorization`, query strings, or unrestricted header values. See F5's [`HTTP::cookie`](https://clouddocs.f5.com/api/irules/HTTP__cookie.html), [`HTTP_REQUEST`](https://clouddocs.f5.com/api/irules/HTTP_REQUEST.html), and [`HTTP_RESPONSE`](https://clouddocs.f5.com/api/irules/HTTP_RESPONSE.html) references.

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
