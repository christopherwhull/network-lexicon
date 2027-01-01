# Protocols, Routing, Wireless, Security & F5 ADC Lexicon

Canonical terms across Layer 2, Layer 3, FHRP, WAN/SD-WAN, Wireless, Security, and F5 BIG-IP.

---

## 1. Layer 2 Switching

| Term | Definition |
|------|------------|
| **VLAN (Virtual LAN)** | Logical Layer 2 broadcast domain (`1–4094`, IEEE 802.1Q). |
| **Access Port** | Switch port carrying untagged frames for a single data VLAN (plus an optional tagged voice VLAN). |
| **Trunk Port (802.1Q)** | Switch-to-switch or switch-to-router link carrying tagged traffic for multiple VLANs; one VLAN may be designated the **Native VLAN** (untagged). |
| **SVI (Switched Virtual Interface)** | Virtual Layer 3 routed interface (`interface Vlan<id>`) acting as the default gateway for a VLAN on an L3 switch. |
| **Routed Port** | Physical switch port configured with `no switchport` and an IP address (pure L3 point-to-point link, often `/30` or `/31`). |
| **Port-Channel / EtherChannel / LAG** | Logical aggregation of multiple physical links into a single higher-bandwidth, redundant bundle using **LACP** (IEEE 802.3ad / 802.1AX, standard) or Cisco **PAgP**. |
| **MLAG / vPC / MEC** | Multi-chassis Link Aggregation letting a downstream device bundle links across two independent upstream switches: Cisco Nexus **vPC** (Virtual Port Channel), Catalyst **StackWise Virtual (MEC)**, or generic **MLAG**. |
| **STP / RSTP / MSTP** | Spanning Tree Protocol (`802.1D`), Rapid STP (`802.1w`, Cisco Rapid-PVST+), and Multiple STP (`802.1s`) — loop prevention for L2 topologies. Key safeguards: **Root Guard**, **BPDU Guard**, **Loop Guard**, **PortFast**. |
| **CDP / LLDP** | Cisco Discovery Protocol (Cisco proprietary) and Link Layer Discovery Protocol (`802.1AB`, vendor-neutral) for L2 neighbor discovery. |
| **Store-and-Forward vs. Cut-Through Switching** | **Store-and-forward** buffers the entire Ethernet frame and checks for errors before forwarding (can drop bad frames); **cut-through** begins forwarding as soon as the destination header is read (lower latency, cannot drop errored frames mid-flight). |
| **Unknown Unicast Flooding & Broadcast Domains** | Frames destined for MAC addresses not yet in the switch CAM/MAC table (**unknown unicast**) and broadcasts (`FF:FF:FF:FF:FF:FF`, e.g., ARP/DHCP in IPv4) are flooded to every port in the VLAN. Segment with VLANs and routing to cap blast radius; **IPv6** replaces ARP/DHCP broadcasts with multicast so only subscribed ports receive them. |
| **Native VLAN Hardening** | Mitigates untagged 802.1Q VLAN-hopping injection on trunk links. Leave the native VLAN at `VLAN 1` and **disable VLAN 1 on all switches** (or assign an unused, non-routed dead native VLAN across both trunk ends) so any injected untagged frame has nowhere to go. |
| **LACP Flow Pinning & Single-Chassis Scope** | LACP hashes each session onto one member link based on L2/L3 headers—4× `1G` links yield `4 Gbps` aggregate throughput, but **any single flow is capped at `1 Gbps`**. Standard LACP is point-to-point (one device to one device) and does not survive chassis failure unless paired with **vPC**, **VSS**, **MEC**, or **MLAG**. |
| **STP Hop-Count Ceiling & Root Placement** | Classic STP rule of thumb: networks become unstable beyond **~16 switching hops** between any two devices (a key hazard in large rings or deeply cascaded switches). Explicitly set the lowest bridge priority on the intended **Root Bridge** and the second-lowest on the **Backup Root** rather than relying on defaults or manual per-port cost tuning unless traffic engineering requires it. |

---

## 2. Layer 3 Routing & First-Hop Redundancy (FHRP)

