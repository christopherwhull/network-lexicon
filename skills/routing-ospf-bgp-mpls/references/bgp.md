# BGP (eBGP and iBGP)

Path-vector EGP (BGP-4, RFC 4271) over TCP **179**. Multiprotocol extensions (RFC 4760) carry
IPv4, IPv6, VPNv4, EVPN, etc. Examples use documentation ASNs (RFC 5398: `64496-64511`) and
private ASNs (RFC 6996: `64512-65534`, `4200000000-4294967294`); never real customer ASNs/prefixes.

---

## 1. eBGP vs. iBGP

| Aspect | eBGP | iBGP |
|--------|------|------|
| Peers | Different ASNs | Same ASN |
| Admin distance (Cisco) | **20** | **200** |
| Default TTL | 1 (directly connected; use `ebgp-multihop`/`ttl-security` otherwise) | 255 (multi-hop OK) |
| Next hop | Changed to the advertising router's address | **Not changed** by default |
| AS-Path | Local ASN **prepended** | Not modified |
| Loop prevention | Reject a path containing own ASN | **Split horizon**: iBGP-learned routes are not re-advertised to other iBGP peers |
| Peering address | Usually the connected interface | Usually **loopbacks** (`update-source Loopback0`) over the IGP |
| Typical use | ISP/WAN edge, DC fabric (eBGP underlay), inter-AS | Distribute external routes inside an AS, EVPN overlay |

### iBGP Scaling
Because of split horizon, plain iBGP needs a **full mesh** (`n(n-1)/2` sessions). Scale with:
- **Route Reflectors (RR):** clients peer only with RR(s); RRs reflect routes (use redundant RRs with a shared `cluster-id`, **not** in the data path unless intended).
- **Confederations:** split an AS into sub-ASes (rare today).

### iBGP Requirements
- Reachability to peer loopbacks via an IGP ([`ospf.md`](./ospf.md)).
- **`next-hop-self`** on edge routers (or carry external next hops in the IGP) so internal routers can resolve next hops.
- Consistent policy; **synchronization** is obsolete; ensure full IGP coverage of next hops.

---

## 2. Message & State Machine

Messages: **OPEN, UPDATE, KEEPALIVE, NOTIFICATION** (+ ROUTE-REFRESH).
States: `Idle -> Connect -> Active -> OpenSent -> OpenConfirm -> Established`.
Stuck in **Active/Idle**: TCP 179 blocked, wrong neighbor IP/ASN, missing route to peer, ACL/firewall, auth mismatch. Defaults: keepalive 60 s, hold 180 s (tune with **BFD** for fast detection).

---

## 3. Best-Path Selection (Cisco order, first difference wins)

1. Highest **Weight** *(Cisco-local)*
2. Highest **Local Preference** *(AS-wide; default 100)*
3. **Locally originated** (network/aggregate/redistribute)
4. Shortest **AS-Path**
5. Lowest **Origin** (IGP < EGP < incomplete)
6. Lowest **MED** *(compared between paths from the same neighbor AS unless `always-compare-med`)*
7. **eBGP over iBGP**
8. Lowest **IGP metric** to next hop
9. (Multipath/oldest-route tie-breaks) lowest **Router ID**, then shortest cluster-list, then lowest neighbor address

Mnemonic: **W**e **L**ove **O**ranges **A**s **O**ranges **M**ean **E**xcellent **R**ound **I**ce.

| Attribute | Scope | Typical use |
|-----------|-------|-------------|
| **Local Preference** | iBGP (within AS) | Choose **outbound** exit |
| **AS-Path prepending** | Advertised to eBGP peers | Influence **inbound** (de-prefer a path) |
| **MED** | Sent to neighbor AS | Suggest inbound entry among multiple links to one AS |
| **Weight** | Single router | Local override (Cisco proprietary) |
| **Communities** | Transitive tags | Signal policy (`no-export`, `no-advertise`, provider communities, blackhole) |
| **Next-Hop** | per hop | Must be reachable |

Well-known communities: `no-export` (stay in AS/confed), `no-advertise`, `local-AS`.

---

## 4. Cisco IOS-XE Configuration

