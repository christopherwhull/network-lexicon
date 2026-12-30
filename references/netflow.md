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

---

## 4. NetFlow / IPFIX Configuration Examples on L3 Interfaces

### Cisco IOS-XE (Flexible NetFlow)
```ios
flow record REC_IPV4
 match ipv4 source address
 match ipv4 destination address
 match ipv4 protocol
 match transport source-port
 match transport destination-port
 match interface input
 collect counter bytes long
 collect counter packets long
 collect timestamp sys-uptime first
 collect timestamp sys-uptime last

flow exporter EXP_COLLECTOR
 destination 10.10.100.30
 source Loopback0
 transport udp 2055          ! or 9995
 export-protocol netflow-v9  ! or ipfix (UDP 4739)

flow monitor MON_IPV4
 exporter EXP_COLLECTOR
 record REC_IPV4
 cache timeout active 60
 cache timeout inactive 15

interface GigabitEthernet0/0/0
 ip flow monitor MON_IPV4 input
 ip flow monitor MON_IPV4 output
```

### F5 BIG-IP (IPFIX / NetFlow)
```bash
# Create IPFIX destination & exporter (via HSL pool)
tmsh create sys log-config destination ipfix IPFIX_DEST pool-name POOL_COLLECTOR protocol-version ipfix
tmsh create net ipfix destination IPFIX_DEST pool POOL_COLLECTOR
tmsh create net ipfix exporter EXP_COLLECTOR destinations add { IPFIX_DEST } template-refresh-interval 60

# Attach IPFIX / NetFlow telemetry to a Virtual Server or L3 forwarding VIP
tmsh modify ltm virtual VS_APP_443 ipfix-exporter EXP_COLLECTOR
# Verify L3 telemetry & stats
tmsh show net ipfix exporter EXP_COLLECTOR
```

### Cisco ASA (`flow-export`)
```ios
flow-export destination inside 10.10.100.30 2055
flow-export template timeout-rate 1
flow-export delay flow-create 15

policy-map global_policy
 class class-default
  flow-export event-type all destination 10.10.100.30
```

### Check Point (Gaia / SmartConsole)
- **SmartConsole:** *Gateway Properties -> Logs -> NetFlow* -> Add collector IP (`10.10.100.30`), port `2055` (NetFlow v5/v9) or `4739` (IPFIX), and install policy.
- **Gaia CLI (`clish`):**
```bash
set netflow export-status on
set netflow collector 10.10.100.30 port 2055 version 9
save config
```
- **Verify:**
```bash
fw ctl pstat
tcpdump -ni any port 2055
```
