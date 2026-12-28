# Multicast, PIM (Sparse / Sparse-Dense / Dense), RP & IGMP

- **IPv4:** `224.0.0.0/4` (`224.0.0.0/24` link-local, `232.0.0.0/8` SSM, `239.0.0.0/8` admin-scoped). **IPv6:** `ff00::/8`.
- **IGMP (v2/v3) / MLD:** Host-to-router group membership. **IGMP Snooping** (enabled by default on Cisco Catalyst/Nexus switches) prevents flooding routed multicast out non-subscribed ports—requires an **IGMP Querier** (or SVI) in the VLAN.
- **Default Cisco Switch Multicast:** Link-local `224.0.0.0/24` (OSPF `.5/.6`, HSRP `.2/.102`, VRRP `.18`, mDNS `.251`) is always flooded within the VLAN.
- **PIM Modes:**
  - **Sparse (`ip pim sparse-mode`):** Pull-only via **Rendezvous Point (RP)** (`*,G` Shared Tree -> `S,G` SPT switchover). Modern standard.
  - **Sparse-Dense (`ip pim sparse-dense-mode`):** Uses Sparse if an RP is known; falls back to Dense if no RP (legacy Auto-RP).
  - **Dense (`ip pim dense-mode`):** Flood-and-prune every 3 min.
- **RPF (Reverse Path Forwarding):** Router only accepts multicast on the interface pointing back toward Source (`S`) or RP in the unicast RIB.
- **Verify:** Cisco `show ip pim neighbor`, `show ip pim rp mapping`, `show ip mroute`, `show ip igmp groups`; Junos `show pim neighbors`, `show pim rps`, `show multicast route`, `show igmp group`.
- **Real-World Use Cases:** **Finance/Trading** (simultaneous ultra-low-latency market-data feeds), **Video Delivery** (IPTV, broadcast, corporate townhalls), **Software Distribution** (PXE/OS imaging to hundreds of hosts), and **Backup/Replication** (cluster heartbeats & parallel node sync).
