---
name: arp-and-gratuitous-arp
description: Standard ARP, Gratuitous ARP (GARP), Proxy ARP hazards, and IPv6 Neighbor Discovery (NDP) equivalents for L2/L3 troubleshooting, failover, and CAM table updates. Triggers on: "ARP", "GARP", "gratuitous ARP", "proxy ARP", "ip proxy-arp", "arp -a", "show ip arp", "CAM table", "NDP", "neighbor discovery", "duplicate IP".
---

# ARP vs. Gratuitous ARP (GARP)

## 1. Standard ARP (Request & Reply)

- **Inspection commands:**
  - Windows / Linux / macOS: `arp -a` (or `ip neigh show` on Linux)
  - Cisco IOS / IOS-XE / NX-OS: `show ip arp` (or `show ip arp <ip>` / `show ip arp vrf <name>`)
  - Juniper Junos: `show arp` (or `show arp no-resolve`)
  - F5 BIG-IP: `tmsh show net arp`

## 2. Gratuitous ARP (GARP)

A **Gratuitous ARP (GARP)** is an **unsolicited** ARP Request or ARP Reply where **Sender IP == Target IP** (the host announces its own IP-to-MAC mapping to the broadcast domain without being asked).

- **Frame characteristics:**
  - Destination MAC: `ff:ff:ff:ff:ff:ff` (L2 broadcast)
  - Sender Protocol Address (SPA) == Target Protocol Address (TPA)
  - Opcode: `1` (GARP Request, Target MAC `00:00:00:00:00:00` or `ff:ff:ff:ff:ff:ff`) or `2` (GARP Reply)
- **Two primary use cases:**
  1. **IP Conflict Detection / Duplicate Address Detection (DAD):** When an interface comes up or acquires an IP, it sends a GARP. If another host replies, a duplicate IP conflict is detected.
  2. **Updating Switch CAM Tables & Neighbor ARP Caches on Failover:** During **HSRP**, **VRRP**, **GLBP**, or **F5 BIG-IP HA** (floating Self-IP / Virtual Server VIP) failover, the newly active device sends GARPs so upstream L2 switches immediately re-learn the port for the virtual MAC (or new physical MAC) and neighboring routers/hosts update their ARP cache without waiting for the ARP timeout (typically 60–14400 seconds depending on OS/vendor).
- **Troubleshooting tip:** If traffic blackholes after an F5 or firewall HA failover, capture on the VLAN (`tcpdump -nn -e arp`) to verify GARPs were actually sent and that switches/firewalls didn't rate-limit or drop them.

## 3. Proxy ARP (`ip proxy-arp` Hazards)

**Proxy ARP** (RFC 1027) allows a router to answer ARP requests on behalf of another network if it has a route to the destination.

- **Common hazards:**
  - **Masks subnet mask misconfigurations:** A host with `/16` instead of `/24` ARPs for an off-subnet IP; Proxy ARP answers, making the broken config appear to work until it hits a router without Proxy ARP.
  - **Bloated ARP tables:** Every off-subnet destination gets its own `/32` ARP entry pointing to the router's MAC, exhausting host/firewall ARP caches.
  - **Suboptimal / asymmetric routing & security exposure:** Can bypass intended gateway selection or enable ARP spoofing/MITM if unauthenticated.
- **Best practice:** Disable Proxy ARP on routed interfaces (`no ip proxy-arp` on Cisco IOS) unless specifically required (e.g., legacy NAT/DMZ designs).

## 4. IPv6 Neighbor Discovery (NDP) Equivalent

IPv6 replaces ARP with **Neighbor Discovery Protocol (NDP, RFC 4861)** over **ICMPv6** (no L2 broadcasts):

| IPv4 (ARP) | IPv6 (NDP / ICMPv6) | Notes |
| :--- | :--- | :--- |
| ARP Request (L2 broadcast) | **Neighbor Solicitation (NS)**, ICMPv6 Type 135 | Sent to **Solicited-Node Multicast** (`ff02::1:ff00:0/104` + last 24 bits of target IPv6), reducing L2 interruption. |
| ARP Reply (L2 unicast) | **Neighbor Advertisement (NA)**, ICMPv6 Type 136 | Unicast back to the requester's link-local/global address. |
| Gratuitous ARP (GARP) | **Unsolicited NA** (`ff02::1` All-Nodes Multicast) | Sent with **Override (`O=1`)** and **Solicited (`S=0`)** flags to update neighbor caches & switch CAM tables on failover. |
| GARP for DAD | **NS for DAD** (`::` unspecified source) | Sent to solicited-node multicast; if an NA comes back, the address is a duplicate. |
| `show ip arp` / `arp -a` | `show ipv6 neighbors` / `ip -6 neigh` | Inspects the IPv6 Neighbor Cache. |
