---
name: packet-capture-and-tls
description: >
  Packet capture, TLS decryption, and firewall/load-balancer connection-table
  troubleshooting: tcpdump (-nn -e), tshark, Wireshark (TRANSUM, SSLKEYLOGFILE),
  F5 BIG-IP tcpdump (:nnn/:nnnp), Passive Optical TAPs vs. SPAN, multi-segment
  capture correlation, RST origin tracing (Source IP + MAC + TTL), and targeted
  connection clearing on Check Point, F5, Cisco ASA/FTD, and Juniper SRX.
  Triggers on: "tcpdump", "wireshark", "tshark", "SSLKEYLOGFILE", "TRANSUM",
  "optical tap", "RST origin", "multi-segment capture", "clear conn", "tmsh show sys connection".
---

# Packet Capture, TLS Decryption & FW/LB Connection Tables

## 1. Passive Optical TAPs (Preferred) vs. Switch SPAN
- **Passive Optical TAP (`70/30` split):** Unpowered glass splitter; zero packet drops under load, captures L1/L2 CRC/runt errors, preserves true wire timing, separates `TX` (`Mon A`) and `RX` (`Mon B`). Install **Day-1** when racking high-usage gear to avoid future maintenance windows.
- **SPAN/RSPAN:** Lowest-priority on switch ASICs; drops packets first during microbursts and oversubscribes when `10G TX + 10G RX` share one `10G` port.

## 2. Cisco SPAN / RSPAN / ERSPAN & Juniper Port Mirroring
```text
! Cisco IOS-XE / Catalyst (Local SPAN)
monitor session 1 source interface Gi1/0/1 both
monitor session 1 destination interface Gi1/0/48 encapsulation replicate

! Juniper Junos (Port Mirroring)
set forwarding-options port-mirroring input rate 1
set forwarding-options port-mirroring family inet output interface ge-0/0/48.0
set interfaces ge-0/0/1 unit 0 family inet filter input MIRROR-ALL
```

## 2. Capture & Analysis Commands
```bash
# tcpdump (with Source MAC -e)
tcpdump -nn -e -s 0 -i eth0 'host 192.0.2.50 and (tcp[tcpflags] & (tcp-syn|tcp-rst|tcp-fin) != 0)' -w cap.pcap

# tshark: flag unexpected RSTs with Source MAC & IP TTL
tshark -r cap.pcap -Y "tcp.flags.reset == 1" -T fields -e frame.number -e eth.src -e ip.src -e ip.dst -e ip.ttl -e tcp.srcport -e tcp.dstport

# F5 BIG-IP tcpdump (:nnn = F5 internal trailer/RST cause, :nnnp = include peer server-side flow)
tcpdump -ni 0.0:nnn -s 0 -w /var/tmp/f5.pcap host 203.0.113.10 and port 443
tcpdump -ni 0.0:nnnp -s 0 -w /var/tmp/f5_peer.pcap host 192.0.2.50
```

## 3. Wireshark `SSLKEYLOGFILE` (TLS 1.2 / 1.3 Decryption) & `TRANSUM`
- **Windows:** `$env:SSLKEYLOGFILE = "$env:USERPROFILE\sslkeylog.log"`
- **Linux/macOS:** `export SSLKEYLOGFILE="$HOME/sslkeylog.log"`
- **Wireshark:** *Edit → Preferences → Protocols → TLS → (Pre)-Master-Secret log filename*.
- **TRANSUM:** Enable *Analyze → Enabled Protocols → TRANSUM* to split latency into **Service Time** (server) vs. **Spread/Network Time** (wire).

## 4. Tracing `RST` Origin & Clearing FW/LB Tables
- **Spoofed Middlebox `RST`:** Firewalls/F5s often spoof the peer's Source IP. Check **Ethernet Source MAC** and **IP TTL** (`tmsh modify sys db tm.rstcause.log value enable` on F5).
- **Targeted Clear (never flush all in prod):**
  - **F5 Filter/Sort:** `tmsh show sys connection cs-client-addr <ip> cs-server-port 443`, `protocol tcp age 300`, or pipe to `awk '{print $1}' | cut -d: -f1 | sort | uniq -c | sort -nr | head -20`
  - **F5 Clear:** `tmsh delete sys connection cs-client-addr <ip>` / `ss-server-addr <ip> ss-server-port <port>`
  - **ASA/FTD:** `clear conn address <ip> port <port>`
  - **Juniper SRX:** `clear security flow session destination-prefix <ip> destination-port <port>`
  - **Check Point:** `fw tab -t connections -u | grep -i <hex-ip>`
