---
name: network-lexicon
description: >
  Master networking skill: the entry point for enterprise network design, configuration,
  troubleshooting, and documentation. Routes to focused sub-skills for switching, ARP, optics,
  OSPF/BGP/MPLS, subnetting, F5, TLS, packet capture, Nmap, QoS, NFS/TCP tuning, timers, IPTV,
  and inventory, and holds the standard terminology, topology selection guide, L1/L2/L3 diagram
  rules, and network-mapping runbook. Use whenever a question or an ongoing conversation turns
  to networking, even if no skill is named, unless a more specific listed skill already covers
  it. Triggers on: "network", "BGP", "OSPF", "VLAN", "subnet", "routing", "load balancer",
  "F5", "TLS handshake", "MTU", "timeout", "packet loss", "can't connect", "what do you call",
  "standard term", "glossary", "touchdown segment", "Layer 3 diagram", "map existing network",
  "which topology".
---

# Network Lexicon Skill

Provides a canonical, engineer-grade vocabulary, topology selection framework, multi-layer
diagramming methodology, and network-mapping runbook for enterprise networking across Cisco
Campus/WAN/SD-WAN/Wireless/Data Center, F5 BIG-IP/ADC, physical rack infrastructure, and
Visio diagram documentation.

## Core Principles

1. **Use precise functional terms in documentation and diagrams.** Prefer unambiguous
   engineering names (for example, **Cross-Connected Redundant Pairs** instead of informal
   visual shorthand like "box with an X" or "bowtie").
2. **Match vendor-native terminology accurately.** Use Cisco IOS-XE / NX-OS / SD-WAN terms
   for Cisco gear and F5 TMOS / rSeries / VELOS terms for F5 ADCs without conflating them.
3. **Keep diagram labels consistent with the lexicon.** Interface abbreviations (`Gi`, `Te`,
   `Hu`, `Po`, `Vl`, `Lo`), hostname prefixes (`RTR`, `CORE`, `DS`, `AS`, `FW`, `WLC`, `AP`,
   `LB`), and RFC 5737 documentation IP ranges follow `references/naming-and-abbreviations.md`.
4. **Extend the lexicon as standards evolve.** When the user adopts a new house term or
   preferred phrasing, append it to the appropriate `references/*.md` file so future docs,
   diagrams, and `cisco-visio` specs stay aligned.
5. **Separate protocol layers and weigh HA complexity.** Draw separate Layer 3, Layer 2,
   and Layer 1 diagrams (plus rare Combined L2/3 views when diagnosing cross-layer
   interactions) rather than crowding everything onto one sheet, and evaluate topology
   choices against HA, security, and operational complexity trade-offs.

## Reference Catalog

Online interactive documentation: `https://christopherwhull.github.io/network-lexicon/` (includes TCP 3-way handshake/`netstat` state machine, FW/LB connection tables, Wireshark TRANSUM & `SSLKEYLOGFILE`, Anycast/Unicast, Multicast/PIM/RP, DSCP/CoS, NTP/NTS/PTP, Keepalives, TTL/DNS cache, F5 `iQuery`, and Unix/Linux/Windows TCP tuning).

Load the specific reference file needed for the current task:

