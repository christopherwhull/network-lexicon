---
name: route-advertisements
description: >
  Read-only inspection and troubleshooting of advertised and received routes on
  Cisco (IOS/IOS-XE, NX-OS, IOS-XR) and Juniper (Junos) devices (BGP & OSPF),
  plus offline CLI output auditing via route_audit.py. Triggers on: "advertised
  routes", "received routes", "show route advertising-protocol", "show ip bgp
  neighbors advertised-routes", "why isn't the prefix advertised", "audit route
  advertisements".
---

# Route Advertisement Inspector (Cisco + Juniper)

- [`references/cisco-commands.md`](./references/cisco-commands.md) — IOS/IOS-XE, NX-OS, IOS-XR commands
- [`references/juniper-commands.md`](./references/juniper-commands.md) — Junos commands & `test policy`
- [`references/diagnosis-playbook.md`](./references/diagnosis-playbook.md) — Decision trees & Cisco ⇄ Junos map
- [`scripts/route_audit.py`](./scripts/route_audit.py) — Offline auditor (`--expect`, `--internet`, `--max-len4/6`, `--aggregate`)
