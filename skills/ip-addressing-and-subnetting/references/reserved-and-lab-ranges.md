# Reserved, Lab & Documentation IP / ASN Ranges

Never squat on live public IPs like `1.1.1.1` (Cloudflare), `2.2.2.2` (Orange), or `8.8.8.8` (Google) in labs—it causes routing blackholes.

| Purpose | IPv4 Range | IPv6 Range | RFC |
|---|---|---|---|
| **Documentation / Examples** | `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24` | `2001:db8::/32` | RFC 5737 / 3849 |
| **Lab Benchmarking** | `198.18.0.0/15` | `2001:2::/48` | RFC 2544 / 5180 |
| **Private (Internal)** | `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` | `fc00::/7` (`fd00::/8`) | RFC 1918 / 4193 |
| **CGNAT / Shared Space** | `100.64.0.0/10` | — | RFC 6598 |
| **Link-Local** | `169.254.0.0/16` | `fe80::/10` | RFC 3927 / 4291 |
| **Multicast** | `224.0.0.0/4` | `ff00::/8` | RFC 5771 / 4291 |
| **Loopback** | `127.0.0.0/8` | `::1/128` | RFC 1122 / 4291 |
| **Reserved (Class E)** | `240.0.0.0/4` (do not use) | — | RFC 1112 |
| **Doc & Private ASNs** | `64496–64511` (Doc) · `64512–65534` & `4200000000–4294967294` (Private) | — | RFC 5398 / 6996 |

## IPAM & `PTR` Hygiene
Every internal IP should have a `PTR` (`in-addr.arpa` / `ip6.arpa`) automated by range in your IPAM (Infoblox, BlueCat, NetBox, Windows DNS/DHCP) so `traceroute`, `tcpdump`, NetFlow, and Syslog resolve hostnames automatically.

## Circuit Point-to-Point Convention (`PE` vs. `CE`)
- **PE (Provider Edge):** Carrier/ISP router terminating the circuit at the provider edge.
- **CE (Customer Edge):** Subscriber/customer router terminating the circuit on-premises.
- **Low / High IP Rule (`/30` or `/31`):** Assign the **low IP** to the **Provider / PE / Gateway** (e.g., `198.51.100.1/30` or `.0/31`) and the **high IP** to the **Subscriber / CE** (e.g., `198.51.100.2/30` or `.1/31`).
