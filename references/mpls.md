# MPLS (Multiprotocol Label Switching)

Label-based forwarding architecture (`RFC 3031`) separating **control plane** (IGP + LDP/BGP/SR) from **data plane** (fast label switching).

---

## 1. Core Concepts

| Term | Definition |
|------|------------|
| **Label (32-bit)** | Inserted between L2 and L3 headers (`20-bit` Label, `3-bit` TC/EXP for QoS, `1-bit` Bottom-of-Stack `S`, `8-bit` TTL). |
| **LSR (Label Switch Router)** | Core **P (Provider)** router that swaps MPLS labels without inspecting IP headers. |
| **LER / PE (Provider Edge)** | Edge router that **pushes** labels on ingress and **pops** labels on egress; terminates customer VRFs/L2VPNs. |
| **CE (Customer Edge)** | Customer router/switch peering with the PE (runs eBGP, OSPF, static, etc.). |
| **LSP (Label Switched Path)** | Unidirectional label-switched tunnel from ingress PE to egress PE. |
| **LFIB (Label Forwarding Information Base)** | Data-plane table mapping `Incoming Label -> Outgoing Label + Next-Hop Interface`. |
| **Push / Swap / Pop** | **Push** (ingress LER adds label), **Swap** (transit P/LSR replaces top label), **Pop** (egress LER removes label). |
| **PHP (Penultimate Hop Popping)** | Second-to-last router pops the outer transport label (implicit null, label `3`) so the egress PE only does a single lookup. |

---

## 2. Label Distribution & Services

| Mechanism | Purpose |
|-----------|---------|
| **LDP (Label Distribution Protocol)** | Distributes transport labels for IGP prefixes (typically `/32` loopbacks) over TCP/UDP `646`. |
| **MPLS L3VPN** | Multi-tenant routed VPNs using **VRFs** on PEs, **RD** (Route Distinguisher, makes overlapping IPv4 prefixes unique), **RT** (Route Target, controls import/export), and **MP-BGP** (`VPNv4`/`VPNv6`) between PEs. |
| **L2VPN (VPWS / VPLS / EVPN)** | Carries Ethernet frames across MPLS: **VPWS** (point-to-point pseudowire), **VPLS** (multipoint emulated LAN), **EVPN** (BGP-based MAC/IP control plane, modern standard). |
| **MPLS-TE / Segment Routing (SR-MPLS)** | Explicit/constrained paths: legacy **RSVP-TE** or modern **SR-MPLS** (source-routed label stack advertised in OSPF/IS-IS). |

---

## 3. Verification (Cisco & Junos)

| Goal | Cisco (IOS-XE / IOS-XR) | Junos |
|------|-------------------------|-------|
| LDP neighbors | `show mpls ldp neighbor` | `show ldp neighbor` |
| Label forwarding table | `show mpls forwarding-table` | `show route table mpls.0` |
| VRF routes | `show ip route vrf <name>` | `show route table <vrf>.inet.0` |
| MP-BGP VPNv4 | `show bgp vpnv4 unicast all summary` | `show bgp summary` |
| LSP ping / trace | `ping mpls ipv4 <lo0>/32` / `traceroute mpls ipv4 <lo0>/32` | `ping mpls ldp <lo0>/32` / `traceroute mpls ldp <lo0>/32` |
