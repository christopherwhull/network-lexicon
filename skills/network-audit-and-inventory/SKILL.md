---
name: network-audit-and-inventory
description: >-
  Enterprise network audit, hardware/software inventory, configuration/route/policy
  diffing, and multi-source reconciliation (live CLI, network-discovery, SolarWinds,
  CMDB, and cisco-visio CSV rack assets). Triggers on: "network audit",
  "hardware inventory", "show inventory", "EoL", "EoS", "config diff",
  "pre-change post-change", "CMDB reconciliation", "inventory drift",
  "compliance baseline", "shadowed firewall rules".
---

# Network Audit and Inventory

Structured methodology for collecting, auditing, diffing, and reconciling enterprise network hardware, software, configurations, routes, and firewall policies across live devices, SolarWinds, CMDB, and Visio rack/topology documentation.

---

## 1. Hardware & Software Inventory

### Live Collection Commands
| Vendor / OS | Hardware & Serials | Software & Uptime | Optics / Transceiver Inventory |
| :--- | :--- | :--- | :--- |
| **Cisco IOS / IOS-XE** | `show inventory` (PID, VID, SN) | `show version` | `show interfaces transceiver` / `show inventory` |
| **Cisco NX-OS** | `show inventory` / `show sprom all` | `show version` | `show interface transceiver details` |
| **Cisco ASA / FTD** | `show inventory` | `show version` | `show interface detail` |
| **Juniper Junos** | `show chassis hardware` | `show version` | `show interfaces diagnostics optics` |
| **F5 BIG-IP** | `tmsh show sys hardware` | `tmsh show sys version` | `tmsh show net interface` / `ethtool -m` |
| **Check Point** | `show asset all` (clish) | `show version all` | `ethtool -m <iface>` (expert) |

> See [`layer1-optics-and-cdp`](../layer1-optics-and-cdp/SKILL.md) for detailed SFP/QSFP DOM/DDM TX/RX optical power thresholds and troubleshooting.

### Key Fields to Normalize
- **Hostname / FQDN** and management IP
- **Chassis / Module / PSU / Fan PID** (Product ID) and **Serial Number (SN)**
- **OS Version / Image** and **Bootvar / Active Partition**
- **EoL / EoS Tracking**: Map PIDs and OS trains against vendor End-of-Sale (EoS), End-of-Software-Maintenance (EoSWM), and Last Date of Support (LDoS) dates; flag anything within 12 months or already past LDoS.

---

## 2. Configuration, Route & Policy Auditing

### Pre-Change vs. Post-Change Diffing
Always capture a deterministic baseline before maintenance and diff against post-change state:
1. **Config & State**: `show running-config`, `show ip route summary`, `show bgp summary`, `show ospf neighbor`, `show interfaces status`.
2. **Route Advertisement Auditing**: Use `route_audit.py` in [`route-advertisements`](../route-advertisements/SKILL.md) to compare offline CLI outputs (`show ip bgp neighbors ... advertised-routes` / `received-routes`, Junos `show route advertising-protocol`) before and after policy changes.
3. **NCM Compliance Baselines**: Verify standardized hardening controls (AAA/TACACS+, SNMPv3-only, SSHv2, NTP/Syslog, `no ip redirects` / `no ip proxy-arp`, VTY ACLs, banners) against golden templates.

### Firewall & ACL Policy Auditing
- **Unused / Zero-Hit Rules**: Flag rules with `hitcnt=0` over a full business cycle (e.g., 30–90 days) for retirement review.
- **Shadowed / Redundant Rules**: Identify broad permit/deny rules that precede and completely mask more specific rules below them.
- **Overly Permissive Rules**: Flag `any -> any` or broad `/8`–`/16` rules in DMZ/PCI/production zones.
- **Application Dictionary Alignment**: Cross-check rule comments/objects against [`application-dictionaries`](../application-dictionaries/SKILL.md) (AlgoSec AppViz, Tufin, FireMon SIQL).

---

## 3. CMDB, SolarWinds & Visio Reconciliation

Detecting and resolving drift between the **live network** and **systems of record**:

| Source | Role | Typical Drift |
| :--- | :--- | :--- |
| **Live Network / `network-discovery`** | Ground truth (CDP/LLDP, `show inventory`, ARP/MAC) | Unmanaged/rogue devices, replaced RMAs with new serials |
| **SolarWinds Orion (SWIS/SWQL)** | Monitoring & NCM polling | Stale IPs, decommissioned nodes still polled, missing newly added interfaces |
| **CMDB (ServiceNow / NetBox)** | Asset ownership, EoL,rack/site, app mapping | Outdated OS versions, wrong rack/U location, retired gear still marked `In Service` |
| **`cisco-visio` CSV Rack Assets** | Physical rack elevations & topology diagrams | Missing/moved U-positions, mismatched hostnames or PIDs |

### Reconciliation Workflow
1. **Extract**: Pull live inventory (`show inventory` / `network-discovery`), SolarWinds nodes via SWQL (`solarwinds-excel-visio-pipeline`), CMDB export (CSV/JSON), and `cisco-visio` rack CSV (`Rack-Elevation-Assets.csv` / `Rack-From-CSV.csv`).
2. **Normalize Keys**: Match on **Serial Number** first (immutable across renames), then **Hostname** (lowercased, stripped of domain suffix), then **Management IP**.
3. **Classify Drift**:
   - `MATCHED`: Present in all sources with identical PID, OS, and site/rack.
   - `LIVE_ONLY` (Shadow IT / Unmonitored): Discovered on network but missing from SolarWinds/CMDB.
   - `CMDB_ORPHAN` (Ghost Asset): Marked active in CMDB/SolarWinds but unreachable/absent on live network.
   - `ATTRIBUTE_DRIFT`: Matched by SN/hostname, but OS version, PID (RMA), or rack/U-position differs.

---

## 4. Audit-Ready Output Formats

Produce machine-readable and human-reviewable artifacts:
- **CSV / Excel (`.xlsx`)**: Multi-tab workbooks (`Summary`, `Hardware_Inventory`, `EoL_Risk`, `Drift_Report`, `Policy_Findings`) with conditional highlighting for `LDoS_EXPIRED`, `LIVE_ONLY`, and `ATTRIBUTE_DRIFT`.
- **JSON Diff Reports**: Structured `{ "timestamp", "scope", "matched_count", "drift": [...], "eol_alerts": [...] }` for automated ticketing or CI/CD compliance gates.
