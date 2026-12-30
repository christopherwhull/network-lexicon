---
name: common-network-skills
description: Cross-platform common network troubleshooting, verification, and diagnostic commands across Cisco (IOS/IOS-XE/NX-OS), F5 BIG-IP, Linux, and Windows. Triggers on: "common network skills", "cross-platform network commands", "Cisco F5 Linux Windows network", "check interface", "check routing table", "check ARP", "check listening ports", "check DNS", "check MTU".
---

# Common Network Skills (Cisco, F5, Linux, Windows)

Quick-reference cross-platform command matrix for everyday network verification and troubleshooting across **Cisco (IOS/IOS-XE/NX-OS)**, **F5 BIG-IP (tmsh + bash)**, **Linux**, and **Windows (PowerShell / CMD)**.

---

## 1. Interfaces, IP Addresses & Link State

| Task | Cisco (IOS / IOS-XE / NX-OS) | F5 BIG-IP | Linux | Windows |
| :--- | :--- | :--- | :--- | :--- |
| **List IPs / Interfaces** | `show ip interface brief` | `tmsh show net self` / `ip addr` | `ip -br addr` | `Get-NetIPAddress` / `ipconfig /all` |
| **Interface Counters / Errors** | `show interface <int>` | `tmsh show net interface` | `ip -s link show <dev>` | `Get-NetAdapterStatistics` |
| **Speed / Duplex / Link** | `show interface status` | `tmsh show net interface all-properties` | `ethtool <dev>` | `Get-NetAdapter` |

---

## 2. Routing Table & Path Verification

| Task | Cisco | F5 BIG-IP | Linux | Windows |
| :--- | :--- | :--- | :--- | :--- |
| **Show Routing Table** | `show ip route` | `tmsh show net route` / `ip route` | `ip route show` | `Get-NetRoute` / `route print` |
| **Longest-Match Lookup** | `show ip route <prefix>` | `ip route get <ip>` | `ip route get <ip>` | `Find-NetRoute -RemoteIPAddress <ip>` |
| **Traceroute / Path** | `traceroute <ip> numeric` | `traceroute -n <ip>` | `traceroute -n <ip>` / `mtr -n <ip>` | `tracert -d <ip>` / `Test-NetConnection <ip> -TraceRoute` |

---

## 3. ARP / Neighbor Discovery & MAC Table

| Task | Cisco | F5 BIG-IP | Linux | Windows |
| :--- | :--- | :--- | :--- | :--- |
| **ARP / Neighbor Cache** | `show ip arp` | `tmsh show net arp` / `ip neigh` | `ip neigh show` | `Get-NetNeighbor` / `arp -a` |
| **MAC Address Table** | `show mac address-table` | `tmsh show net fdb` | `bridge fdb show` | *(N/A on host)* |

---

## 4. Listening Ports, Active Connections & Socket State

| Task | Cisco | F5 BIG-IP | Linux | Windows |
| :--- | :--- | :--- | :--- | :--- |
| **Listening Ports** | `show control-plane host open-ports` | `ss -tulnp` / `netstat -tulnp` | `ss -tulnp` | `Get-NetTCPConnection -State Listen` |
| **Active Connections** | `show tcp brief` | `tmsh show sys connection` | `ss -tanp` | `Get-NetTCPConnection` / `netstat -ano` |
| **Port Reachability Test** | `telnet <ip> <port>` | `nc -zv <ip> <port>` / `curl -vk` | `nc -zv <ip> <port>` | `Test-NetConnection <ip> -Port <port>` |

---

## 5. DNS, MTU & Packet Capture

| Task | Cisco | F5 BIG-IP | Linux | Windows |
| :--- | :--- | :--- | :--- | :--- |
| **DNS Lookup** | `ping <fqdn>` | `dig <fqdn>` / `nslookup <fqdn>` | `dig <fqdn>` / `resolvectl query` | `Resolve-DnsName <fqdn>` |
| **PMTUD / Don't-Fragment Ping** | `ping <ip> size 1472 df-bit` | `ping -M do -s 1472 <ip>` | `ping -M do -s 1472 <ip>` | `ping -f -l 1472 <ip>` |
| **Packet Capture** | `monitor capture` (EPC) | `tcpdump -nni 0.0:nnnp <filter>` | `tcpdump -nn -e -i <dev> <filter>` | `pktmon start --capture` / Wireshark |

---

## 6. Fast Triage Commands by Vantage Point — Check Logging First

Always check local/centralized logs **before** running packet captures—most failures leave an immediate trail in Syslog, LTM, kernel, or firewall session logs.

