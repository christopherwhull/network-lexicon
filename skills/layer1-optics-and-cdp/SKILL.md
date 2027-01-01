---
name: layer1-optics-and-cdp
description: >
  Layer 1 optical transceiver (SFP/QSFP DOM/DDM) TX/RX power diagnostics and
  L2 CDP/LLDP neighbor discovery across Cisco, Juniper, Check Point, F5 BIG-IP
  (including vCMP host vs. guest), and Linux hosts. Triggers on: "transceiver",
  "SFP power", "optical power", "dBm", "show interfaces diagnostics optics",
  "ethtool -m", "CDP neighbor", "LLDP", "vCMP CDP".
---

# Layer 1 Optics (DOM/DDM) & CDP/LLDP Neighbor Discovery

## 1. Optical Transceiver Power (TX/RX dBm)

| Platform | Command |
|---|---|
| **Cisco (IOS-XE / NX-OS / IOS-XR)** | `show interfaces transceiver` / `show interfaces <if> transceiver detail` *(IOS-XR: `show controllers <if> phy`)* |
| **Juniper (Junos)** | `show interfaces diagnostics optics <if>` |
| **Check Point (Gaia)** | `ethtool -m <ethX>` |
| **F5 BIG-IP (`tmsh` / bash)** | `tmsh show net interface all-properties` *(or `ethtool -m <if>` in bash)* |
| **Linux Hosts** | `ethtool -m eth0` |

## 2. Optical Loss Budgets (MMF vs. SMF) & `dB` vs. `dBm`
- **`dBm` (Absolute) vs. `dB` (Relative):** `dBm` is absolute power relative to `1 mW` (`0 dBm = 1 mW`). `dB` is relative loss/gain (`TX dBm - RX dBm = Loss dB`); every **`3 dB`** loss = **50%** power reduction.
- **MMF (`OM3/OM4`, `850 nm`, `10G-SR`):** `~2.6–3.0 dB` max total channel loss (`~3.0 dB/km` + `~0.5–0.75 dB` per connector).
- **SMF (`OS2`, `1310/1550 nm`, `10G-LR`):** `~6.0–6.5 dB` max channel loss (`~0.35 dB/km` @ `1310 nm`, `~0.25 dB/km` @ `1550 nm`, `~0.5 dB` per connector, `~0.1 dB` per splice).
- **Passive Optical TAPs:** `70/30` adds `~1.6–2.0 dB` on the live link (`~5.5 dB` on monitor); `50/50` adds `~3.5 dB`.

## 2. CDP / LLDP Neighbor Discovery (Linux & F5 vCMP)
- **Cisco / Junos:** `show cdp neighbors detail` / `show lldp neighbors detail` (Cisco); `show lldp neighbors` (Junos).
- **Linux (`tcpdump` / `lldpd`):**
  ```bash
  tcpdump -nn -v -s 1500 -c 1 -i eth0 'ether host 01:00:0c:cc:cc:cc or ether proto 0x88cc'
  lldpctl
  ```
- **F5 BIG-IP & vCMP Guests:** Physical switch CDP/LLDP frames terminate on the **vCMP Host** (not inside vCMP Guests unless bridged). Run on the F5 / vCMP Host:
  ```bash
  tcpdump -nn -v -s 1500 -c 1 -ni 0.0 'ether host 01:00:0c:cc:cc:cc or ether proto 0x88cc'
  tmsh show net lldp-neighbors
  ```

## 3. CDP / LLDP Everywhere Internally (The Security Debate)
- **The Security Objection:** Auditors often flag CDP/LLDP as **"information disclosure"** (advertises hostname, management IP, OS version, native VLAN).
- **Why NetOps Keeps It Enabled Internally:**
  - **L2-only non-routable multicast** (`01:00:0c:cc:cc:cc` / `01:80:c2:00:00:0e`) — never crosses a Layer 3 boundary.
  - **Attacker already has L2 access** if they can sniff frames on the wire.
  - **Operational dependency:** VoIP/PoE+ (`LLDP-MED`), wireless APs, ESXi/hypervisors, and automated L1/L2 topology discovery (`show cdp neighbors` / `network-discovery`) rely on it.
- **The Actual Boundary:** Disable on **external/untrusted ISP/DMZ edge ports** (`no cdp enable` / `no lldp transmit`), and keep enabled everywhere internally.
