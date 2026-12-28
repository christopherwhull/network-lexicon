# Topology, Architecture & Physical Infrastructure Lexicon

Canonical terms for enterprise network topology patterns, campus/data-center architecture,
physical rack/cabling infrastructure, and topology archetype selection criteria.

---

## 1. Redundancy & Pair Patterns

| Term | Definition | Typical Use |
|------|------------|-------------|
| **Cross-Connected Redundant Pairs** | Two upper redundant devices wired to two lower redundant devices with vertical links and crossing diagonal links (`X`), typically with horizontal peer links (`Port-Channel` or `HA`) between each pair. | Edge Router pair ↔ Core pair; Core pair ↔ Distribution pair; Firewall HA pair ↔ Core pair. |
| **Full-Mesh Quad ($K_4$)** | 4 devices arranged in a square with all 6 possible point-to-point links (4 outer edges + 2 diagonals). | Emphasizing full 6-link connectivity across a 4-node core or routing cluster. |
| **Bowtie / 2×2 Clos** | Two upper devices cross-connected to two lower devices (verticals + crossing `X`) **without** horizontal peer links between the pairs. | Strict L3 Spine-Leaf / ECMP fabric where east-west peer links are intentionally omitted. |
| **Dual-Homed** | A device connected via two independent links to two separate upstream devices (or two circuits to one/two ISPs). | Access switch dual-homed to `DS-01` and `DS-02`; server dual-homed to ToR switch pair. |
| **Multi-Homed** | A site or autonomous system connected to two or more independent service providers (ISPs), usually running eBGP. | Campus with 3 ISPs (`ISP-1`, `ISP-2`, `ISP-3`) or branch with 2 ISPs. |
| **Single-Homed** | A device or site with a single upstream link (no path redundancy). | Small branch with single ISP or non-critical edge endpoint. |
| **Active/Standby (HA)** | Redundant pair where one unit forwards traffic and the second takes over on failure. | ASA / Secure Firewall failover pair; HSRP/VRRP gateway pair; F5 HA pair. |
| **Active/Active (HA)** | Redundant pair where both units actively forward traffic simultaneously (via ECMP, vPC/MLAG, or per-VLAN/per-traffic-group load sharing). | L3 ECMP cores, Nexus vPC pairs, Catalyst StackWise Virtual, F5 active/active traffic groups. |
| **Shared Fate / Single Point of Failure (SPOF)** | A component, power feed, path, or conduit whose single failure disrupts redundant paths. | Highlighted in architecture reviews (e.g., dual ISPs entering via the same street conduit). |
| **N+1 Redundancy** | Provisioning one more device or component (e.g., server, power supply, switch, firewall) than required to carry full load so any single failure leaves service intact. | Redundant servers attached to separate switches; dual PSUs on separate A/B power feeds. |
| **Complexity vs. Availability Trade-Off** | Operational principle that human/configuration errors and software bugs cause more outages than hardware failures; adding intricate HA mechanisms can *decrease* net uptime and slow troubleshooting. | Favor the simplest redundant design that meets the availability SLA; avoid unnecessary protocol layering. |
| **Failover Monitoring Mandate** | Requirement to actively alert on and monitor every automatic failover mechanism; unmonitored failover silently eliminates redundancy while traffic appears normal. | Monitor HSRP/VRRP state changes, LACP member down events, firewall HA status, and routing neighbor flaps. |

---

## 2. Campus & Data Center Architectures

