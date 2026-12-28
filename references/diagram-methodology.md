# Multi-Layer Network Diagramming Methodology

Standards for separating protocol layers, choosing page layouts, drawing combined diagnostic
views, and mapping diagrams into `cisco-visio` JSON specs. Adapted from Kevin Dooley's
*The no-sweat guide to network topology* (Auvik, 2024) and aligned with enterprise Visio
documentation practices.

---

## 1. Core Rule: Separate Protocol Layers

Never try to cram routing, VLANs, STP, physical ports, patch panels, and rack layouts onto a
single sheet. Draw separate diagrams for each layer—clarity always beats fitting everything
on one page:

1. **Start with Layer 3** — routing, subnets, security boundaries, and HA gateways.
2. **Follow with Layer 2** — switches, trunks, VLAN assignments, LACP bundles, and STP state.
3. **Finish with Layer 1** — physical ports, cable media, patch-panel mappings, and front/rear rack elevations.
4. **Scale via hierarchy** — for large networks, draw one high-level **zone overview** diagram showing how security/functional zones interconnect, then produce separate detail sheets per zone.

> **Exception:** A **Combined Layer 2/3 Diagram** (Section 5) is used only when diagnosing
> interactions between Layer 2 and Layer 3 on combined L2/L3 switches.

---

## 2. Layer 3 Diagram Rules

- **Include:** IP subnets/segments, routers, firewalls, load balancers/ADCs, **Layer 3 switches only when acting as routers**, and FHRP redundancy.
- **Exclude:** Pure Layer 2 switches and 802.1Q trunk indicators (they obscure L3 reachability).
- **FHRP notation:** Show router redundancy protocols (HSRP, VRRP, GLBP) as an **elongated dashed ellipse/ring** enclosing the redundant router interfaces/members in the HA group.
- **Organizational & security boxes:** Wrap security zones, functional user groups, or application tiers in clearly labeled boxes so traffic paths and trust boundaries stand out immediately.
- **Layout ordering (pick one deliberately):**
  - **Security Order:** Public Internet / untrusted networks at the **top**; most privileged internal/user networks at the **bottom**; equal-trust segments at equal elevation.
  - **Traffic-Flow Order:** Clients/users on **one side** and servers/backends on the **other**, with parallel traffic tiers aligned adjacent to each other.
  - **WAN Hub View:** Place the shared WAN/MPLS/SD-WAN transport cloud in the **center** and remote sites around the perimeter.
- **Perpendicular-Axis Convention:** Draw standard user and server segments along **one primary axis** (all horizontal or all vertical). Reserve the **perpendicular axis** exclusively for special cross-cutting segments—for example, drawing a shared **Server Management** segment vertically down the left side so it is unmistakably distinct from horizontal production tiers.
- **Overlay Diagrams:** Keep a clean base L3 diagram (VLANs/subnets, routers, firewalls), then produce separate overlays when needed for:
  - Routing protocol design (OSPF areas, BGP ASNs/peering, redistribution boundaries)
  - VPN / IPsec / SD-WAN tunnels
  - Key application data flows

---

## 3. Layer 2 Diagram Rules

- **Include:** Switches, inter-switch links, 802.1Q trunks, allowed VLAN lists, LACP/Port-Channel bundles, and STP parameters (Root Bridge, Backup Root, bridge priorities, non-default port costs).
- **Use callout boxes:** Trunk VLAN lists and STP metrics quickly clutter connector labels; place detailed tables or notes in callout boxes beside the relevant switch or trunk.
- **Symmetric redundant placement:** Redundant switch pairs should sit either side-by-side or in mirrored parallel positions so failover symmetry is obvious.
- **Link weight = speed:** Encode link speed with line thickness (faster links = thicker lines, e.g., `1G` thin, `10G` medium, `40G`/`100G` thick).
- **Optional media color coding:** Technically Layer 1, coloring fiber vs. copper (e.g., fiber red or orange, copper blue or gray) is acceptable on Layer 2 diagrams when it aids troubleshooting without causing clutter.

---

## 4. Layer 1 Diagram Rules

