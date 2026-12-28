# OSPF (OSPFv2 for IPv4, OSPFv3 for IPv6)

Link-state IGP. Specs: RFC 2328 (OSPFv2), RFC 5340 (OSPFv3). Metric = **cost**.
Administrative distance (Cisco) = **110**.

---

## 1. Core Concepts

| Term | Definition |
|------|------------|
| **Router ID (RID)** | 32-bit unique ID (dotted-decimal). Pick explicitly (`router-id 10.255.0.1`), typically the `Lo0` address. Required even in OSPFv3. |
| **Area** | Flooding/LSDB boundary. **Area 0** is the backbone; all other areas must connect to it (or via a virtual link, avoided where possible). |
| **ABR / ASBR** | **Area Border Router** connects areas (originates Type 3 summaries). **AS Boundary Router** redistributes external routes (Type 5/7). |
| **LSA types** | 1 Router, 2 Network (DR), 3 Summary (inter-area), 4 ASBR-summary, 5 External, 7 NSSA External. OSPFv3 adds 8 Link, 9 Intra-Area-Prefix. |
| **Neighbor vs. Adjacency** | Neighbors reach 2-Way; adjacency (Full) forms with the DR/BDR on broadcast segments and with every neighbor on point-to-point. |
| **DR / BDR** | Elected on **broadcast/NBMA** segments (highest priority, then highest RID; non-preemptive). Priority `0` = never DR. Avoid with `ip ospf network point-to-point` on routed links. |
| **Network types** | Broadcast (Ethernet default), Point-to-Point (preferred for P2P Ethernet), NBMA, Point-to-Multipoint. |
| **Cost** | `reference-bandwidth / interface-bandwidth`. Default reference **100 Mbps** makes 1G/10G equal (cost 1): set `auto-cost reference-bandwidth 100000` (or higher) **consistently on all routers**. |
| **Timers** | Hello/Dead: 10/40 s broadcast & P2P, 30/120 s NBMA. Must match to form adjacency. |
| **Multicast groups** | v2: `224.0.0.5` (all OSPF), `224.0.0.6` (DR/BDR). v3: `ff02::5`, `ff02::6`. |
| **Passive interface** | Advertises the network but forms no adjacencies; default on user/server LAN SVIs. |

### Adjacency Must-Match Checklist
Area ID, subnet/mask (v2), hello/dead timers, authentication, MTU (mismatch stalls in ExStart/Exchange), network type compatibility, stub-area flags, unique RIDs.

### Neighbor States
`Down -> Init -> 2-Way -> ExStart -> Exchange -> Loading -> Full`.
Stuck in **2-Way** is normal for non-DR/BDR pairs; stuck in **ExStart/Exchange** usually means an MTU mismatch.

---

## 2. Area Types

| Type | Blocks | Notes |
|------|--------|-------|
| **Standard** | nothing | Receives all LSAs. |
| **Stub** | Type 5 | ABR injects a default route. |
| **Totally Stubby** (Cisco) | Types 3, 4, 5 | Only default route in; ideal for branches. |
| **NSSA** | Type 5 (allows Type 7) | Lets an ASBR exist in a stub-like area. |
| **Totally NSSA** | Types 3, 4, 5 | NSSA with default-only inter-area. |

Design: keep areas **small and hierarchical**, aggregate at ABRs (`area X range`), put branches in stub/totally-stubby areas.

---

## 3. Cisco IOS-XE Configuration

```text
router ospf 1
 router-id 10.255.0.1
 auto-cost reference-bandwidth 100000
 passive-interface default
 no passive-interface GigabitEthernet0/0/0
 area 10 stub no-summary
 area 10 range 10.10.0.0 255.255.0.0
!
interface GigabitEthernet0/0/0
 ip address 10.0.0.1 255.255.255.252
 ip ospf network point-to-point
 ip ospf 1 area 10
 ip ospf authentication message-digest
 ip ospf message-digest-key 1 md5 <key>
```

```text
! OSPFv3 (address-family model)
router ospfv3 1
 router-id 10.255.0.1
 address-family ipv6 unicast
!
interface GigabitEthernet0/0/0
 ipv6 address 2001:db8:0:1::1/127
 ospfv3 1 ipv6 area 10
 ospfv3 network point-to-point
```

Prefer **interface-level** (`ip ospf <pid> area <n>`) over `network` statements; wildcard masks are only needed for `network` statements.
Authentication: OSPFv2 supports MD5 / HMAC-SHA via key chains; OSPFv3 uses IPsec or the authentication trailer (RFC 7166).

---

## 4. Verification & Troubleshooting

| Goal | Command |
|------|---------|
| Neighbors / states | `show ip ospf neighbor` (`show ospfv3 neighbor`) |
| Interfaces, timers, DR/BDR, cost | `show ip ospf interface brief` / `show ip ospf interface <if>` |
| LSDB | `show ip ospf database` |
| Routes | `show ip route ospf` (O, O IA, O E1/E2, O N1/N2) |
| Process / areas / SPF runs | `show ip ospf` |
| Live debugging | `debug ip ospf adj` (use sparingly) |

Common faults: MTU mismatch (ExStart), timer or area mismatch (no neighbor), auth mismatch, duplicate RID, passive interface on a transit link, inconsistent reference bandwidth, missing ABR summarization causing LSDB bloat.

External metric: **E2** (default) = external cost only; **E1** = external + internal path cost.

---

## 5. Design Guidance
- Backbone-centric hierarchy; avoid virtual links and non-contiguous Area 0.
- `point-to-point` network type on routed links removes DR/BDR election and speeds convergence.
- Tune with **BFD** for sub-second failure detection; use SPF/LSA throttling on large domains.
- Loopback `/32` (`/128`) as RID and management anchor, advertised as passive.
- Summarize inter-area at ABRs; filter/summarize externals at ASBRs.
- OSPF as underlay IGP for iBGP/overlay designs; see [`bgp.md`](./bgp.md).

## 6. Diagram & Naming Conventions
- Annotate area boundaries on the L3 **overlay diagram** (routing protocol design); label ABR/ASBR roles and area IDs on links.
- Use `notes` callouts in `cisco-visio` for `router-id`, area type, and cost overrides.
