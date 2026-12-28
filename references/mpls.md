# MPLS (Multiprotocol Label Switching)

Label-based forwarding architecture (`RFC 3031`) separating **control plane** (IGP + LDP/RSVP/BGP/SR) from **data plane** (fast label switching).

---

## 1. Core Concepts & Two-Label Stack

| Term | Definition |
|------|------------|
| **Label (32-bit)** | Inserted between L2 and L3 headers (`20-bit` Label, `3-bit` TC/EXP for QoS, `1-bit` Bottom-of-Stack `S`, `8-bit` TTL). |
| **FEC (Forwarding Equivalence Class)** | Group of packets forwarded over the same path with the same treatment (e.g., an egress PE `/32` loopback). |
| **LSR (Label Switch Router)** | Core **P (Provider)** router that swaps MPLS labels without inspecting IP headers. |
| **LER / PE (Provider Edge)** | Edge router that **pushes** labels on ingress and **pops** labels on egress; terminates customer VRFs/L2VPNs. |
| **CE (Customer Edge)** | Customer router/switch peering with the PE (runs eBGP, OSPF, static, etc.). |
| **LSP (Label Switched Path)** | Unidirectional label-switched tunnel from ingress PE to egress PE. |
| **LFIB (Label Forwarding Information Base)** | Data-plane table mapping `Incoming Label -> Outgoing Label + Next-Hop Interface`. |
| **Push / Swap / Pop** | **Push** (ingress LER adds label), **Swap** (transit P/LSR replaces top label), **Pop** (egress LER removes label). |
| **PHP (Penultimate Hop Popping)** | Second-to-last router pops the outer transport label (implicit null, label `3`) so the egress PE only does a single lookup. |

**Two-Label Stack (RFC 4364 L3VPN):**
1. **Outer Transport Label:** Steers the packet from ingress PE to egress PE (via LDP, RSVP-TE, or SR-MPLS).
2. **Inner VPN/Service Label:** Identifies the target VRF / customer interface on the egress PE (distributed via MP-BGP).

---

## 2. Label Distribution & Services

| Mechanism | Purpose |
|-----------|---------|
| **LDP (RFC 5036)** | Distributes transport labels for IGP prefixes (typically `/32` loopbacks) over TCP/UDP `646`. |
| **RSVP-TE** | Explicit-path Traffic Engineering with bandwidth reservation, *make-before-break*, and Fast Reroute (FRR). |
| **Segment Routing (SR-MPLS, RFC 8660)** | Eliminates LDP; IGP (OSPF/IS-IS) distributes **Prefix-SIDs** from the **SRGB** (`16000–23999`) for source-routed label stacks. |
| **MPLS L3VPN (RFC 4364)** | Multi-tenant routed VPNs using **VRFs** on PEs, **RD** (Route Distinguisher, makes overlapping IPv4 prefixes unique), **RT** (Route Target, controls import/export), and **MP-BGP** (`VPNv4`/`VPNv6`) between PEs. |
| **Inter-AS L3VPN (Options A/B/C)** | Scales L3VPN across multiple ASes: **Option A** (back-to-back VRF), **Option B** (MP-eBGP VPNv4), **Option C** (multi-hop MP-eBGP + BGP-LU/SR transport). |
| **L2VPN (VPWS / VPLS / EVPN)** | Carries Ethernet frames across MPLS: **VPWS** (point-to-point pseudowire), **VPLS** (multipoint emulated LAN), **EVPN** (BGP-based MAC/IP control plane, modern standard). |

---

## 3. Cisco & Juniper Snippets

```text
! Cisco IOS-XE: LDP + VRF
ip cef
mpls ldp router-id Loopback0 force
mpls label protocol ldp
vrf definition VPN_A
 rd 64500:1
 route-target export 64500:1
 route-target import 64500:1
```

```text
! Juniper Junos: LDP & Segment Routing (IS-IS)
set protocols mpls interface ge-0/0/0.0
set protocols ldp track-igp-metric
set protocols ldp interface ge-0/0/0.0
set protocols isis source-packet-routing srgb start-label 16000
set protocols isis source-packet-routing srgb index-range 8000
```

---

## 4. Verification (Cisco & Junos)

| Goal | Cisco (IOS-XE / IOS-XR) | Junos |
|------|-------------------------|-------|
| LDP neighbors / DB | `show mpls ldp neighbor` | `show ldp neighbor` / `show ldp database` |
| Label forwarding table | `show mpls forwarding-table` | `show route table mpls.0` / `show route table inet.3` |
| VRF routes | `show ip route vrf <name>` | `show route table <vrf>.inet.0` |
| MP-BGP VPNv4 | `show bgp vpnv4 unicast all summary` | `show bgp summary` |
| LSP ping / trace | `ping mpls ipv4 <lo0>/32` / `traceroute mpls ipv4 <lo0>/32` | `ping mpls ldp <lo0>/32` / `traceroute mpls ldp <lo0>/32` |

---

## 5. Public References

- **IETF RFC 3031** — *Multiprotocol Label Switching Architecture* (`https://datatracker.ietf.org/doc/html/rfc3031`)
- **IETF RFC 4364** — *BGP/MPLS IP Virtual Private Networks (VPNs)* (`https://datatracker.ietf.org/doc/html/rfc4364`)
- **IETF RFC 5036** — *LDP Specification* (`https://datatracker.ietf.org/doc/html/rfc5036`)
- **IETF RFC 8660 / 8665 / 8666** — *Segment Routing with the MPLS Data Plane (SR-MPLS) & OSPF/IS-IS Extensions* (`https://datatracker.ietf.org/doc/html/rfc8660`)
- **Cisco** — *MPLS Layer 3 VPNs Configuration Guide* (`https://www.cisco.com`)
- **Juniper** — *Junos OS MPLS Applications User Guide* (`https://www.juniper.net/documentation/`)
