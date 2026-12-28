# TCP, MSS, MTU & Switch/Router Buffers

---

## 1. TCP Mechanics & Throughput

| Concept | Definition |
|---------|------------|
| **3-Way Handshake** | `SYN -> SYN-ACK -> ACK`; negotiates initial sequence numbers, **MSS**, **Window Scaling** (RFC 7323), and **SACK**. |
| **Flow Control (`rwnd`)** | Receiver-advertised receive window. Standard 16-bit field caps at `64 KB`; **Window Scaling** shifts up to `1 GB` for high-BDP links. |
| **Congestion Control (`cwnd`)** | Sender-side limit (Slow Start, Congestion Avoidance, Fast Retransmit/Recovery; **CUBIC**, **BBR**). |
| **BDP (Bandwidth-Delay Product)** | $\text{BDP} = \text{Bandwidth (bps)} \times \text{RTT (s)} / 8$. Minimum TCP window needed to fill a pipe (e.g., `1 Gbps × 50 ms = 6.25 MB`). |
| **SACK (Selective ACK)** | Allows receiver to acknowledge non-contiguous blocks so only lost segments are retransmitted. |

---

## 2. MTU, MSS & Path MTU Discovery (PMTUD)

| Metric | Standard Ethernet (1500 B MTU) | Notes |
|--------|-------------------------------|-------|
| **IPv4 MSS** | `1460 B` (`1500 - 20 IP - 20 TCP`) | Subtract another `12 B` if TCP timestamps are enabled (`1448 B`). |
| **IPv6 MSS** | `1440 B` (`1500 - 40 IPv6 - 20 TCP`) | IPv6 routers do not fragment; PMTUD (ICMPv6 Type 2 *Packet Too Big*) is mandatory. |
| **Tunnel Overhead** | GRE `+24 B`, IPsec `+50–73 B`, VXLAN `+50 B`, MPLS `+4 B/label` | Encapsulation shrinks effective inner MTU; causes silent drops if PMTUD ICMP is blocked (**PMTUD blackhole**). |
| **TCP MSS Clamping** | Rewrites the MSS option in `SYN` / `SYN-ACK` packets | Cisco: `ip tcp adjust-mss 1360` on tunnel/WAN interfaces; Junos: `set security flow tcp-mss ipsec-vpn mss 1350` (or `all-tcp`). |

---

## 3. Switch & Router Buffers, Microbursts & QoS

| Concept | Behavior & Design Impact |
|---------|--------------------------|
| **Buffer Architecture** | Switches use **shared packet buffers** (or per-ASIC/port buffers). Deep-buffer switches absorb bursty storage/WAN fan-in; shallow-buffer switches prioritize ultra-low latency. |
| **Microbursts** | Sub-millisecond traffic spikes (e.g., `10G -> 1G` speed mismatch or many-to-one incast) that overflow shallow buffers and cause **tail drops** even when average utilization looks low. |
| **Bufferbloat** | Oversized, unmanaged buffers that queue packets for hundreds of milliseconds instead of dropping/marking—destroys latency for voice/interactive traffic. |
| **WRED / ECN** | **WRED** drops packets probabilistically before the queue fills; **ECN** marks IP/TCP headers (`CE` / `ECE`) so senders back off *without* packet loss. |
| **QoS Queueing** | **LLQ / Priority Queue** (strict priority for VoIP/control), **CBWFQ / WRR** (weighted bandwidth shares for business/bulk), and **shaping** (smooths bursts to a CIR) vs. **policing** (hard-drops/marks excess). |

---

## 4. Verification

| Goal | Cisco | Junos |
|------|-------|-------|
| Interface MTU & drops | `show interfaces <if>` (*MTU*, *output drops*) | `show interfaces <if> extensive` (*MTU*, *Tail drops*) |
| TCP MSS / Path MTU | `show ip tcp transactions` / `ping <ip> size 1472 df-bit` | `ping <ip> size 1472 do-not-fragment` |
| QoS queue drops | `show policy-map interface <if>` | `show interfaces queue <if>` |
