# network-lexicon

Standalone enterprise network engineering lexicon, topology design guide, multi-layer
diagramming methodology, and existing-network mapping runbook. Packaged as an AI agent
skill for both **Google Antigravity** and **Claude Code**.

Promoted from `.claude/skills/network-lexicon/` to a standalone workspace-root project on
`2026-12-28` and enriched with topology archetypes, diagramming methodology, and
network-mapping workflows distilled from Kevin Dooley's *The no-sweat guide to network
topology* (Auvik, 2024).

## Directory Layout

- `SKILL.md` — Skill entry point, triggers, core principles, quick-reference table, and workflow
- `references/topology-and-architecture.md` — Redundancy patterns, campus/DC/WAN/security architectures, physical racks/cabling, and 8-archetype *Use When / Avoid When* selection matrix
- `references/protocols-and-routing.md` — L2 switching (incl. native VLAN hardening, LACP flow pinning, STP hop ceiling), L3 routing & FHRP, SD-WAN, wireless, security, and F5 BIG-IP/ADC
- `references/naming-and-abbreviations.md` — Cisco interface abbreviations, site/device naming conventions, RFC 1918/5737/5398/6996 documentation ranges, and preferred vs. avoided phrasing
- `references/diagram-methodology.md` — L3/L2/L1 & Combined L2/3 separation rules, Security vs. Traffic-Flow ordering, perpendicular-axis convention, overlays, whiteboard shorthand, and `cisco-visio` spec mapping
- `references/network-mapping-runbook.md` — 4-phase runbook (L3 routing crawl, L2 trunks/CDP/LLDP/MAC triage, L1 cabling/cabinets, `cisco-visio` handoff)
- `references/subnetting-ipv4-ipv6.md` — IPv4/IPv6 subnetting, VLSM, summarization, address planning
- `references/ospf.md` — OSPFv2/v3 concepts, areas, config, troubleshooting
- `references/bgp.md` — eBGP/iBGP, route reflectors, best-path, policy, config, troubleshooting
- `references/cisco-commands.md`, `references/juniper-commands.md` — Read-only BGP/OSPF advertised & received route commands
- `references/diagnosis-playbook.md` — Route-advertisement troubleshooting trees & Cisco/Junos command map
- `references/spanning-tree-and-switching.md` — Ethernet frame switching, CAM table, STP/RSTP/MSTP, guards, IOS-XE config
- `references/mpls.md` — MPLS labels, LDP, L3VPN (VRF/RD/RT), L2VPN/EVPN, SR-MPLS, Cisco/Junos verification
- `references/tcp-mss-and-buffers.md` — TCP mechanics, BDP, MTU/MSS clamping, PMTUD, switch buffers, microbursts, QoS
- `references/qos-dscp-cos.md` — DSCP, 802.1p CoS, MPLS EXP mapping, and Cisco MQC vs. Junos CoS
- `references/dhcp-dns-ip-helper.md` — DHCP/DHCPv6, DNS, and IP Helper / DHCP Relay on Cisco & Juniper
- `references/syslog.md` — Syslog transports, severity levels (0–7), and Cisco/Junos config & verification
- `references/netflow.md` — NetFlow v5/v9, IPFIX, sFlow, timers, and Cisco Flexible NetFlow vs. Junos IPFIX
- `scripts/subnet_calc.py` — stdlib subnet/VLSM/summary/IPv6 planning helper
- `scripts/route_audit.py` — stdlib offline auditor for pasted Cisco/Junos route output (`samples/` included)
- `project.json` — Standalone project manifest and maintenance rules

## Agent Discovery

- **Google Antigravity:** Loaded directly from `network-lexicon/` via workspace `.agents/skills.json` (`path: "."`, `include_only: ["network-lexicon"]`, while excluding `"network-lexicon"` from `.claude/skills` to avoid duplicate discovery).
- **Claude Code:** Bridged via NTFS directory junction at `.claude/skills/network-lexicon` → `C:\Users\chris\Projects\network-lexicon`.

## Maintenance

- Keep `SKILL.md`'s Reference Catalog and Quick Reference aligned whenever adding terms or files under `references/`.
- Log meaningful updates in `C:\Users\chris\Projects\logger.json` (`date`, `time`, `action`, `detail`).
- Do not embed real customer IPs, credentials, or production inventories in examples.
