---
name: icmp-redirects-and-cisco
description: ICMP Redirects (Type 5) on Cisco IOS, IOS-XE, and NX-OS interfaces (`ip redirects`), why routers send them when ingress == egress on the same subnet, MITM/route-injection security risks, automatic suppression under HSRP/VRRP/GLBP, and interface hardening with `no ip redirects`, `no ip unreachables`, and `no ip proxy-arp`. Triggers on: "ip redirects", "no ip redirects", "ICMP redirect", "ICMP Type 5", "no ip unreachables", "no ip proxy-arp", "Cisco interface hardening".
---

# ICMP Redirects on Cisco Interfaces (`ip redirects`)

Reference guide for **ICMP Redirects (Type 5)** on Cisco IOS, IOS-XE, and NX-OS: when routers send them, why they pose a security risk, how FHRP protocols interact with them, and standard interface hardening.

---

## 1. What ICMP Redirect (Type 5) Means

An **ICMP Redirect** (ICMP Type 5, Codes 0–3) is a control-plane message sent by a router to inform a host on a shared multi-access subnet (e.g., Ethernet/VLAN) that a **better next-hop gateway** exists on the same subnet for a given destination.

- **Default on Cisco IOS / IOS-XE:** `ip redirects` is **enabled by default** on routed interfaces and SVIs.
- **Default on Cisco NX-OS:** `ip redirects` is **enabled by default** on L3 interfaces/SVIs (note: HSRP/VRRP/vPC interactions may suppress it).

---

## 2. When a Router Sends an ICMP Redirect

A Cisco router generates an ICMP Redirect when **all** of the following conditions are true:

1. **Ingress == Egress Interface:** The packet arrives on an interface and the routing table dictates it must be forwarded **out the exact same interface** (e.g., `GigabitEthernet0/1` or `Vlan10`).
2. **Same Subnet:** The source IP of the original packet and the next-hop IP address are on the **same IP subnet**.
3. **Not Source-Routed:** The packet does not contain an IP source-routing option.
4. **Redirects Enabled:** `ip redirects` is configured on the interface (and not suppressed by FHRP).

---

## 3. Security Risks (MITM & Route Injection)

Leaving `ip redirects` enabled is a classic **Layer 3 / Control-Plane vulnerability**:

- **Man-in-the-Middle (MITM) / Traffic Interception:** An attacker on the same L2 segment can spoof ICMP Type 5 Redirects (or abuse legitimate asymmetric paths) to trick hosts into routing traffic for specific destinations through an attacker-controlled IP.
- **Host Routing Table Pollution:** Victims install `/32` host routes in their local routing cache, bypassing intended firewall/inspection paths or causing asymmetric routing.
- **Reconnaissance & CPU Load:** Generating ICMP redirects consumes router control-plane CPU (punt path) and reveals internal next-hop topology to hosts.

> **Best Practice:** Disable ICMP redirects on **all** routed interfaces and SVIs (`no ip redirects`) unless a specific legacy design explicitly requires it.

---

## 4. Interaction with HSRP / VRRP / GLBP

When a First Hop Redundancy Protocol (**HSRP**, **VRRP**, or **GLBP**) is active on an interface:

- **Automatic Suppression:** Cisco IOS/IOS-XE **automatically disables** ICMP redirects on interfaces running HSRP/VRRP/GLBP (or restricts them so the virtual IP is not bypassed), because redirecting a host away from the FHRP Virtual IP (VIP) to a physical router IP breaks redundancy and failover.
- **Explicit Configuration Still Recommended:** Always configure `no ip redirects` explicitly in interface templates so security posture does not depend on FHRP state.

---

## 5. Standard Cisco Interface Hardening

Apply these three commands together on all L3 interfaces, subinterfaces, and SVIs:

```cisco
interface GigabitEthernet0/1
 no ip redirects
 no ip unreachables
 no ip proxy-arp
```

| Command | Default | Why Disable It |
| :--- | :--- | :--- |
| `no ip redirects` | Enabled | Prevents MITM / host route injection and control-plane punt overhead when ingress == egress. |
| `no ip unreachables` | Enabled | Prevents ICMP Type 3 (Destination Unreachable) replies, reducing network reconnaissance and ICMP amplification/CPU punts. |
| `no ip proxy-arp` | Enabled | Prevents the router from answering ARP requests for other subnets, which masks misconfigured host subnet masks and enables ARP spoofing/asymmetric paths. |

### Verification

```cisco
show ip interface GigabitEthernet0/1 | include redirects|unreachables|Proxy ARP
```

Expected hardened output:
```text
  ICMP redirects are never sent
  ICMP unreachables are never sent
  Proxy ARP is disabled
```
