# Naming, Interface Abbreviations & Documentation Conventions

Standard abbreviations, hostname patterns, documentation IP blocks, and preferred phrasing
for Cisco/F5 diagrams, JSON specs, and engineering docs.

---

## 1. Cisco Interface Abbreviations

Always use standard Cisco short interface names in connector `aPort`/`zPort` labels:

| Prefix | Speed / Type | Example |
|--------|--------------|---------|
| `Fa` | FastEthernet (100 Mbps) | `Fa0/1` |
| `Gi` | GigabitEthernet (1 Gbps) | `Gi0/0/0`, `Gi1/0/1` |
| `Tw` | TwoGigabitEthernet (2.5 Gbps mGig) | `Tw1/0/1` |
| `Fi` | FiveGigabitEthernet (5 Gbps mGig) | `Fi1/0/1` |
| `Te` | TenGigabitEthernet (10 Gbps) | `Te1/0/1`, `Te1/1/1` |
| `Twe` | TwentyFiveGigE (25 Gbps) | `Twe1/0/1` |
| `Fo` | FortyGigabitEthernet (40 Gbps) | `Fo1/0/1` |
| `Hu` | HundredGigE (100 Gbps) | `Hu1/0/47` |
| `Po` | Port-Channel (LAG / EtherChannel) | `Po1`, `Po10` |
| `Vl` | SVI (VLAN interface) | `Vl10`, `Vl99` |
| `Lo` | Loopback interface | `Lo0` |
| `Tu` | Tunnel interface (GRE / IPsec) | `Tu0`, `Tu100` |
| `Eth` | NX-OS Ethernet interface | `Eth1/1`, `Eth1/49` |
| `Mgmt` | Dedicated out-of-band management port | `Mgmt0` |

---

## 2. Standard Device & Site Naming Conventions

### Site / Page Codes
- **Campus:** `CAMPUS-01`, `CAMPUS-02` (or `HQ-01`, `DC-01`)
- **Branch Offices:** `BR-01`..`BR-NN` or 3-letter IATA/city code (`AUS-01`, `DAL-01`, `HOU-01`, `CHI-01`)
- **SD-WAN / Overlay:** `SDWAN-01`
- **Rack Pages:** `Racks Front`, `Racks Rear`, `MDF-A`, `IDF-1`

### Device Role Prefixes
| Role | Prefix | Typical Stencil Master (`CISCONETWORKSHAPES_M.VSSX`) |
|------|--------|------------------------------------------------------|
| WAN / Edge Router | `RTR-01`, `CE-01` | `Router` (or `ASR 1000 series`) |
| Core Switch | `CORE-01` | `Layer 3 switch` |
| Distribution Switch | `DS-01` | `Layer 3 switch` |
| Access Switch | `AS-01` | `Workgroup switch` |
| Firewall | `FW-01`, `ASA-01` | `Firewall` or `ASA 5500` |
| Wireless Controller | `WLC-01` | `WLAN controller` |
| Access Point | `AP-01` | `AccessPoint` |
| Load Balancer / ADC | `LB-01`, `F5-01` | *(Rack: `F5_Hardware_Stencils_v2.2.vssx`)* |
| SD-WAN Controllers | `vManage`, `vBond`, `vSmart` | `Network management`, `Directory server`, `Software based server` |

---

## 3. Documentation & Lab Addressing Ranges

Never publish real customer/corporate public IPs or real inventory in public samples (`samples/`). Always use reserved ranges:

| Purpose | Reserved Range | Standard |
|---------|----------------|----------|
| Public WAN / External Examples (TEST-NET-1) | `192.0.2.0/24` | RFC 5737 |
| Public WAN / External Examples (TEST-NET-2) | `198.51.100.0/24` | RFC 5737 |
| Public WAN / External Examples (TEST-NET-3) | `203.0.113.0/24` | RFC 5737 |
| Private RFC 1918 Internal Subnets | `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` | RFC 1918 |
| Point-to-Point Transit Links | `/30` (4 IPs, 2 usable) or `/31` (RFC 3021, 2 usable) | RFC 3021 |
| Carrier-Grade NAT / Shared Space | `100.64.0.0/10` | RFC 6598 |
| Documentation BGP ASNs (16-bit) | `64496–64511` | RFC 5398 |
| Private BGP ASNs (16-bit) | `64512–65534` | RFC 6996 |

---

## 4. Preferred vs. Avoided Phrasing

| Avoid | Prefer | Why |
|-------|--------|-----|
| "Box with an X" / "Square with cross" | **Cross-Connected Redundant Pairs** | Standard enterprise architecture phrasing describing HA pair-to-pair redundancy. |
| "Daisy-chained switches" (when redundant) | **Dual-Homed** or **Cross-Connected** | "Daisy-chained" implies serial SPOF cabling; dual-homed implies redundant uplinks. |
| "Failover wire" | **HA Failover Link** (`linkType: "ha"`) | Distinguishes dedicated state-sync/heartbeat links from data trunks. |
| "VLAN IP" | **SVI** or **Default Gateway / FHRP VIP** | Clarifies whether the IP is a physical SVI or a floating HSRP/VRRP VIP. |
| "U count from top" | **EIA-310 RU (`U1` at bottom)** | Prevents inverted rack elevation layouts. |
| "Stretched F5 icon" | **Native Aspect Ratio Faceplate** | Preserves true hardware proportions on rack elevation sheets. |
| "WAN router VLAN" / "shared external VLAN" | **Touchdown Segment** | Names the architectural pattern that isolates external/WAN routers behind a routing and ACL boundary. |
| "All-in-one network map" | **Separate L3, L2, and L1 Diagrams** *(plus rare **Combined Layer 2/3 Diagram**)* | Prevents unreadable drawings; clarifies which protocol layer each view represents. |
| "Top-to-bottom layout" (unspecified) | **Security Order** or **Traffic-Flow Order** | States explicitly whether elevation encodes trust level (Internet → privileged LAN) or packet path (clients → servers). |
| "Internet VLAN on the core switch" | **Dedicated Perimeter / External Segment** | Reinforces the rule never to land an untrusted external Internet circuit directly on an internal switch VLAN. |
