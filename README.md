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
- `references/protocols-and-routing.md` — L2 switching (incl. native VLAN hardening, LACP flow pinning, STP hop ceiling), L3 routing & FHRP, SD-WAN, wireless, security, and F5 BIG-IP/ADC terminology including reverse proxy, full proxy, and load balancer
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
- `docs/f5-bigiq-overview.md` — BIG-IQ iHealth QKView relay and controlled BIG-IP image staging into restricted environments
- `docs/f5-viprion-vcmp-upgrade-runbook.md` — VIPRION host and vCMP guest upgrades, with GTM/DNS then APM/VPN service priority
- `docs/f5-velos-f5os-host-tenant-upgrade-runbook.md` — VELOS controller, partition, and BIG-IP tenant upgrade sequence
- `docs/f5-big-ip.html#tls-cipher-logger` — TLS negotiated-cipher logging and PCI history
- `scripts/subnet_calc.py` — stdlib subnet/VLSM/summary/IPv6 planning helper
- `scripts/route_audit.py` — stdlib offline auditor for pasted Cisco/Junos route output (`samples/` included)
- `scripts/sync_skills.py` — refreshes `skills/` from the original skill folders (`--check` only reports)
- `skills/` — focused network skills, listed below
- `project.json` — Standalone project manifest and maintenance rules

## Network Skills

Eighteen focused skills live under `skills/`. Each works on its own.

- **Switching & Layer 1**
  - [`catalyst-nexus-switching`](./skills/catalyst-nexus-switching/SKILL.md): Catalyst 9000 and Nexus 9000: vPC, stacking, drops, MAC flapping
  - [`arp-and-gratuitous-arp`](./skills/arp-and-gratuitous-arp/SKILL.md): ARP, gratuitous ARP, proxy ARP, IPv6 NDP
  - [`icmp-redirects-and-cisco`](./skills/icmp-redirects-and-cisco/SKILL.md): ICMP redirects and Cisco interface hardening
  - [`layer1-optics-and-cdp`](./skills/layer1-optics-and-cdp/SKILL.md): Optical power, loss budgets, CDP and LLDP
- **Routing & addressing**
  - [`routing-ospf-bgp-mpls`](./skills/routing-ospf-bgp-mpls/SKILL.md): OSPF, BGP, and MPLS design and checks
  - [`route-advertisements`](./skills/route-advertisements/SKILL.md): Advertised and received routes on Cisco and Junos, with an offline auditor
  - [`ip-addressing-and-subnetting`](./skills/ip-addressing-and-subnetting/SKILL.md): IPv4 and IPv6 subnetting, reserved ranges, calculator
- **Load balancing, TLS & captures**
  - [`f5-bigip-ltm`](./skills/f5-bigip-ltm/SKILL.md): F5 reverse-proxy/full-proxy behavior, load balancing, monitors, TCP profiles, SNAT, triage
  - [`tls-handshake-diagnostics`](./skills/tls-handshake-diagnostics/SKILL.md): Certificate, trust, mTLS, and cipher failures
  - [`packet-capture-and-tls`](./skills/packet-capture-and-tls/SKILL.md): tcpdump, Wireshark, TLS decryption, connection tables
- **Performance & timers**
  - [`qos-buffers-and-telemetry`](./skills/qos-buffers-and-telemetry/SKILL.md): QoS, buffers, NetFlow, syslog, multicast
  - [`nfsv3-and-os-tcp-tuning`](./skills/nfsv3-and-os-tcp-tuning/SKILL.md): NFSv3 low ports, OS TCP and NIC tuning
  - [`timeouts-and-timers`](./skills/timeouts-and-timers/SKILL.md): Default timeouts across protocols and devices
- **Video**
  - [`iptv`](./skills/iptv/SKILL.md): Headends, video multicast, ad splicing, QAM, PON, MoCA
- **Operations & data**
  - [`common-network-skills`](./skills/common-network-skills/SKILL.md): Everyday commands on Cisco, F5, Linux, and Windows
  - [`network-audit-and-inventory`](./skills/network-audit-and-inventory/SKILL.md): Inventory, config diffs, CMDB reconciliation
  - [`application-dictionaries`](./skills/application-dictionaries/SKILL.md): Mapping applications to VIPs, ports, and owners
  - [`solarwinds-excel-visio-pipeline`](./skills/solarwinds-excel-visio-pipeline/SKILL.md): Moving data between SolarWinds, Excel, and Visio

To install one in Claude Code, copy its folder into your skills folder:

```bash
git clone https://github.com/christopherwhull/network-lexicon
mkdir -p ~/.claude/skills
cp -r network-lexicon/skills/f5-bigip-ltm ~/.claude/skills/
```

Device commands have not all been run on real equipment. Check them against your platform and release.

## Agent Discovery

- **Google Antigravity:** Loaded directly from `network-lexicon/` via workspace `.agents/skills.json` (`path: "."`, `include_only: ["network-lexicon"]`, while excluding `"network-lexicon"` from `.claude/skills` to avoid duplicate discovery).
- **Claude Code:** Bridged via NTFS directory junction at `.claude/skills/network-lexicon` → `C:\Users\johnsmith\Projects\network-lexicon`.

## Maintenance

- Files in `skills/` are copies. Edit the original skill folder beside this repo, then run `python scripts/sync_skills.py`.
- Keep `SKILL.md`'s Reference Catalog and Quick Reference aligned whenever adding terms or files under `references/`.
- Log meaningful updates in `C:\Users\johnsmith\Projects\logger.json` (`date`, `time`, `action`, `detail`).
- Do not embed real customer IPs, credentials, or production inventories in examples.