```text
! eBGP to ISP (documentation ASNs/prefixes)
router bgp 64500
 bgp router-id 10.255.0.1
 bgp log-neighbor-changes
 neighbor 192.0.2.1 remote-as 64496
 neighbor 192.0.2.1 description ISP-1
 neighbor 192.0.2.1 password <key>
 neighbor 192.0.2.1 ttl-security hops 1
 address-family ipv4 unicast
  network 198.51.100.0 mask 255.255.255.0
  neighbor 192.0.2.1 activate
  neighbor 192.0.2.1 prefix-list ISP1-IN in
  neighbor 192.0.2.1 route-map ISP1-OUT out
  neighbor 192.0.2.1 maximum-prefix 1000 80
 exit-address-family
!
! Always originate with a matching discard route so `network` is valid
ip route 198.51.100.0 255.255.255.0 Null0
```

```text
! iBGP via loopbacks with route reflector
router bgp 64500
 neighbor 10.255.0.2 remote-as 64500
 neighbor 10.255.0.2 update-source Loopback0
 address-family ipv4 unicast
  neighbor 10.255.0.2 activate
  neighbor 10.255.0.2 next-hop-self
  neighbor 10.255.0.2 route-reflector-client   ! on the RR only
```

```text
! IPv6 (MP-BGP)
router bgp 64500
 neighbor 2001:db8:ffff::2 remote-as 64496
 address-family ipv6 unicast
  network 2001:db8:100::/48
  neighbor 2001:db8:ffff::2 activate
```

---

## 5. Policy Building Blocks
- **Prefix-list** (match prefixes/lengths), **route-map** (match/set), **AS-path ACL / regex**, **community-list**.
- **Inbound filtering (internet edge):** drop bogons/RFC 1918/own prefixes, enforce max prefix length (`/24` IPv4, `/48` IPv6), prefer customer > peer > transit via local-pref.
- **Outbound:** announce only your aggregates; never become unintended transit between two ISPs (`no-export`/prefix filters).
- **Multihoming patterns:** default-only, partial routes (default + customer prefixes), full table (needs RAM/TCAM sizing).
- **Security:** MD5/TCP-AO auth, GTSM (`ttl-security`), max-prefix limits, RPKI route-origin validation, IRR-based prefix filters, bogon/unallocated filtering.

---

## 6. Verification & Troubleshooting

| Goal | Command |
|------|---------|
| Session summary / state | `show bgp ipv4 unicast summary` (`show ip bgp summary`) |
| Neighbor detail, last error | `show bgp neighbors <ip>` |
| Table / best path | `show bgp ipv4 unicast` / `show bgp ipv4 unicast <prefix>` |
| Advertised / received | `show bgp ipv4 unicast neighbors <ip> advertised-routes` / `received-routes` (needs `soft-reconfiguration inbound`) |
| Policy re-apply | `clear bgp ipv4 unicast <ip> soft in|out` (avoid hard reset) |
| IPv6 | `show bgp ipv6 unicast summary` |

---

## 7. Design Patterns
- **Internet edge:** eBGP to 2+ ISPs, iBGP between edge routers (and into the core via IGP/default), local-pref for exit, prepend/MED/communities for entry. Pairs with **Dual-Homed WAN / Multi-Homed WAN** and **Touchdown Segment**.
- **Data center:** eBGP-only leaf-spine (unique ASN per leaf or per rack, shared spine ASN) with ECMP (`maximum-paths`), or iBGP/EVPN overlay on an OSPF/eBGP underlay.
- **Campus/WAN:** OSPF as IGP, iBGP with RR for service/VRF routes, eBGP at the WAN/cloud edge.
- **SD-WAN interaction:** BGP commonly exchanges service-VPN routes with the LAN/DC; OMP carries them across the overlay.
- **Null Routing (`Null0` / `discard`) Trash Traffic & RTBH:** Drops unwanted/bogon/DDoS traffic in hardware (ASIC/CEF) at line rate with zero CPU impact. Cisco: `ip route 198.51.100.50 255.255.255.255 Null0` (or BGP RTBH community `65535:666`); Junos: `set routing-options static route 198.51.100.50/32 discard`. Always anchor BGP aggregates with a `Null0`/`discard` route to prevent routing loops.

## 8. Diagram & Naming Conventions
- Show ASNs on cloud/router labels (`ISP-1 AS64496`, matching the existing `cisco-visio` sample convention).
- Draw **eBGP** sessions on the WAN/L3 diagram and **iBGP/RR topology** on a separate routing-protocol overlay; note `update-source Loopback0`, RR clients, cluster-id, and policy (`local-pref`/prepend) in `notes` callouts.
