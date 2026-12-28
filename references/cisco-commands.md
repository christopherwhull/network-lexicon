# Cisco Commands: Advertised & Received Routes

Replace `<nbr>` with the neighbor IP, `<pfx>` with a prefix. IOS-XE address-family syntax shown
(`show bgp ipv4 unicast ...`); legacy `show ip bgp ...` is equivalent for IPv4 unicast.
For VRFs use `vrf <name>` (e.g., `show bgp vpnv4 unicast vrf <name> neighbors <nbr> advertised-routes`).

---

## 1. BGP: What Are We Advertising?

| Goal | Command |
|------|---------|
| Session health first | `show bgp ipv4 unicast summary` (state/PfxRcd; `Idle`/`Active` = not established) |
| **Advertised to a neighbor** (after outbound policy) | `show bgp ipv4 unicast neighbors <nbr> advertised-routes` |
| Count advertised | `show bgp ipv4 unicast neighbors <nbr> advertised-routes \| count` *(or `\| include Total`)* |
| One prefix: who was it advertised to? | `show bgp ipv4 unicast <pfx>` (see *Advertised to update-groups* or *Not advertised to any peer*) |
| Update-group membership | `show bgp ipv4 unicast update-group` / `... update-group <n>` |
| Per-neighbor counters (sent/received, policy refs) | `show bgp ipv4 unicast neighbors <nbr>` (look at *Prefixes Current/Total*, *Route map for outgoing advertisements*, *Outbound path policy*) |
| Policy applied to a neighbor | `show bgp ipv4 unicast neighbors <nbr> policy` |
| Local originations | `show bgp ipv4 unicast \| include 0.0.0.0\s+32768` *(next hop `0.0.0.0`, weight 32768 = locally originated)* |
| IPv6 | `show bgp ipv6 unicast neighbors <nbr> advertised-routes` |

Notes:
- `advertised-routes` shows the table **after** the neighbor's outbound filter/route-map and attribute changes; it reflects what will be sent, not proof the peer accepted it.
- Prefixes are advertised only if they are **best path**, pass **split-horizon** (iBGP-learned not re-sent to iBGP peers unless RR client/route-reflector rules apply), and pass **policy**.
- `network` statements require an **exact matching route** in the RIB (add a `Null0` discard route for aggregates).

## 2. BGP: What Are We Receiving?

| Goal | Command |
|------|---------|
| Accepted routes (post inbound policy) | `show bgp ipv4 unicast neighbors <nbr> routes` |
| **Pre-policy** received routes | `show bgp ipv4 unicast neighbors <nbr> received-routes` *(requires `neighbor <nbr> soft-reconfiguration inbound`)* |
| Filtered-by-policy diff | Compare `received-routes` vs `routes` |
| Why a prefix isn't best | `show bgp ipv4 unicast <pfx>` (all paths, flags, best-path reason) |
| RIB install failures | `show bgp ipv4 unicast rib-failure` |
| Filters / max-prefix | `show bgp ipv4 unicast neighbors <nbr> \| include prefix-list\|filter-list\|route-map\|Maximum` |
| By AS-path / community | `show bgp ipv4 unicast regexp <regex>` / `show bgp ipv4 unicast community <c>` |

## 3. Policy Objects

| Goal | Command |
|------|---------|
| Route-map logic and hit counts | `show route-map <name>` |
| Prefix-list | `show ip prefix-list <name>` (`show ip prefix-list <name> <pfx>` tests a match; `show ipv6 prefix-list`) |
| AS-path / community lists | `show ip as-path-access-list` / `show ip community-list` |
| Running config of BGP | `show running-config \| section router bgp` |
| Redistribution into BGP | `show running-config \| section router bgp` (look for `redistribute`, `aggregate-address`, `network`) |

## 4. OSPF: What Are We Originating?

| Goal | Command |
|------|---------|
| Neighbors/state | `show ip ospf neighbor` |
| **Self-originated LSAs** | `show ip ospf database router self-originate` / `network self-originate` / `summary self-originate` / `external self-originate` |
| ASBRs and ABRs seen | `show ip ospf border-routers` |
| External (redistributed) LSAs | `show ip ospf database external` / `nssa-external` |
| Inter-area summaries | `show ip ospf database summary` |
| Configured summaries | `show ip ospf summary-address` and `show running-config \| section router ospf` (`area <n> range`, `summary-address`) |
| Resulting routes | `show ip route ospf` (O, O IA, O E1/E2, O N1/N2) |
| Interfaces in OSPF | `show ip ospf interface brief` |
| IPv6 / OSPFv3 | `show ospfv3 neighbor`, `show ospfv3 database`, `show ipv6 route ospf` |

## 5. NX-OS and IOS-XR Differences

| Platform | Equivalent |
|----------|-----------|
| **NX-OS** | `show bgp ipv4 unicast neighbors <nbr> advertised-routes`; `show bgp ipv4 unicast neighbors <nbr> routes`; `show ip ospf database ... self-originate`; `show running-config bgp` |
| **IOS-XR** | `show bgp ipv4 unicast neighbors <nbr> advertised-routes`; `show bgp ipv4 unicast neighbors <nbr> routes`; `show bgp ipv4 unicast <pfx>`; `show route-policy <name>`; `show rpl route-policy <name>`; `show running-config router bgp` (IOS-XR requires an explicit route-policy or BGP sends/receives nothing on eBGP) |

## 6. Output Hygiene
- Use `terminal length 0` (IOS/NX-OS) to avoid paging; capture to a file for `scripts/route_audit.py`.
- Pipe filters: `| include <regex>`, `| exclude`, `| section`, `| begin`, `| count`.