| Reference | Covers |
|-----------|--------|
| [`references/topology-and-architecture.md`](./references/topology-and-architecture.md) | Redundancy & pair patterns (**Cross-Connected Redundant Pairs**, Full-Mesh Quad, Bowtie / Clos, N+1, HA complexity & monitoring), 3-Tier & Collapsed Core campus, Spine-Leaf DC, **Touchdown Segment**, **Web-Tier DMZ**, Internal Firewalls, Hub-and-Spoke, Ring, MDF/IDF/Demarc, EIA-310 racks, cabling & optics, and the **8-Archetype Selection Matrix (Use When / Avoid When)** |
| [`references/protocols-and-routing.md`](./references/protocols-and-routing.md) | L2 switching (VLAN, 802.1Q, Native VLAN hardening, Store-and-Forward vs. Cut-Through, unknown unicast flooding, LACP flow pinning & single-chassis scope, vPC/MLAG, STP 16-hop ceiling), L3 routing (OSPF, BGP, EIGRP, VRF, ECMP, BFD), FHRP (HSRP/VRRP/GLBP + failover alerting), WAN & SD-WAN (TLOC, OMP, overlay/underlay), Wireless (WLC, CAPWAP, PoE), Security & F5 BIG-IP/ADC (single-stage NAT & TLS offload placement) |
| [`references/naming-and-abbreviations.md`](./references/naming-and-abbreviations.md) | Standard Cisco interface abbreviations, device/site naming conventions, RFC 1918 / RFC 5737 / private ASN ranges, and preferred vs. avoided phrasing for documentation |
| [`references/diagram-methodology.md`](./references/diagram-methodology.md) | Multi-layer diagram separation (L3, L2, L1, Combined L2/3), Security Order vs. Traffic-Flow Order, Perpendicular-Axis Convention, overlay diagrams, whiteboard shorthand vs. Visio masters, and direct mapping to `cisco-visio` specs |
| [`references/network-mapping-runbook.md`](./references/network-mapping-runbook.md) | 4-phase discovery runbook for documenting existing networks: L3 core-outward routing crawl, L2 trunk/CDP/LLDP/MAC-table discovery, L1 cabling/patch-panel/cabinet mapping, and handoff to `cisco-visio` specs |
| [`references/subnetting-ipv4-ipv6.md`](./references/subnetting-ipv4-ipv6.md) | IPv4 CIDR/mask/wildcard/VLSM/summarization, IPv6 addressing (GUA/ULA/link-local, /48-/64-/127 planning), special ranges, planning checklist; verify with [`scripts/subnet_calc.py`](./scripts/subnet_calc.py) |
| [`references/ospf.md`](./references/ospf.md) | OSPFv2/v3: areas & LSA types, DR/BDR, adjacency checklist, stub/NSSA, cost/reference-bandwidth, IOS-XE config, verification & troubleshooting |
| [`references/bgp.md`](./references/bgp.md) | eBGP vs. iBGP, route reflectors, next-hop-self, best-path order, local-pref/prepend/MED/communities, IOS-XE config (IPv4/IPv6), policy & security, internet-edge/DC patterns |
| [`references/cisco-commands.md`](./references/cisco-commands.md) | Read-only Cisco (IOS/IOS-XE, NX-OS, IOS-XR) commands for BGP advertised/received routes, policy filters, and OSPF self-originated LSAs |
| [`references/juniper-commands.md`](./references/juniper-commands.md) | Read-only Juniper (Junos) commands for BGP advertising/receive protocol, hidden routes, `test policy`, and OSPF LSAs |
| [`references/diagnosis-playbook.md`](./references/diagnosis-playbook.md) | Decision trees for missing/unexpected route advertisements and Cisco ⇄ Junos command map; pair with [`scripts/route_audit.py`](./scripts/route_audit.py) |
| [`network-discovery`](https://github.com/christopherwhull/network-discovery) *(companion)* | Local IEEE/Nmap MAC → manufacturer OUI cache (`network-discovery/scripts/oui_cache.py`) and Nmap + Net-SNMP discovery wrapper (`network-discovery/scripts/net_discover.py`); local paths are relative to the workspace root |

## Network Skill Tree

For hands-on work, load the focused sub-skill as soon as the user asks for it or the conversation reaches its topic. Load only the ones needed, and load another when the topic shifts. For each one, use the first of these that exists:

1. The skill itself, if it is in the available-skills list.
2. `../<skill-name>/SKILL.md`, the standalone copy beside this folder. Read it as a file; this works even when the skill is switched off.
3. The bundled copy linked below, which can lag behind the standalone copy.

- **Switching & Layer 1**
  - [`catalyst-nexus-switching`](./skills/catalyst-nexus-switching/SKILL.md): Catalyst 9000 and Nexus 9000: vPC, stacking, drops, MAC flapping
  - [`arp-and-gratuitous-arp`](./skills/arp-and-gratuitous-arp/SKILL.md): ARP, gratuitous ARP, proxy ARP, IPv6 NDP
  - [`icmp-redirects-and-cisco`](./skills/icmp-redirects-and-cisco/SKILL.md): ICMP redirects and Cisco interface hardening
  - [`layer1-optics-and-cdp`](./skills/layer1-optics-and-cdp/SKILL.md): Optical power, loss budgets, CDP and LLDP
- **Routing & addressing**
  - [`routing-ospf-bgp-mpls`](./skills/routing-ospf-bgp-mpls/SKILL.md): OSPF, BGP, and MPLS design and checks
  - [`route-advertisements`](./skills/route-advertisements/SKILL.md): Advertised and received routes on Cisco and Junos, with an offline auditor
  - [`ip-addressing-and-subnetting`](./skills/ip-addressing-and-subnetting/SKILL.md): IPv4 and IPv6 subnetting, reserved ranges, calculator
- **Load balancing, TLS & captures**
  - [`f5-bigip-ltm`](./skills/f5-bigip-ltm/SKILL.md): F5 reverse-proxy/full-proxy roles, load balancing, monitors, TCP profiles, SNAT, triage, and TLS negotiation logging; see the [BIG-IQ overview](./docs/f5-bigiq-overview.md), [VIPRION/vCMP upgrade runbook](./docs/f5-viprion-vcmp-upgrade-runbook.md), and [VELOS/F5OS upgrade runbook](./docs/f5-velos-f5os-host-tenant-upgrade-runbook.md)
  - [`tls-handshake-diagnostics`](./skills/tls-handshake-diagnostics/SKILL.md): Certificate, trust, mTLS, and cipher failures
  - [`packet-capture-and-tls`](./skills/packet-capture-and-tls/SKILL.md): tcpdump, Wireshark, TLS decryption, connection tables
  - `wireshark` (standalone only, not bundled): Wireshark and tshark columns, profiles, TRANSUM, display filters
- **Performance & timers**
  - [`qos-buffers-and-telemetry`](./skills/qos-buffers-and-telemetry/SKILL.md): QoS, buffers, NetFlow, syslog, multicast
  - [`nfsv3-and-os-tcp-tuning`](./skills/nfsv3-and-os-tcp-tuning/SKILL.md): NFSv3 low ports, OS TCP and NIC tuning
  - [`timeouts-and-timers`](./skills/timeouts-and-timers/SKILL.md): Default timeouts across protocols and devices
- **Video**
  - [`iptv`](./skills/iptv/SKILL.md): Headends, video multicast, ad splicing, QAM, PON, MoCA
- **Operations & data**
  - [`common-network-skills`](./skills/common-network-skills/SKILL.md): Everyday commands on Cisco, F5, Linux, and Windows
  - `nmap-troubleshooting` (standalone only, not bundled): Port reachability, TLS checks, OS and MAC discovery, subnet scans
  - [`network-audit-and-inventory`](./skills/network-audit-and-inventory/SKILL.md): Inventory, config diffs, CMDB reconciliation
  - [`application-dictionaries`](./skills/application-dictionaries/SKILL.md): Mapping applications to VIPs, ports, and owners
  - [`solarwinds-excel-visio-pipeline`](./skills/solarwinds-excel-visio-pipeline/SKILL.md): Moving data between SolarWinds, Excel, and Visio

## High-Frequency Preferred Terms (Quick Reference)

| Informal / Ambiguous | Preferred Standard Term | Notes |
|----------------------|-------------------------|-------|
| "Box with a cross" / "X between pairs" | **Cross-Connected Redundant Pairs** | 2 upper ↔ 2 lower HA devices with vertical + crossing diagonal uplinks (and optional peer links). Use *Full-Mesh Quad ($K_4$)* when emphasizing all 6 links, or *2×2 Clos / Bowtie* when peer links are absent. |
| "Two uplinks to two switches" | **Dual-Homed** | Single device connected to two upstream devices (e.g. access switch dual-homed to DS-01 & DS-02). |
| "Two ISPs" | **Dual-Homed WAN** / **Multi-Homed WAN** | *Dual-homed* = 2 circuits (single or dual ISP); *Multi-homed* = 2+ independent ISPs (typically eBGP). |
| "Bundled link" / "Bonded ports" | **Port-Channel (EtherChannel / LAG)** | Specify `LACP` (802.3ad) when active negotiation is used; `vPC` (Nexus) or `MEC` (StackWise Virtual) across two chassis. |
| "Virtual gateway" | **FHRP VIP** (`HSRP` / `VRRP` / `GLBP`) | State protocol, group ID, VIP, and Active/Standby priorities. |
| "Wi-Fi box" / "AP" | **WAP** or **Access Point (AP)** | Use `AP` in compact diagram labels (`AP-01`), `WAP` or `Access Point` in prose; always note PoE standard/watts (`802.3at` / `24W PoE`). |
| "Server room" / "Closet" | **MDF** (Main Distribution Frame) / **IDF** (Intermediate Distribution Frame) | Use `MDF` for primary building/campus telecom room and `IDF` for floor/wing closets. |
| "Rack slots" / "Rack height" | **RU** or **U** (EIA-310 Rack Unit, `1.75 in`) | Always number bottom-to-top (`U1` at the bottom, `U42` at the top). |
| "Load balancer VIP" (F5) | **Virtual Server (VS)** + **Pool** / **Pool Members** / **Nodes** | F5 distinguishes *Node* (IP), *Pool Member* (`IP:port`), and *Virtual Server* (listener). |
| "Reverse proxy" / "full proxy" / "load balancer" | **Reverse proxy role** / **full-proxy connection model** / **load-balancing function** | A reverse proxy represents backend services to clients; a load balancer distributes traffic among backends; a full proxy creates independent client-side and server-side transport connections. These terms overlap in common F5 deployments but are not synonyms. |
| "WAN transit VLAN" | **Touchdown Segment** | Dedicated VLAN housing external/WAN routers behind an internal router or firewall control point for ACLs, protocol isolation, and route summarization. |
| "Diagram layout order" | **Security Order** / **Traffic-Flow Order** | *Security Order* places untrusted/Internet at top and most privileged segments at bottom; *Traffic-Flow Order* puts clients on one side and servers on the other. |
| "Mixed L2+L3 drawing" | **Combined Layer 2/3 Diagram** | Rare diagnostic view exposing hidden L2 cascading or HSRP path asymmetry on L2/L3 switches that look redundant on a pure L3 diagram. |
| "One extra spare" | **N+1 Redundancy** | Deploying one more device/component than required so a single failure does not impact availability (most effective across separate switches/power feeds). |

## Workflow When Invoked

1. Identify the domain(s) involved (topology & archetype selection, subnetting/addressing, OSPF, BGP, protocols/routing/switching, SD-WAN, wireless, security, F5, physical/rack, naming, multi-layer diagram methodology, or existing-network mapping).
2. Load the matching sub-skill(s) from the Network Skill Tree, and read the matching reference file(s) under `references/`.
3. Apply the preferred terms, separation rules, and topology trade-offs consistently across any explanation, design doc, JSON spec, or `cisco-visio` diagram output.
4. If the user asks to define or standardize a new term, update the appropriate `references/*.md` file (and `SKILL.md` quick reference if high-frequency) and log the update in `C:\Users\johnsmith\Projects\logger.json`.
