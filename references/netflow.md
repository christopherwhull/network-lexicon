# NetFlow, IPFIX & sFlow

Flow telemetry for traffic visibility, capacity planning, and security forensics.

---

## 1. Protocols & Key Concepts

| Protocol | Transport / Port | Notes |
|----------|------------------|-------|
| **NetFlow v5** | UDP `2055` / `9995` | Legacy fixed format; IPv4 only. |
| **NetFlow v9** | UDP `2055` / `9995` | Template-based; supports IPv6, MPLS, VRFs, Flexible NetFlow. |
| **IPFIX (RFC 7011)** | UDP/TCP/SCTP `4739` | IETF standard evolved from NetFlow v9. |
| **sFlow** | UDP `6343` | Statistical packet-header sampling (common on switches). |

- **Flow Key:** Typically 5-tuple (`src IP`, `dst IP`, `src port`, `dst port`, `protocol`) + ingress interface & ToS/DSCP.
- **Timers:** **Active timeout** (exports long-lived flows periodically, e.g., `60 s`) and **Inactive timeout** (exports idle flows, e.g., `15 s`).

---

## 2. Cisco Flexible NetFlow (IOS-XE) vs. Juniper (Junos IPFIX)

| Step | Cisco IOS-XE | Juniper Junos (`inline-jflow`) |
|------|--------------|--------------------------------|
| **Record / Template** | `flow record REC1` (`match ipv4 ...`, `collect counter bytes|packets`) | `set services flow-monitoring version-ipfix template T1 ipv4-template` |
| **Exporter / Collector** | `flow exporter EXP1` -> `destination 10.10.100.30`, `source Loopback0`, `transport udp 2055`, `export-protocol ipfix` | `set forwarding-options sampling instance S1 family inet output flow-server 10.10.100.30 port 2055` (`version-ipfix template T1`) |
| **Monitor / Apply** | `flow monitor MON1` (`record REC1`, `exporter EXP1`) -> `interface Gi0/0/0` -> `ip flow monitor MON1 input` | `set interfaces ge-0/0/0 unit 0 family inet sampling input` |
| **Verify** | `show flow monitor MON1 cache` / `show flow exporter EXP1 statistics` | `show services accounting flow` / `show services accounting status` |

---

## 3. Firewalls & Load Balancers (ASA/FTD, Check Point, F5)

| Platform | Mechanism & Config |
|---|---|
| **Cisco ASA / FTD (NSEL)** | NetFlow Security Event Logging (exports flow-create, flow-teardown, flow-denied):<br/>`flow-export destination inside 10.10.100.30 2055`<br/>`class-map global_class` -> `policy-map global_policy` -> `flow-export event-type all destination 10.10.100.30` |
| **Check Point (Gaia)** | Export via `cpconfig` / SmartConsole (*Logs & Masters -> NetFlow*): supports NetFlow v5/v9 & IPFIX over UDP `2055`/`4739` (`fw netflow` / `rad_netflow`). |
| **F5 BIG-IP** | Uses **Analytics (AVR)** + **High-Speed Logging (HSL)** or **IPFIX** (`tmsh create sys log-config destination ipfix ...`) to stream L4/L7 flow & HTTP telemetry without impacting TMM. |