| Vantage Point | Check Logging First | Fast Triage / State Command |
| :--- | :--- | :--- |
| **Cisco (IOS / IOS-XE / NX-OS)** | `show logging \| last 50` | `show interface status \| i err-disabled\|notconnect` / `show ip bgp summary` |
| **Firewall (PAN-OS / ASA / SRX / Check Point)** | PAN: `show log traffic`<br>ASA: `show logging`<br>SRX: `show log messages`<br>CP: `fw log -t` | PAN: `show session all filter destination <ip>`<br>ASA: `show conn address <ip>`<br>SRX: `show security flow session destination-prefix <ip>`<br>CP: `fw ctl zdebug + drop` |
| **F5 BIG-IP** | `tail -n 100 /var/log/ltm`<br>Look for `monitor status down` (code 01070638), `monitor status up` (code 01070727), and virtual server up/down changes | `tmsh show sys connection cs-server-addr <vip>` / `tmsh show ltm pool <pool> members` |
| **Linux** | `journalctl -xe -n 50` / `dmesg -T \| tail -n 30` | `ss -s` / `ss -tanp \| grep <ip>` / `ip -s link` |
| **Windows** | `Get-WinEvent -LogName System -MaxEvents 20` | `Get-NetTCPConnection -State SynSent,TimeWait` / `Test-NetConnection <ip> -Port <port>` |

**Words or codes?** The words are easier to read, but some systems translate them. Windows shows event text in the system's display language, while the event ID stays the same. In a multilingual environment, search and alert on the code or event ID. On Linux, put `LC_ALL=C` before a command to get its default, untranslated messages.

---

## 7. Linux `ss` (Socket Statistics) Quick Reference

`ss` replaces `netstat` on modern Linux and reads directly from kernel netlink sockets (fast even with tens of thousands of connections).

| Command | What It Shows |
| :--- | :--- |
| `ss -s` | Summary counts by protocol and TCP state (`ESTAB`, `TIME-WAIT`, `SYN-RECV`) |
| `ss -tulnp` | All listening TCP/UDP sockets (`-l`) with numeric ports (`-n`) and owning PID (`-p`) |
| `ss -tanp` | All TCP sockets (listening + established) with numeric addresses and processes |
| `ss -tan state time-wait` | Filter by TCP state (`established`, `syn-sent`, `syn-recv`, `time-wait`, `close-wait`) |
| `ss -tan dst 10.80.12.10:443` | Filter by destination IP/port (or `sport = :443` / `dport = :8443`) |
| `ss -tinp` | Include internal TCP metrics (`rtt`, `cwnd`, `retrans`, `Recv-Q`/`Send-Q` backlogs) |

---

## 8. Fast Reference Card: `netstat` vs `ss` &amp; How to Grep on Each Platform

| Task | Linux (`ss` / `grep`) | Windows (`netstat` / PowerShell) | Cisco (`include` / `section`) | F5 BIG-IP (`tmsh` / `grep`) |
| :--- | :--- | :--- | :--- | :--- |
| **Legacy `netstat` vs Modern** | `netstat -tulnp` → `ss -tulnp` | `netstat -ano` → `Get-NetTCPConnection` | `show tcp brief` | `netstat -tulnp` → `ss -tulnp` / `tmsh show sys connection` |
| **Filter by Port / IP** | `ss -tanp \| grep ':443'` | `netstat -ano \| findstr :443` | `show tcp brief \| include 443` | `tmsh show sys connection \| grep 443` |
| **Case-Insensitive / OR** | `grep -iE "down\|err"` | `findstr /i "down err"` or `Select-String -Pattern "down\|err"` | `show log \| include down\|err` | `grep -iE "down\|err" /var/log/ltm` |
| **Exclude Noise** | `grep -v "127.0.0.1"` | `findstr /v "127.0.0.1"` | `show run \| exclude !` | `grep -v "127.0.0.1"` |
| **Count Matches** | `ss -tan \| grep -c TIME-WAIT` | `(netstat -ano \| findstr TIME_WAIT).Count` | `show ip bgp \| count` (NX-OS) | `tmsh show sys connection \| wc -l` |

---

## 9. HTTP &amp; TLS Handshake Testing (`curl`, `wget`, `openssl`)

| Tool | Command | What It Shows |
| :--- | :--- | :--- |
| **`curl` (verbose TLS + timing)** | `curl -vk https://<host>:443` | Full TLS handshake, negotiated TLS version/cipher, cert chain, and HTTP headers (`-k` skips cert verify) |
| **`curl` (force TLS version)** | `curl -v --tlsv1.2 --tls-max 1.2 https://<host>` | Test if a server still supports/requires TLS 1.2 vs 1.3 |
| **`wget` (verbose / debug)** | `wget -d --spider https://<host>` | Debug HTTP/TLS negotiation and redirect chain without downloading body (`--no-check-certificate` to bypass) |
| **`openssl` (verbose ciphers &amp; TLS errors)** | `openssl s_client -connect <host>:443 -servername <host> -showcerts -state -msg` | Step-by-step TLS state machine, SNI, full cert chain, negotiated cipher, and exact alert/handshake failure |
| **`openssl` (test specific cipher/TLS)** | `openssl s_client -connect <host>:443 -tls1_2 -cipher ECDHE-RSA-AES128-GCM-SHA256` | Verify whether a specific TLS version or cipher suite is accepted or rejected |