| Term | Definition |
|------|------------|
| **IGP vs. EGP** | **Interior Gateway Protocol** (OSPF, EIGRP, IS-IS) routes inside an Autonomous System; **Exterior Gateway Protocol** (BGP) routes between Autonomous Systems (and across large WAN/DC fabrics). |
| **OSPF** | Link-state IGP (`RFC 2328` / `5340`); uses **Areas** (`Area 0` backbone), **LSA** flooding, **DR/BDR** on broadcast segments, and **Stub / NSSA** area types. |
| **BGP (eBGP / iBGP)** | Path-vector routing protocol between ASNs (**eBGP**) or within an ASN (**iBGP**, using **Route Reflectors** or full mesh). Key path attributes: `Weight` (Cisco local), `Local Preference`, `AS-Path`, `Origin`, `MED`, `Communities`. |
| **EIGRP** | Cisco advanced distance-vector IGP using DUAL (`Feasible Successor` for sub-second backup paths). |
| **ECMP (Equal-Cost Multi-Path)** | Load-sharing traffic simultaneously across multiple equal-metric L3 paths. |
| **VRF / VRF-Lite** | Virtual Routing and Forwarding — independent routing/forwarding tables on one router/switch for multi-tenant or security-zone segmentation. |
| **BFD (Bidirectional Forwarding Detection)** | Lightweight sub-second keepalive protocol paired with OSPF, BGP, static routes, or SD-WAN tunnels for fast failure detection. |
| **FHRP (HSRP / VRRP / GLBP)** | First-Hop Redundancy Protocol providing a shared **VIP** (Virtual IP) and virtual MAC across redundant default gateways: **HSRP** (Cisco, Active/Standby), **VRRP** (IETF standard, Master/Backup), **GLBP** (Cisco, AVG/AVF load-balancing). |
| **HA Failover Alerting** | Active monitoring of FHRP state transitions (Active/Standby or Master/Backup swaps), routing-protocol neighbor drops, and HA link failures via syslog/SNMP/telemetry. Without alerting, a transparent failover leaves the network silently degraded with zero remaining redundancy. |
| **Loopback Interface (`Lo0`)** | Always-up virtual `/32` interface used for router IDs, BGP peering, management, and telemetry. |
| **Prefix-List / Route-Map** | Structured routing policy filters matching prefixes (`ip prefix-list`) and applying match/set actions (`route-map`). |

---

## 3. WAN & SD-WAN (Cisco Catalyst SD-WAN / Viptela)

| Term | Definition |
|------|------------|
| **MPLS** | Label-switched private carrier WAN transport with QoS/SLA guarantees. |
| **DIA (Direct Internet Access)** | Dedicated business-grade Internet circuit (often symmetric fiber with static IP block). |
| **TLOC (Transport Locator)** | SD-WAN underlay attachment identifier (`System-IP + Color + Encapsulation`), colored by transport (`mpls`, `biz-internet`, `public-internet`, `lte`, `metro-ethernet`, `private1..6`, `gold`, `silver`). |
| **vManage / vBond / vSmart** | Cisco SD-WAN controllers: **vManage** (management/orchestration plane), **vBond** (orchestrator/NAT traversal), **vSmart** (centralized control plane distributing OMP routes and policies). *(Rebranded Catalyst SD-WAN Manager / Validator / Controller.)* |
| **cEdge / vEdge (WAN Edge)** | Branch/campus/DC SD-WAN router terminating underlay circuits and building IPsec overlay tunnels (e.g. Catalyst 8200/8300/8500, ISR 4000). |
| **OMP (Overlay Management Protocol)** | Control-plane protocol running over DTLS/TLS between WAN Edges and vSmart controllers to exchange routes, TLOCs, IPsec keys, and policies. |
| **Control Plane vs. Data Plane** | **Control Plane**: DTLS/TLS tunnels to controllers (`linkType: "control"`). **Data Plane**: IPsec/GRE overlay tunnels directly between WAN Edges (`linkType: "overlay"`). |
| **AAR (Application-Aware Routing)** | SD-WAN SLA-driven path steering measuring latency, loss, and jitter via BFD across transports. |

---

## 4. Wireless (Cisco Catalyst 9800 & Wi-Fi)

