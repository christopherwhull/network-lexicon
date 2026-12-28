# Diagnosis Playbook: Route Advertisements

Walk top-down; stop at the first failed check. Commands are in
[`cisco-commands.md`](./cisco-commands.md) and [`juniper-commands.md`](./juniper-commands.md).

---

## A. "My prefix is not being advertised to peer X" (BGP)

1. **Session up?** Neighbor must be `Established` (Cisco `summary` numeric PfxRcd, Junos `show bgp summary` state). If not: reachability to peer, ASN/IP mismatch, TCP 179 filtering, auth, TTL/multihop, update-source.
2. **Prefix in the local BGP table?**
   - Cisco: `show bgp ipv4 unicast <pfx>`; Junos: `show route <pfx> exact`.
   - Not present -> **origination** problem:
     - Cisco `network` statement needs an **exact** RIB match (add `ip route <net> <mask> Null0` for aggregates); `redistribute` needs a route-map and matching routes; `aggregate-address` needs a contributing more-specific.
     - Junos needs an **export policy** that matches the route source (`from protocol static|direct|ospf|aggregate`); aggregates need active contributors.
3. **Best/active?** Only the best path is advertised. Another path may win (local-pref, AS-path, weight, etc.); check best-path reason.
4. **iBGP split horizon:** iBGP-learned routes are not re-advertised to iBGP peers unless the router is a **route reflector** with those peers as clients (or full mesh).
5. **Outbound policy:** check the per-neighbor route-map / prefix-list / filter-list (Cisco) or export policy chain (Junos: global -> group -> neighbor); dry-run with `test policy <name> <pfx>` (Junos) or `show ip prefix-list <name> <pfx>` / `show route-map` hit counters (Cisco).
6. **Well-known communities:** `no-export` / `no-advertise` on the route suppress advertisement to eBGP / all peers.
7. **Max-prefix / outbound-route-filter (ORF) / peer-group inheritance:** per-neighbor overrides can silently narrow what is sent.
8. **Confirm on the wire:** `advertised-routes` / `advertising-protocol` should list it; if it does, the problem is on the **peer's inbound** side (section B).

## B. "Peer says they are not receiving my prefix" / "I'm not receiving theirs"

1. **Confirm sender-side** (section A, step 8): is it in `advertised-routes`?
2. **Receiver pre-policy table:** Cisco `received-routes` (needs soft-reconfig) / Junos `receive-protocol bgp` shows what arrived.
3. **Receiver post-policy:** Cisco `neighbors <nbr> routes` / Junos `active-path` and `hidden`.
4. **If it arrives but is not accepted:**
   - Import filter rejects (prefix-list length limit such as `le 24`/`le 48`, bogon filter, IRR/RPKI invalid, AS-path regex).
   - **AS-path loop:** own ASN already in path.
   - **Next hop unreachable** (iBGP without `next-hop-self` or IGP coverage; Junos shows hidden *Unusable*/*next hop unresolved*).
   - **Max-prefix** exceeded (session torn down or routes dropped).
5. **If accepted but not used:** another path preferred; or RIB-install failure (`rib-failure` on Cisco; check protocol preference/AD vs static/IGP).

## C. "An unexpected prefix is being advertised" (leak/hijack risk)

1. List what is sent: `advertised-routes` / `advertising-protocol bgp` -> save to file.
2. Audit: `python scripts\route_audit.py out.txt --expect intended.txt --internet --max-len4 24 --max-len6 48` (flags unexpected, too-specific, bogon/private, default).
3. Trace origin of the unexpected prefix:
   - Cisco: `show bgp ipv4 unicast <pfx>` (local origination = weight 32768, next hop `0.0.0.0`; learned = which neighbor/AS path), `show running-config | section router bgp` for `redistribute`/`aggregate-address`/`network`.
   - Junos: `show route <pfx> exact extensive` (protocol, source, learned-from), `show configuration policy-options` for broad `from` terms or missing `then reject` default.
4. **Common leak causes:** missing outbound prefix-list on a transit/peer session, redistribution without a filter, a leaked more-specific from an iBGP/RR path, Junos export policy lacking a final reject, dual-homed customer re-advertising provider routes (no `no-export`/AS-path filter).
5. Fix with an explicit **allow-list outbound policy** (prefix-list of your own aggregates + deny everything else) on every eBGP session.

## D. OSPF: "Route not appearing / unexpected route"
1. Adjacency Full? (`show ip ospf neighbor` / `show ospf neighbor`).
2. Originator: self-originated LSA present? (`database ... self-originate` / `advertising-router self`).
3. Type of LSA: external (E1/E2, N1/N2) means **redistribution** (export policy / `redistribute`); `O IA` means inter-area summary (ABR range); `O` intra-area.
4. Area boundary: stub/totally-stubby/NSSA blocking Type 5; ABR `area range`/summary hiding specifics; filtering (`distribute-list`, `area filter-list`, Junos `import`/`export`).
5. Cost/preference: a better path (AD 110 vs static/iBGP 200/eBGP 20 on Cisco; Junos preference OSPF internal 10, external 150, BGP 170) may win in the RIB.

## E. Cisco ⇄ Junos Command Map

| Intent | Cisco | Junos |
|--------|-------|-------|
| BGP summary | `show bgp ipv4 unicast summary` | `show bgp summary` |
| Advertised routes | `show bgp ipv4 unicast neighbors <nbr> advertised-routes` | `show route advertising-protocol bgp <nbr>` |
| Received (pre-policy) | `... received-routes` (soft-reconfig) | `show route receive-protocol bgp <nbr>` |
| Accepted | `... neighbors <nbr> routes` | `show route receive-protocol bgp <nbr> active-path` |
| Rejected | diff `received-routes` vs `routes` | `... hidden` / `show route hidden` |
| Prefix detail | `show bgp ipv4 unicast <pfx>` | `show route <pfx> exact extensive` |
| Policy test | `show ip prefix-list <name> <pfx>`, `show route-map` | `test policy <name> <pfx>` |
| OSPF self LSAs | `show ip ospf database ... self-originate` | `show ospf database advertising-router self` |
| OSPF neighbors | `show ip ospf neighbor` | `show ospf neighbor` |
| Route preference | Administrative distance (eBGP 20, OSPF 110, iBGP 200) | Preference (OSPF int 10 / ext 150, BGP 170, static 5) |