| Term | Definition |
|------|------------|
| **Three-Tier Hierarchical Campus** | Classic Cisco campus model with distinct **Core** (high-speed L3 backbone), **Distribution** (policy, aggregation, L2/L3 boundary, FHRP), and **Access** (endpoint connectivity, PoE, 802.1X) layers. |
| **Collapsed Core** | Campus/branch design that merges the Core and Distribution functions into a single redundant switch pair (`Core/Distro`), feeding Access switches directly. |
| **Spine-Leaf (Clos Fabric)** | Two-stage data center fabric where every **Leaf** switch connects to every **Spine** switch (full bipartite mesh, equal hop count, L3 ECMP), with no leaf-to-leaf or spine-to-spine links. |
| **Super-Spine** | Third fabric tier interconnecting multiple Spine-Leaf pods across a large data center or campus. |
| **Pod / Switch Block** | A self-contained, repeatable unit of switches (e.g. a Distribution pair + its Access switches, or a Spine-Leaf cluster) designed to limit failure domains. |
| **Edge / WAN Edge** | Demarcation layer between internal campus/DC routing and external WAN/Internet/SD-WAN transports (edge routers, cEdges, perimeter firewalls). |
| **DMZ (Demilitarized Zone)** | Isolated security segment sitting between external untrusted networks and internal trusted networks, hosting public-facing services or reverse proxies/ADCs. |
| **East-West vs. North-South Traffic** | **North-South** flows between clients/external networks and the data center/internet; **East-West** flows laterally between servers, workloads, or segments inside the campus/DC. |
| **Underlay vs. Overlay** | **Underlay** is the physical/routed transport network (IP/OSPF/BGP/MPLS/Internet); **Overlay** is the virtualized tunnel layer built on top (IPsec, VXLAN, EVPN, LISP, GRE). |
| **Touchdown Segment** | Dedicated transit VLAN placing one or more external/WAN routers together behind an internal router or firewall control point. Provides a single choke point for ACLs/firewall rules, separates external and internal routing protocols (route filtering/redistribution), enables route summarization, and simplifies operational layout. |
| **Web-Tier DMZ** | Multi-tier Internet-facing DMZ separating presentation (web), application, and database tiers behind strict tier-to-tier access rules so external clients only reach HTTP/HTTPS (TCP 80/443) on the web tier and sensitive data never sits on the web server. Variants: **single multi-legged firewall** (simpler, higher blast radius if compromised), **multiple firewalls** (layered defense, asymmetric/more complex server routing), or **multi-NIC servers** (dedicated backend/management interfaces). Place the load balancer **inside** the perimeter firewall to terminate TLS/SSL and perform single-stage NAT. |
| **Internal Firewall / Parallel Security Zones** | Security architecture placing sensitive internal applications (PCI, HR, finance, IP) or dev/test environments in parallel zones behind internal firewalls attached to the core. Prioritizes access control over perimeter-style VPN/IDS/IPS features; commonly implemented with a virtual firewall per zone (in virtualized environments) or a single multi-interface physical firewall (when throughput allows). |
| **Hub-and-Spoke (Single & Dual Hub)** | Star topology connecting multiple remote sites/areas (spokes) to a central hub with **no direct spoke-to-spoke links**. Single-hub is a SPOF; **dual-hub** adds redundancy. Distinct from most **MPLS WAN** clouds, which look hub-and-spoke visually but actually allow **any-to-any** spoke-to-spoke routing. |
| **Ring Topology (Access Ring & Backbone/Core Ring)** | Three or more switches interconnected in a closed loop, surviving any single device or link failure with minimal cabling. Useful as an **access ring** across physically distant floors/closets (dual-homed back to two core switches) or a **backbone/core ring** when fixed form-factor core switches are more cost-effective than a high-density chassis. |

---

## 3. Facilities, Racks & Cabling

| Term | Definition |
|------|------------|
| **MDF (Main Distribution Frame)** | Primary telecom/equipment room for a building or campus; houses WAN demarc, edge routers, firewalls, core switches, and main fiber backbone terminations. |
| **IDF (Intermediate Distribution Frame)** | Secondary floor or wing wiring closet housing distribution/access switches and horizontal patch panels, linked back to the MDF via riser/backbone cabling. |
| **Demarc / MPOE** | Demarcation Point / Minimum Point of Entry where carrier/ISP responsibility ends and customer-owned cabling/equipment begins. |
| **Meet-Me Room (MMR)** | Shared carrier interconnection room in a colocation or multi-tenant data center. |
| **RU / U (Rack Unit)** | EIA-310 vertical height unit equal to `1.75 in` (`44.45 mm`). Standard racks are `42U`, `45U`, or `48U` (wall/IDF racks `12U`–`24U`), numbered **bottom-to-top** (`U1` at bottom). |
| **19-Inch Rack (EIA-310)** | Standard equipment cabinet/two-post/four-post rack width (`19 in` rail-to-rail outer flange, `17.75 in` usable opening). |
| **ToR / MoR / EoR** | **Top-of-Rack** (access/leaf switch in every cabinet), **Middle-of-Row**, and **End-of-Row** (centralized aggregation switches serving a row of cabinets). |
| **Patch Panel / Fiber Panel (LIU)** | Passive copper (`Cat6`/`Cat6A` RJ45) or fiber Lightguide Interconnect Unit (`LC`/`MPO` cassettes) terminating structured cabling cleanly into rack gear. |
| **Cable Manager** | Horizontal (`1U`/`2U` D-ring or finger duct) or vertical tray routing copper/fiber patch cords without exceeding bend radius. |
| **Blank / Filler Panel** | Solid panel covering empty rack units to prevent hot/cold aisle air recirculation. |
| **PDU (Power Distribution Unit)** | Rack-mounted power strip (`0U` vertical or `1U`/`2U` horizontal), often redundant **A-side / B-side** feeds with metered/switched outlets. |
| **UPS (Uninterruptible Power Supply)** | Battery backup (typically bottom-mounted at `U1`–`U4` for weight stability) bridging utility outage to generator transfer or graceful shutdown. |
| **SMF (OS2) vs. MMF (OM3/OM4/OM5)** | **Single-Mode Fiber** (yellow jacket, `9/125 µm`, long-reach `10 km+`, `LR`/`ER`/`ZR`) vs. **Multi-Mode Fiber** (aqua/violet/lime jacket, `50/125 µm`, short-reach `100–400 m`, `SR`). |
| **Pluggable Optics / Transceivers** | `SFP` (`1G`), `SFP+` (`10G`), `SFP28` (`25G`), `QSFP+` (`40G`), `QSFP28` (`100G`), `QSFP-DD` / `OSFP` (`400G`/`800G`), plus passive/active copper `DAC` (Direct Attach Copper) and `AOC` (Active Optical Cable). |

