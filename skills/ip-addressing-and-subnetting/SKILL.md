---
name: ip-addressing-and-subnetting
description: >
  IPv4 and IPv6 subnetting, VLSM, CIDR summarization, IPAM/PTR reverse-DNS
  hygiene, and IANA/IETF reserved, lab-benchmarking, and documentation IP/ASN
  ranges (RFC 5737, 3849, 2544, 5180, 1918, 6598, 5398, 6996). Includes
  stdlib subnet_calc.py. Triggers on: "subnet", "CIDR", "VLSM", "IPv6 addressing",
  "reserved IP", "RFC 5737", "1.1.1.1", "CGNAT", "PTR", "IPAM".
---

# IP Addressing, Subnetting & Reserved Ranges

## Reference & Tool Catalog
- [`references/subnetting-ipv4-ipv6.md`](./references/subnetting-ipv4-ipv6.md) — IPv4 CIDR/mask/wildcard/VLSM/summarization, IPv6 `/48`→`/64`→`/127` planning, checklist
- [`references/reserved-and-lab-ranges.md`](./references/reserved-and-lab-ranges.md) — Documentation, lab benchmarking, private, CGNAT, link-local, multicast, Class E, doc/private ASNs, and IPAM `PTR` hygiene
- [`scripts/subnet_calc.py`](./scripts/subnet_calc.py) — Stdlib calculator (`info`, `split`, `vlsm`, `summarize`, `contains`, `plan6`)

## Quick CLI
```powershell
python scripts/subnet_calc.py info 192.0.2.77/26
python scripts/subnet_calc.py vlsm 10.10.0.0/24 100 50 25 10 2
python scripts/subnet_calc.py summarize 10.1.0.0/24 10.1.1.0/24 10.1.2.0/24 10.1.3.0/24
python scripts/subnet_calc.py plan6 2001:db8::/32 --prefix 48
```
