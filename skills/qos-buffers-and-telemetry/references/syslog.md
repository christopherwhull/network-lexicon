# Syslog (RFC 3164 / RFC 5424)

Centralized event logging for network devices.

---

## 1. Transports & Severity Levels

- **Ports:** **UDP 514** (classic, fire-and-forget), **TCP 514 / 601** (reliable), **TLS 6514** (RFC 5425 encrypted).
- **Facilities:** `local0–local7` (`16–23`) are standard for network gear (`local7` is Cisco default).

| Level | Name | Typical Use |
|-------|------|-------------|
| `0` | **Emergency** | System unusable |
| `1` | **Alert** | Immediate action needed |
| `2` | **Critical** | Critical hardware/process failure |
| `3` | **Error** | Interface down, BGP/OSPF flap |
| `4` | **Warning** | Thresholds, high CPU/temp |
| `5` | **Notice** | Normal but significant (config change, link up/down) |
| `6` | **Informational** | Common operational baseline (`logging trap informational`) |
| `7` | **Debug** | Troubleshooting only (never leave enabled in prod) |

---

## 2. Cisco IOS-XE vs. Juniper Junos

| Goal | Cisco IOS-XE | Juniper Junos |
|------|--------------|---------------|
| **Remote server** | `logging host 10.10.100.20` | `set system syslog host 10.10.100.20 any notice` |
| **Severity filter** | `logging trap informational` | `any info` / `authorization info` / `change-log info` |
| **Source IP** | `logging source-interface Loopback0` | `set system syslog host 10.10.100.20 source-address 10.255.0.1` |
| **Timestamps** | `service timestamps log datetime msec localtime show-timezone` | Included by default (`set system syslog time-format millisecond`) |
| **Local buffer / file** | `logging buffered 65536` | `set system syslog file messages any notice` |
| **Verify** | `show logging` | `show log messages` |

---

## 3. F5 BIG-IP (`tmsh`) Syslog & High-Speed Logging (HSL)

```text
# Standard management/LTM syslog to remote SIEM
tmsh modify sys syslog remote-servers add { SIEM1 { host 10.10.100.20 remote-port 514 } }
tmsh save sys config
tmsh list sys syslog

# High-Speed Logging (HSL) for high-volume LTM/ASM/iRule events (data-plane, non-blocking)
tmsh create sys log-config destination remote-high-speed-log HSL_DEST pool-name POOL_SYSLOG_514 protocol udp
```