---

## 4. Topology Archetype Selection Matrix (Use When / Avoid When)

Adapted from Kevin Dooley's *The no-sweat guide to network topology* (Auvik, 2024) for rapid design reviews and architecture selection.

| Archetype | Use When | Avoid When | Key Design Notes |
|-----------|----------|------------|------------------|
| **Single Switch** | Very small office/lab with few devices all within `100 m` of one switch; speed and simplicity matter most. | More devices than fit on one switch, endpoints exceed `100 m` copper distance, or a single-switch outage is unacceptable. | One switch serves access, aggregation, and core simultaneously—fastest and simplest, but a massive SPOF. |
| **Single Switch + Internet** | Small office needing Internet access with minimal hardware footprint. | Large or geographically dispersed sites, rapid expected growth, or hosting public-facing web services (build a proper **DMZ** instead). | **Never put the external Internet connection on a VLAN of an *internal* LAN switch.** (Exception: in Data Centers and redundant Branch Edges, a **dedicated Internet Demarcation Switch** with L2-only outside VLANs, no SVI/routing, and **SPAN/TAP** ports is standard for HA firewall fan-out and external packet capture.) Choose among three internal options: (1) single flat segment behind the FW inside interface; (2) separate VLAN per dedicated FW interface (poor scalability & awkward intra-LAN FW rules); (3) L3 switch routing for internal VLANs with sensitive segments still isolated on FW interfaces (preferred at moderate scale; higher switch cost). |
| **Touchdown Segment** | Connecting one or more WAN routers / external networks into an internal LAN behind a shared security/routing boundary. | Extremely large count of external networks, or very high aggregate WAN bandwidth where the shared segment becomes a congestion bottleneck. | Ideal point for ACLs/firewall inspection, routing-protocol redistribution/filtering, route summarization (faster convergence), and clean physical/logical grouping. |
| **Three-Tier (Classic & Paired-Aggregation)** | Very large corporate/campus networks scaling to thousands (or `100k+`) of endpoints across buildings/floors. | Smaller networks that do not need high port density, or designs requiring many distinct firewall-separated security zones. | Classic three-tier is primarily an L1 scaling model. **Paired-aggregation** treats aggregation switches in redundant pairs with dual uplinks; adding cross-links between paired aggregation switches requires careful STP design to avoid loops. |
| **Web-Tier DMZ** | Exposing Internet-facing services from an untrusted external network to layered backend servers. | Applications touching only trusted internal networks, or monoliths that cannot be separated into tiers. | Never store sensitive data on the web tier—assume it can be compromised. Compare single multi-legged FW (simpler) vs. multi-FW (defense-in-depth, complex server routing). Place the load balancer **inside** the perimeter FW for TLS termination and single-stage NAT. |
| **Hub-and-Spoke** | Connecting geographically dispersed sites or campus wings/tall buildings back to a single central data center. | Heavy spoke-to-spoke traffic (e.g., inter-branch VoIP calls hairpinning through the hub), or when the primary data center is not at the hub. | Use **dual hubs** to eliminate hub SPOF. Remember that MPLS WAN clouds often resemble hub-and-spoke on paper but provide any-to-any spoke routing; flatter triangle/mesh paths improve resilience. |
| **Ring (Access & Backbone/Core)** | Interconnecting switches with redundancy using the fewest possible links, saving costly inter-floor/geographic cabling, or conserving uplink ports when bandwidth is modest. | High switching hop counts (classic STP instability past ~16 hops), or high-bandwidth / real-time voice & video traffic prone to congestion, latency, and jitter on shared backbone links. | Dual-home two different ring members back to two distinct core switches. For backbone/core rings (e.g., fixed form-factor cores separating server switches from access switches), use highest-speed links or LACP bundles and thicker lines on diagrams. |
| **Internal Firewalls (Parallel Zones)** | Protecting sensitive internal data/apps (PCI, finance, HR, proprietary IP) with strict access controls, or isolating dev/test from production. | High east-west/north-south throughput requirements that would exceed economical FW capacity, or heavy traffic between separate secure zones (consider combining into one zone or fronting heavy traffic with a web/app tier). | Note the inverted "inside/outside" semantics: for sensitive internal data, the **secure zone is inside** and corporate LAN is outside; for dev/test isolation, **corporate prod is inside** and dev/test is outside. |
