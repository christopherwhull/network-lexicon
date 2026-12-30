# Juniper (Junos) Commands: Advertised & Received Routes

Replace `<nbr>` with the neighbor IP, `<pfx>` with a prefix. Default tables: `inet.0` (IPv4
unicast), `inet6.0` (IPv6 unicast); VRFs use `<vrf>.inet.0`. Use `| count`, `| match`,
`| except`, `| no-more` to control output.

---

## 1. BGP: What Are We Advertising?

| Goal | Command |
|------|---------|
| Session health first | `show bgp summary` / `show bgp neighbor <nbr>` / `show bgp group` |
| **Advertised to a neighbor** (after export policy) | `show route advertising-protocol bgp <nbr>` |
| Attributes (next hop, AS path, communities, MED, local-pref) | `show route advertising-protocol bgp <nbr> detail` (or `extensive`) |
| One prefix | `show route advertising-protocol bgp <nbr> <pfx> exact detail` |
| Specific table / IPv6 | `show route advertising-protocol bgp <nbr> table inet6.0` |
| Count | `show route advertising-protocol bgp <nbr> \| count` |
| Counters/policy references | `show bgp neighbor <nbr>` (*Export*, *Import*, *Active/Received/Accepted/Damped prefixes*, *Last error*) |
| Local originations | `show route protocol bgp`, `show route protocol aggregate`, `show route protocol static`, and `show configuration policy-options` |

Notes:
- `advertising-protocol bgp` shows the post-**export policy** result. **Junos advertises nothing over eBGP unless an export policy accepts it**; the default for BGP exports only active BGP routes (iBGP/eBGP learned per rules), not static/direct/IGP routes.
- Only **active** (best) routes are exported. Check `show route <pfx> exact detail` for *Active* and *Announcement bits*.
- Aggregates need contributing (more-specific) routes active; check `show route protocol aggregate`.

## 2. BGP: What Are We Receiving?

| Goal | Command |
|------|---------|
| **Received from a neighbor (pre-import-policy)** | `show route receive-protocol bgp <nbr>` |
| Accepted by import policy (in the table) | `show route receive-protocol bgp <nbr> active-path` *or* `show route protocol bgp` filtered by `<nbr>` via `detail` |
| **Rejected by import policy (hidden)** | `show route receive-protocol bgp <nbr> hidden` / `show route hidden` |
| All path detail | `show route <pfx> exact extensive` (reasons such as *Hidden: rejected by policy*, *Unusable*, *AS path loop*, *Next hop unresolved*) |
| Prefix limits/state | `show bgp neighbor <nbr>` (Prefix limit, *Accepted prefixes*) |
| `keep all` behavior | If inbound routes are discarded with *AS path loop*, check `keep all` in the `bgp` stanza |

Hidden routes usually mean: policy reject, **unresolvable next hop** (no route to it), AS-path loop, or invalid RPKI.

## 3. Policy Verification

| Goal | Command |
|------|---------|
| View a policy | `show policy <name>` and `show configuration policy-options policy-statement <name>` |
| **Dry-run a policy against a prefix** | `test policy <name> <pfx>` (read-only; reports accept/reject and attribute changes) |
| Prefix lists / communities / AS-path groups | `show configuration policy-options prefix-list <name>`; `... community <name>`; `... as-path <name>` |
| BGP config incl. import/export per group/neighbor | `show configuration protocols bgp` (look for `import`/`export` at **global**, **group**, **neighbor** levels; more specific overrides less specific) |
| Applied policy chain | `show bgp neighbor <nbr>` and `show configuration protocols bgp group <name>` |

## 4. OSPF: What Are We Originating?

| Goal | Command |
|------|---------|
| Neighbors/state | `show ospf neighbor` |
| Interfaces | `show ospf interface` |
| **Self-originated LSAs** | `show ospf database advertising-router self` (optionally `detail`) |
| Router / Network LSAs | `show ospf database router` / `network` |
| Inter-area summaries | `show ospf database netsummary` / `summary` |
| External (redistributed) | `show ospf database external` / `nssa` (with `advertising-router self`) |
| ABR/ASBR info | `show ospf overview`, `show ospf route abr` / `show ospf route asbr` *(availability varies by release)* |
| Export policy (redistribution into OSPF) | `show configuration protocols ospf export` and `show configuration policy-options policy-statement <name>` |
| Resulting routes | `show route protocol ospf` |
| OSPFv3 | `show ospf3 neighbor`, `show ospf3 database`, `show route protocol ospf3` |

Junos OSPF: routes are advertised via LSAs from **interfaces placed in an area**; externals require an **export policy**; area ranges are set under `protocols ospf area <id> area-range <pfx>`.

## 5. Output Hygiene
- Add `| no-more` to disable paging; capture to a file for `scripts/route_audit.py`.
- Use `| display set` on configuration output when you need copy/paste-ready lines.
- Prefer `show route <pfx> exact` to avoid longest-match surprises.