- **Include:** Exact physical port numbers on both ends, cable/media types (`SMF OS2`, `MMF OM3/OM4`, `Cat6`/`Cat6A`, `DAC`), link speeds (line weight), and **patch-panel-to-switch/device mappings**.
- **Color by cable type:** Assign a distinct color (and legend entry) to each cable family when mixing fiber, Cat5e/6/6A/7 copper, and DAC/AOC links.
- **Cabinet / Rack Elevations:** Data-center and MDF/IDF designs should include front (and rear, where cabling/power matters) cabinet layouts matching physical EIA-310 rack units (`U1` at bottom) so remote hands can locate devices unambiguously.

---

## 5. Combined Layer 2/3 Diagrams (Diagnostic Exception)

A pure Layer 3 diagram can make cascaded L2/L3 switches look falsely redundant (appearing
one hop apart with multiple parallel paths), while hiding real packet-forwarding hops or
HSRP path asymmetry.

**When to draw one:**
- Investigating whether traffic from `A → B` takes the same path as `B → A` across redundant HSRP/VRRP gateways.
- Exposing hidden serial L2 cascading between switches that appear directly connected at L3.

**How to draw one:**
- Draw an outer box for each combined **Layer 2/3 switch**.
- Inside each box, show the **VLAN segments** connected to an internal **Layer 3 router icon**.
- Connect VLAN bars between switch boxes via trunk lines so both physical/L2 hops and logical L3 routing roles appear together.
- Always pair a Combined L2/3 view with separate pure L2 and pure L3 diagrams—it complements them rather than replacing them.

---

## 6. Whiteboard Shorthand vs. Visio Masters

Start design reviews on a whiteboard before spending time polishing Visio shapes.

| Role | Whiteboard Shorthand | Visio Master (`CISCONETWORKSHAPES_M.VSSX`) |
|------|----------------------|---------------------------------------------|
| Untrusted / Summary Network (Internet, WAN, user VLANs) | Cloud | `Cloud` |
| Layer 3 Router | Circle with `X` inside | `Router` / `ASR 1000 series` |
| Layer 3 Switch (acting as router/core) | Circle (L3) or switch + router box (Combined L2/3) | `Layer 3 switch` |
| Layer 2 Switch | Rectangle with opposing horizontal arrows | `Workgroup switch` |
| Firewall | Circle/box with `>` inside (or brick mark) | `Firewall` / `ASA 5500` |
| Bridge | Hourglass / pinched box | *(Legacy; normally represented by switch)* |
| Server | Vertical rectangle with drive bays | `Software based server` / `File server` |
| Terminal / Workstation | Box on wide base | `Workstation` / `PC` |
| IP Phone *(modernized from legacy mux)* | Triangle | `IP phone` |
| Hub *(legacy)* | Vertical line with outward arrows | *(Rarely deployed)* |

---

## 7. Direct Mapping to `cisco-visio` JSON Specs

| Methodology Concept | `cisco-visio` Feature / Field |
|---------------------|-------------------------------|
| Security Order / Traffic-Flow Order bands | `node.tier` (`wan`, `dmz`, `core`, `distribution`, `access`, `datacenter`, `management`) or explicit `x`/`y` |
| Organizational / Security Zone boxes | `textBoxes[]` with `id` starting with `tier-` (sent to back in z-order) |
| Perpendicular Management segment | Dedicated vertical `textBoxes[]` or side column placed perpendicular to horizontal data tiers |
| FHRP elongated ellipse | Page-level `fhrp[]` (`protocol`, `members[]`, `groups[]`, `captionPos`) |
| Trunk VLANs, STP root/priorities, config snippets | Node `notes` callouts (`notesSide`, `notesWidth`) + `vlans[]`/`ssids[]` with `"generateFrom": "vlans-ssids"` |
| Link speed / media encoding | `linkType` (color/pattern/weight), `color` hex override, `bandwidth`, and `diagonal: true` |
| Crossing redundant pair labels | Staggered `labelPos` (`0.30` / `0.70` or `0.33` / `0.67`) |
| Layer 1 Cabinet / Rack Layouts | Separate page with `"type": "rack"`, `racks[]`, `face: "rear"`, `racksFrom`, and `racksCsv` |
| Overlay Diagrams (routing, VPN, SD-WAN) | Separate page reusing base node IDs with `linkType: "overlay"`, `"control"`, and `tloc` transport colors |
