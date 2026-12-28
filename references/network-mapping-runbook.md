# Existing-Network Mapping Runbook

Step-by-step discovery workflow for turning a live, undocumented (or stale) enterprise
network into clean Layer 3, Layer 2, and Layer 1 diagrams. Adapted from Kevin Dooley's
*The no-sweat guide to network topology* (Auvik, 2024) and extended with Cisco CLI and
`cisco-visio` handoff steps.

> **Mindset:** Expect multiple draft iterations. Automated discovery tools excel at L2/L3
> links, but rarely know physical cable runs, patch-panel mappings, or conduit shared fate—
> always combine CLI/discovery data with Layer 1 verification.

---

## Phase 1 — Layer 3 Discovery (Core-Outward Routing Crawl)

Start at Layer 3 because routing tables give the cleanest, bounded view of subnets and
next-hop forwarding boundaries.

1. **Pick a central starting device** (core L3 switch, campus router, or primary firewall).
2. **Pull the routing table:**
   - Cisco IOS / IOS-XE / NX-OS routers & L3 switches: `show ip route` (and `show ipv6 route` / `show ip route vrf *` if using VRFs)
   - Cisco ASA / Secure Firewall: `show route`
   - Equivalent command on other vendors (e.g., Juniper `show route`, Palo Alto `show routing route`)
3. **Plot directly connected subnets first:**
   - Draw the starting device and attach each `connected` / `local` route prefix as a segment around it.
   - Record interface, IP/mask, and VRF if applicable.
4. **Place next-hop routers on those segments:**
   - For every route whose next hop is an **IP address** (rather than `connected`/`local`), that next-hop device must sit on one of the directly connected subnets. Add it to that segment.
5. **Recurse outward until the graph closes:**
   - Log into each newly discovered next-hop device and repeat steps 2–4.
   - Stop when every next-hop points to a device you have already mapped (or to an external ISP/WAN boundary you summarize as a Cloud).
6. **Rearrange for readability:**
   - Redraw the rough graph into **Security Order** (Internet at top → most privileged LAN at bottom) or **Traffic-Flow Order** (clients ↔ servers).
   - Add FHRP ellipses (`show standby brief`, `show vrrp brief`, `show glbp brief`), organizational/security boxes, and split large networks into an overview zone map plus per-zone sub-pages.

---

## Phase 2 — Layer 2 Discovery (Switches, Trunks, Neighbors & STP)

Layer 2 is harder to infer from configs alone—**do not assume** every trunk connects to
another switch (some connect to servers/APs/routers) or that every switch-to-switch link is
a trunk.

1. **Start with a central switch** and gather interface/trunk baselines:
   - `show interfaces trunk` (allowed/active VLANs, native VLAN)
   - `show vlan brief`
   - `show etherchannel summary` (LACP/Port-Channel bundles and member ports)
2. **Query dynamic neighbor discovery first (preferred):**
   - Cisco proprietary: `show cdp neighbors detail`
   - Vendor-neutral: `show lldp neighbors detail`
   - Record remote hostname, remote platform, local interface, remote interface, and management IP. *(Where policy permits, temporarily enabling CDP/LLDP across managed switches accelerates the first draft.)*
3. **Fall back to MAC address table triage (when CDP/LLDP is disabled or blocked):**
   - Run `show mac address-table` (export/paste into a spreadsheet and sort by interface).
   - **1 MAC on a port** → likely a single attached endpoint (note: not guaranteed—could be a hub/unmanaged switch with one active host).
   - **Many MACs on a port** → likely an uplink to another switch, AP, or hypervisor vSwitch.
4. **Capture Layer 2 loop-prevention state:**
   - `show spanning-tree` / `show spanning-tree root` — record Root Bridge, Backup Root, bridge priorities, and any non-default port costs or blocking ports.
5. **Iterate and lay out symmetrically:**
   - Walk each newly discovered switch until no new L2 neighbors appear.
   - Position redundant pairs side-by-side or mirrored, scale link thickness by speed (`1G` / `10G` / `40G` / `100G`), and move dense VLAN/STP details into callout boxes.
   - If you suspect hidden cascading or asymmetric gateway paths on L2/L3 switches, draft a diagnostic **Combined Layer 2/3 Diagram** (see [`diagram-methodology.md`](./diagram-methodology.md#5-combined-layer-23-diagrams-diagnostic-exception)).

---

## Phase 3 — Layer 1 Physical & Cabinet Mapping

Automated tools and CLI commands stop short of passive infrastructure. Complete Layer 1 by
combining CLI transceiver/inventory data with physical room/closet inspection:

1. **Collect hardware & optics facts from CLI:**
   - `show inventory` (chassis model, serial numbers, line cards, optics)
   - `show interfaces status` / `show interfaces transceiver` (port speed, duplex, SFP/QSFP type)
2. **Document passive cabling & patch panels:**
   - Trace patch-panel port labels to wall jacks / server ports / switch interfaces.
   - Note cable media (`Cat6`, `Cat6A`, `SMF OS2`, `MMF OM3/OM4`, `DAC`, `AOC`) and conduit/riser paths to spot **shared-fate SPOFs**.
3. **Capture front and rear cabinet elevations:**
   - Record EIA-310 rack units bottom-to-top (`U1` at bottom), device orientation, A/B PDU feeds, UPS locations, and asset tags / serials / install & decom dates.
   - Prepare a CSV matching `cisco-visio`'s `racksCsv` schema (`Rack`, `U`, `Master`/`Model`/`Type`, `Label`, `Asset Tag`, `Serial Number`, `Date Installed`, etc.).

---

## Phase 4 — Handoff to `cisco-visio`

Keep outputs separated by layer as distinct pages (or separate `.vsdx` files):

| Discovery Phase | Target Diagram | `cisco-visio` Spec Elements |
|-----------------|----------------|-----------------------------|
| Phase 1 (L3) | Base L3 topology (+ optional routing/VPN/app-flow overlays) | `nodes[]` (routers, FWs, LBs, L3 switches, clouds), `linkType: "routed"` / `"wan"` / `"overlay"` / `"control"`, `fhrp[]`, `textBoxes[]` (`tier-*` zones) |
| Phase 2 (L2) | L2 switching & trunk topology | `nodes[]` (`Workgroup switch`, `Layer 3 switch`, `AccessPoint`), `linkType: "trunk"` / `"portchannel"` / `"access"`, `vlans[]`/`ssids[]`, `notes` callouts for VLAN lists & STP priorities |
| Phase 3 (L1) | Physical port map & Rack Elevations (Front + Rear) | Separate `"type": "rack"` pages with `racks[]`, `face: "rear"`, `racksFrom`, and `racksCsv` for asset metadata + Visio Shape Data |
| Diagnostic | Combined L2/3 view (only when needed) | Outer switch zone `textBoxes[]` enclosing internal VLAN bars and L3 router icons linked by trunk connectors |

Always inspect generated PNG previews and confirm zero defects via `cisco-visio`'s validator
(`python -m cisco_visio.validate <file.vsdx>`) before publishing.