| Term | Definition |
|------|------------|
| **WLC (Wireless LAN Controller)** | Centralized controller managing APs, policies, and roaming (e.g. Catalyst 9800-40 / 9800-80 / 9800-CL, typically deployed in **SSO HA**). |
| **AP / WAP (Access Point)** | Wireless Access Point (e.g. Catalyst 9120 / 9130 / 9166) broadcasting SSIDs and connecting clients to the wired access layer. |
| **CAPWAP** | Control and Provisioning of Wireless Access Points — UDP (`5246`/`5247`) control/data tunnel between APs and the WLC. |
| **Local Mode vs. FlexConnect** | **Local Mode** tunnels all client traffic back to the WLC; **FlexConnect** switches client traffic locally at the branch switch while keeping central control. |
| **SSID / BSSID** | **SSID** is the human-readable wireless network name (`Corp-Secure`, `Guest`); **BSSID** is the per-radio/per-SSID MAC address on an AP. |
| **RRM (DCA / TPC)** | Radio Resource Management — automated **Dynamic Channel Assignment** and **Transmit Power Control**. |
| **PoE Standards** | `802.3af` PoE (`15.4W` PSE), `802.3at` PoE+ (`30W` PSE), `802.3bt` Type 3 / UPOE (`60W`), `802.3bt` Type 4 / UPOE+ (`90W`). |

---

## 5. Security & F5 BIG-IP / ADC

| Term | Definition |
|------|------------|
| **NGFW / Stateful Firewall** | Next-Generation Firewall (Cisco Secure Firewall / FTD, ASA) performing stateful inspection, application control, IPS/IDS, URL filtering, and VPN termination. |
| **HA Failover Link** | Dedicated heartbeat/state-sync link (`linkType: "ha"`) between Active/Standby firewall pairs. |
| **NAT / PAT** | Network Address Translation (1:1 static or pool) and Port Address Translation (many-to-one overload). |
| **802.1X / NAC (Cisco ISE)** | Port-based network access control authenticating wired/wireless endpoints via RADIUS/EAP against an identity server (Cisco ISE). |
| **ADC (Application Delivery Controller)** | F5 BIG-IP platform (`iSeries`, `rSeries`, `VELOS`, `VIPRION`) providing L4–L7 load balancing, SSL/TLS offload, WAF, DNS/GSLB, and access policy. |
| **Reverse Proxy** | Client-facing intermediary that accepts requests on behalf of backend services and returns their responses. It may front one server; load balancing is a common additional function, not a requirement. On BIG-IP, a Standard Virtual Server commonly provides this role. |
| **Full Proxy** | Connection model with independent client-side and server-side TCP sessions. BIG-IP TMM terminates the client-side connection and creates a separate server-side connection, allowing each side to use different TCP/TLS settings. |
| **Load Balancer** | Traffic-distribution function that selects among multiple eligible backend servers. A reverse proxy may perform load balancing, but the terms describe different aspects of the design. |
| **Virtual Server (VS)** | F5 BIG-IP listener (`IP:port`, e.g., `203.0.113.10:443`) receiving client traffic and applying profiles, iRules, and pool selection. |
| **Node vs. Pool Member vs. Pool** | **Node** = backend server IP; **Pool Member** = `Node IP + Port`; **Pool** = logical group of pool members sharing a health monitor and load-balancing method. |
| **SNAT / SNAT AutoMap** | Source NAT on F5 replacing the client source IP with a BIG-IP self-IP (or SNAT pool) so return traffic routes symmetrically back through the F5. |
| **Single-Stage NAT & TLS Offload Placement** | Place the load balancer/ADC **inside** the perimeter firewall, terminate HTTPS/SSL certificates on the ADC, and perform NAT **once** on the ADC rather than double-NATting on both the perimeter firewall and the ADC. Simplifies certificate management and troubleshooting while keeping perimeter policy focused on inbound filtering. |
| **iRule** | Event-driven Tcl script running on F5 TMM to inspect, route, rewrite, or block L4–L7 traffic in real time. |
| **LTM / GTM (DNS) / AWAF (ASM) / APM** | Core F5 modules: **LTM** (Local Traffic Manager), **DNS/GTM** (Global Server Load Balancing), **AWAF/ASM** (Web Application Firewall), **APM** (Access Policy Manager). |
| **vCMP / F5OS Tenants** | Multi-tenant virtualization on F5 hardware: **vCMP** guests on iSeries/VIPRION; **F5OS Tenants** on rSeries (`r5000`/`r10000`) and VELOS chassis. |
