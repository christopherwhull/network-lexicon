# Subnetting & IP Addressing (IPv4 and IPv6)

Use `scripts/subnet_calc.py` (stdlib only) to compute and verify; do not trust mental math for
production plans. Examples use RFC 5737 / RFC 1918 / RFC 3849 documentation space only.

```powershell
python scripts\subnet_calc.py info 192.0.2.77/26
python scripts\subnet_calc.py vlsm 10.10.0.0/24 100 50 25 10 2
python scripts\subnet_calc.py summarize 10.1.0.0/24 10.1.1.0/24 10.1.2.0/24 10.1.3.0/24
python scripts\subnet_calc.py plan6 2001:db8::/32 --prefix 48
```

---

## 1. IPv4 Fundamentals

| Term | Definition |
|------|------------|
| **Prefix length (CIDR)** | Count of network bits: `/24` = mask `255.255.255.0`. Host bits = `32 - prefix`. |
| **Subnet mask / Wildcard** | Mask has contiguous 1s for network bits. **Wildcard** (inverse, used in OSPF `network` statements and ACLs) = `255.255.255.255 - mask` (`/24` -> `0.0.0.255`). |
| **Network / Broadcast address** | First address (all host bits 0) and last (all host bits 1) of a subnet. |
| **Usable hosts** | `2^h - 2` for `/30` and larger blocks. **/31** (RFC 3021) has 2 usable, for point-to-point links. **/32** is a single host/loopback route. |
| **Block size** | `256 - mask octet` in the interesting octet (`/26` -> mask `.192` -> block 64: `.0 .64 .128 .192`). |
| **Supernet / Summary** | Aggregate of contiguous, aligned subnets (`10.1.0.0/24`..`10.1.3.0/24` -> `10.1.0.0/22`). Must be a power-of-two count, aligned on the block boundary. |

### Quick Reference

| Prefix | Mask | Addresses | Usable | Block (octet) |
|--------|------|-----------|--------|---------------|
| /24 | 255.255.255.0 | 256 | 254 | 1 (3rd octet) |
| /25 | 255.255.255.128 | 128 | 126 | 128 |
| /26 | 255.255.255.192 | 64 | 62 | 64 |
| /27 | 255.255.255.224 | 32 | 30 | 32 |
| /28 | 255.255.255.240 | 16 | 14 | 16 |
| /29 | 255.255.255.248 | 8 | 6 | 8 |
| /30 | 255.255.255.252 | 4 | 2 | 4 |
| /31 | 255.255.255.254 | 2 | 2 (P2P) | 2 |
| /32 | 255.255.255.255 | 1 | 1 | 1 |

### Worked Example (`192.0.2.77/26`)
Block size 64 -> network `192.0.2.64`, broadcast `192.0.2.127`, usable `.65`-`.126` (62 hosts).

### VLSM Method
1. Sort requirements largest to smallest.
2. For each, choose the smallest block where `2^h - 2 >= hosts`.
3. Allocate sequentially from the parent, aligned on the block size.
4. Reserve P2P links as `/31` (or `/30`) from a dedicated transit block; loopbacks as `/32` from a dedicated block.
5. Leave contiguous growth space and plan **summarization boundaries** per site/region.

### Special IPv4 Ranges
| Range | Use |
|-------|-----|
| `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` | RFC 1918 private |
| `100.64.0.0/10` | RFC 6598 CGNAT shared space |
| `169.254.0.0/16` | Link-local (APIPA) |
| `127.0.0.0/8` | Loopback |
| `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24` | RFC 5737 documentation |
| `224.0.0.0/4` | Multicast (`224.0.0.5/.6` OSPF, `224.0.0.18` VRRP) |

---

## 2. IPv6 Fundamentals

| Term | Definition |
|------|------------|
| **Address** | 128 bits, 8 hextets. Compress one run of zero hextets with `::`, drop leading zeros (`2001:db8:0:0:0:0:0:1` -> `2001:db8::1`). |
| **Global Unicast (GUA)** | `2000::/3`. Typical: `/32` ISP allocation -> `/48` per site -> `/64` per VLAN. |
| **ULA** | `fc00::/7` (use `fd00::/8` with a random 40-bit Global ID): private, not internet-routable. |
| **Link-local** | `fe80::/10`: auto on every interface; used for neighbor discovery, routing-protocol next hops, and RA. |
| **Documentation** | `2001:db8::/32` (RFC 3849). |
| **Multicast** | `ff00::/8` (`ff02::1` all nodes, `ff02::2` all routers, `ff02::5/::6` OSPFv3). **No broadcast** in IPv6. |
| **Loopback / Unspecified** | `::1/128` and `::/128`. Default route is `::/0`. |

### IPv6 Rules of Thumb
- **Every LAN/VLAN is a /64** (SLAAC requires it). Do not use /64 hosts-counting math; plan by **subnet count**.
- **Point-to-point:** `/127` (RFC 6164) is recommended; `/64` also works but exposes ND-exhaustion risk. **Loopbacks:** `/128`.
- **Site allocation:** `/48` per site (65,536 `/64`s); `/56` for small branches; `/60` is common for residential.
- **Nibble alignment:** choose prefix lengths on multiples of 4 (`/48`, `/52`, `/56`, `/60`, `/64`) so boundaries fall on a hex digit and summarize cleanly.
- **Address plan encoding:** embed region, site, function, and VLAN in the 16 subnet bits (e.g., `2001:db8:SSSS:VVVV::/64`).
- **Hosts:** SLAAC (EUI-64 or privacy/stable-opaque), DHCPv6, or static; neighbor discovery (NDP) replaces ARP.

### Worked Example
`2001:db8::/32` -> `/48` sites: `2001:db8:0::/48`, `2001:db8:1::/48` ... `2001:db8:ffff::/48` (65,536 sites). Site `2001:db8:1::/48` -> VLAN 10 = `2001:db8:1:a::/64`.

---

## 3. Summarization & Aggregation
- Summaries must be **aligned**: a `/22` starts on a multiple of 4 in the 3rd octet.
- **Summarize at boundaries** (area border, site edge, BGP aggregation) to cut routing-table size and contain flaps.
- **Trade-off:** summaries can hide failures and attract traffic to a blackhole; pair with a more-specific route, `Null0` discard route for the aggregate, or BFD.
- Verify: `python scripts\subnet_calc.py summarize <nets...>` (output lists multiple prefixes when no single clean summary exists).

---

## 4. Planning Checklist
1. Pick the address family strategy (dual-stack preferred over NAT64 for new builds).
2. Allocate by hierarchy: region -> site -> function (user, server, voice, mgmt, transit, loopback).
3. Reserve dedicated blocks for **loopbacks** (`/32`, `/128`) and **transit links** (`/31`, `/127`).
4. Leave 50%+ growth space; never renumber to resize if avoidable.
5. Document in IPAM; keep documentation examples on reserved ranges only.
