---
name: timeouts-and-timers
description: >
  Default timeouts and timers across applications, OS TCP stacks, routing
  protocols, firewalls, and load balancers (TCP Keepalive, TIME_WAIT, F5 idle,
  ASA/SRX session timeouts, BGP/OSPF timers, HTTP/NGINX/IIS, DNS, MySQL/SMB).
  Triggers on: "timeout", "idle timeout", "hold timer", "TIME_WAIT", "keepalive
  timer", "session timeout", "default timeouts".
---

# Application & Protocol Default Timeouts

**Golden Rule:** Keep **App/Client Keepalive < Load Balancer Idle Timeout < Firewall Idle Timeout** so middleboxes never silently drop or `RST` an active session.

## Top 10 Application & Protocol Default Timeouts

| # | Protocol / Platform | Default Timeout | Notes |
|---|---|---|---|
| 1 | **TCP Keepalive (OS)** | `7200 s` (`2 hr`) | Idle before first probe (Linux/Windows); off unless `SO_KEEPALIVE` is set. |
| 2 | **TCP `TIME_WAIT` (`2×MSL`)** | `60 s` (Linux) / `120 s` (Windows) | Cooldown before 4-tuple reuse (`TcpTimedWaitDelay` on Windows). |
| 3 | **F5 BIG-IP TCP / FastL4** | `300 s` (`5 min`) | Purges idle flows; sends `RST` if `reset-on-timeout` is enabled. |
| 4 | **Cisco ASA / FTD** | TCP `3600 s` (`1 hr`), UDP `120 s` | ICMP `2 s`, `xlate` `3 hr`. |
| 5 | **Juniper SRX** | TCP `1800 s` (`30 min`), UDP `60 s` | Configurable per security policy/application. |
| 6 | **BGP Keepalive / Hold** | `60 s` / `180 s` | Pair with **BFD** (`50 ms × 3`) for sub-second failover. |
| 7 | **OSPF Hello / Dead** | `10 s` / `40 s` (Bcast/P2P) | `30 s` / `120 s` on NBMA; must match to form adjacency. |
| 8 | **HTTP Keep-Alive** | NGINX `75 s`, IIS `120 s`, Apache `5 s` | Must be shorter than upstream LB/FW idle timeout. |
| 9 | **DNS Query Timeout** | `5 s` (Linux `resolv.conf`) | Windows backs off `1s → 2s → 2s → 4s`. |
| 10 | **MySQL / SMB / SSH** | MySQL `28800 s` (`8 hr`), SMB `45–60 s` | SSH `ClientAliveInterval 0` (off by default). |
| 11 | **NFSv3 / NFSv4 (TCP)** | `timeo=600` (`60 s`), `retrans=2` (v4) / `3` (v3) | `hard` retries forever; `soft` fails after `timeo × retrans`. NFSv4 server lease/grace = `90 s` (attr cache `3–60 s`). |
