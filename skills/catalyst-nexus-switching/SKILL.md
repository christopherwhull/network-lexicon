---
name: catalyst-nexus-switching
description: >
  Cisco Catalyst 9000 (IOS-XE) and Nexus 9000 (NX-OS) switching platforms: Nexus vPC
  design and failure behavior, Catalyst stacking and StackWise Virtual, output drops,
  MAC flapping, high CPU, control-plane capture, and IOS-XE vs. NX-OS command
  differences. Use when designing, configuring, or troubleshooting these switches.
  Triggers on: "Catalyst 9300", "Catalyst 9500", "Catalyst 9000", "Nexus 9000", "vPC",
  "peer-link", "peer-keepalive", "orphan port", "StackWise", "StackWise Virtual", "SVL",
  "dual-active", "switch stack", "output drops", "softmax", "MAC flapping",
  "Ethanalyzer", "NX-OS equivalent".
---

# Catalyst & Nexus Switching

Load only the reference that fits the task:

| Reference | Use it for |
|---|---|
| [`references/triage.md`](./references/triage.md) | **Start here for any fault.** Order of checks, log messages, symptom to cause, output drops, MAC flaps, high CPU, control-plane capture |
| [`references/nexus-vpc.md`](./references/nexus-vpc.md) | vPC parts, config, what happens in each failure, consistency checks, orphan ports, routing over vPC |
| [`references/catalyst-stacking.md`](./references/catalyst-stacking.md) | Catalyst 9300 stacks, StackWise Virtual, dual-active detection, recovery mode |
| [`references/ios-xe-vs-nxos.md`](./references/ios-xe-vs-nxos.md) | Command and behavior differences for people who work on both |

Public page with a vPC failure diagram: <https://christopherwhull.github.io/network-lexicon/catalyst-nexus-switching.html>

## Which redundancy design is it?

| | StackWise (cables) | StackWise Virtual | vPC |
|---|---|---|---|
| Platform | Catalyst 9300 and similar access switches | Catalyst 9400, 9500, 9600 pairs (check model support) | Nexus pairs |
| Control plane | One active switch runs the stack | One active switch runs the pair | **Two independent switches** |
| Configuration | One | One | **Two. Keep them matching** |
| Management address | One | One | One per switch |
| Bundle to a downstream device | Ordinary port-channel across members | Ordinary port-channel across both chassis | `vpc <number>` on both peers |
| Split-brain protection | Stack ring | Dual-active detection links | Peer-keepalive |

## Working rules

1. **Ask for platform, model, and software release first.** Limits, counters, and defaults change between releases.
2. **Check both vPC peers.** A change on one Nexus is only half a change. A stack or StackWise Virtual pair needs it once.
3. **Lead with the words in a log message and mention the code.** Codes help when message text is translated or reworded.
4. **Read-only first.** Give `show` commands before any change. Warn before anything that reloads a switch, flaps a peer-link or SVL, or changes a stack or vPC role.
5. **Never create a loop to test one.** Leave spanning tree on even when every uplink is a vPC or a cross-chassis port-channel.
6. **Know what is sourced.** Each reference ends with its Cisco sources and a "Not confirmed" list of items from general practice. Tell the user when advice rests on an unconfirmed item. No command here has been run on a live switch.
7. Use documentation address ranges (RFC 5737, RFC 1918) in examples.

## Related skills

- `network-lexicon`: spanning-tree concepts, root placement, and guards (`references/spanning-tree-and-switching.md`)
- `route-advertisements`: BGP and OSPF route checks
- `qos-buffers-and-telemetry`: QoS markings, microbursts, multicast
- `layer1-optics-and-cdp`: optics readings and neighbor discovery
- `icmp-redirects-and-cisco`: `ip redirects` on SVIs
- `network-audit-and-inventory`: serial numbers and end-of-life checks
- `cisco-visio`: drawing the topology or rack
- Multicast on IOS and NX-OS, including vPC: <https://christopherwhull.github.io/network-lexicon/multicast-command-reference.html>
