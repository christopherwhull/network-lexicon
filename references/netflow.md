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
# Collector pool (IPFIX uses UDP 4739; NetFlow v9 collectors often use 2055)
tmsh create ltm pool POOL_COLLECTOR members add { 10.10.100.30:4739 } monitor gateway_icmp

# IPFIX log destination (protocol-version: ipfix or netflow-9) and its publisher
tmsh create sys log-config destination ipfix IPFIX_DEST pool-name POOL_COLLECTOR protocol-version ipfix transport-profile udp template-retransmit-interval 60
tmsh create sys log-config publisher IPFIX_PUB destinations add { IPFIX_DEST }

# After creating the iRule below, attach it (rules { } replaces the VIP's existing iRule list)
tmsh modify ltm virtual VS_APP_443 rules { IRULE_IPFIX_HTTP }

# Verify
tmsh list sys log-config destination ipfix IPFIX_DEST
tmsh list sys log-config publisher IPFIX_PUB
tmsh show ltm pool POOL_COLLECTOR
tcpdump -nni 0.0 host 10.10.100.30 and udp port 4739
```

A publisher sends nothing until something uses it: an iRule, or a module such as AFM or CGNAT. This iRule, adapted from F5's example, sends one record per HTTP response. The virtual server needs an HTTP profile, plus a Client SSL profile for HTTPS.

```tcl
when RULE_INIT {
    set static::ipfix_http_dest ""
    set static::ipfix_http_tmplt ""
}
when CLIENT_ACCEPTED {
    if { $static::ipfix_http_dest == "" } {
        set static::ipfix_http_dest [IPFIX::destination open -publisher /Common/IPFIX_PUB]
    }
    if { $static::ipfix_http_tmplt == "" } {
        set static::ipfix_http_tmplt [IPFIX::template create "flowStartSeconds sourceIPv4Address tcpSourcePort destinationIPv4Address tcpDestinationPort"]
    }
}
when HTTP_REQUEST {
    set ipfix_msg [IPFIX::msg create $static::ipfix_http_tmplt]
    IPFIX::msg set $ipfix_msg flowStartSeconds [clock seconds]
    IPFIX::msg set $ipfix_msg sourceIPv4Address [IP::client_addr]
    IPFIX::msg set $ipfix_msg tcpSourcePort [TCP::client_port]
}
when HTTP_RESPONSE_RELEASE {
    IPFIX::msg set $ipfix_msg destinationIPv4Address [IP::server_addr]
    IPFIX::msg set $ipfix_msg tcpDestinationPort [TCP::server_port]
    IPFIX::destination send $static::ipfix_http_dest $ipfix_msg
}
```

This is per-request application telemetry for IPv4, not interface NetFlow like the router examples. Test it under load before production. References: F5 [IPFIX log destination](https://docs.f5.com/cli/tmsh-reference/17.0.0/modules/sys/sys_log-config_destination_ipfix/), [log publisher](https://docs.f5.com/cli/tmsh-reference/17.0.0/modules/sys/sys_log-config_publisher/), and [iRules `IPFIX` commands](https://clouddocs.f5.com/api/irules/IPFIX.html).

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
