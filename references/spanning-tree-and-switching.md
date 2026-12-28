# Ethernet Frame Switching & Spanning Tree (STP / RSTP / MSTP)

---

## 1. Ethernet Frame Switching

| Concept | Behavior |
|---------|----------|
| **MAC Address Table (CAM)** | Maps `MAC + VLAN -> Interface`. Populated dynamically by inspecting the **source MAC** of every incoming frame. |
| **Aging** | Unused entries age out (Cisco default `300 s`) to keep the table current when hosts move or power off. |
| **Forwarding (Known Unicast)** | Destination MAC found in CAM -> frame forwarded out that single port only (full-duplex, wire speed). |
| **Flooding** | **Unknown unicast** (dest MAC not in CAM), **broadcast** (`FF:FF:FF:FF:FF:FF`), and unregistered **multicast** are flooded out all other ports in the same VLAN. |
| **Store-and-Forward vs. Cut-Through** | **Store-and-forward** buffers the full frame and checks FCS/CRC before forwarding (drops bad frames); **cut-through** forwards as soon as the destination MAC is read (lower latency, cannot drop bad frames mid-flight). |
| **MTU & Jumbo Frames** | Standard Ethernet payload MTU is `1500 B` (`1518 B` frame, `1522 B` with 802.1Q tag). Jumbo frames (`9000`–`9216 B`) are used for iSCSI/storage/VXLAN/MPLS underlay—must match end-to-end. |
| **Storm Control** | Rate-limits broadcast, multicast, or unknown-unicastpps/bps on access ports to contain loops or noisy NICs. |

---

## 2. Spanning Tree Protocol (STP)

Prevents Layer 2 loops in redundant switched topologies by blocking redundant paths while keeping them ready for failover.

| Standard | Name | Key Behavior |
|----------|------|--------------|
| **802.1D** | Classic STP | Single instance; slow convergence (`30–50 s`: Listening `15 s` + Learning `15 s`). |
| **802.1w** | RSTP / Rapid-PVST+ | Sub-second to few-second convergence via Proposal/Agreement handshake; Cisco **Rapid-PVST+** runs one instance per VLAN. |
| **802.1s** | MSTP | Maps multiple VLANs into a few STP instances (e.g., `MST1`, `MST2`) to reduce CPU/BPDU overhead at scale. |

### Root Bridge Election & Port Roles
1. **Root Bridge:** Lowest **Bridge ID** (`Priority + Extended System ID (VLAN) + Base MAC`). Default priority is `32768`; set **Root** to `4096` (or `0`) and **Backup Root** to `8192`.
2. **Root Port (RP):** Best path (lowest root path cost) from a non-root switch toward the Root Bridge.
3. **Designated Port (DP):** Best port on each segment forwarding traffic away from the Root Bridge.
4. **Alternate / Backup Port (Discarding/Blocking):** Redundant port held in reserve; **Alternate** receives superior BPDUs from another switch, **Backup** from the same switch.
5. **16-Hop Ceiling:** Classic STP diameter assumption limits networks to **~16 switching hops** (critical in large rings or deeply cascaded switches).

### STP Safeguards (Best Practices)
- **PortFast / Edge Port:** Placed on access ports connected to end hosts (skips Listening/Learning).
- **BPDU Guard:** Err-disables an edge port if it receives a BPDU (prevents rogue switches).
- **Root Guard:** Prevents a downstream port from becoming a Root Port (blocks superior BPDUs).
- **Loop Guard:** Prevents an Alternate/Blocking port from transitioning to Forwarding if BPDUs stop arriving due to a unidirectional link failure.

---

## 3. Cisco IOS-XE Config & Verification

```text
spanning-tree mode rapid-pvst
spanning-tree vlan 10,20,30 priority 4096
spanning-tree portfast default
spanning-tree portfast bpduguard default
!
interface GigabitEthernet1/0/1
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 spanning-tree bpduguard enable
```

| Goal | Command |
|------|---------|
| STP summary & root | `show spanning-tree` / `show spanning-tree root` |
| Per-VLAN detail | `show spanning-tree vlan 10` |
| Blocked/inconsistent ports | `show spanning-tree inconsistentports` |
| MAC table | `show mac address-table` / `show mac address-table interface Gi1/0/1` |
| Interface counters / CRC | `show interfaces Gi1/0/1 counters errors` |
