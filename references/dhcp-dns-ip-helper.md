# DHCP, DNS & IP Helpers / DHCP Relay (Cisco & Juniper)

---

## 1. DHCP & IPv6 DHCP

| Concept | Behavior |
|---------|----------|
| **DORA** | `Discover` (broadcast) -> `Offer` -> `Request` -> `Ack` over **UDP 67 (server) / 68 (client)**. |
| **Lease Timers** | `T1` (`50%` of lease, unicast renew) -> `T2` (`87.5%`, broadcast rebind). |
| **Key Options** | `3` Default Gateway, `6` DNS Servers, `15` Domain Name, `43`/`60` Vendor/WLC discovery, `82` Relay Agent Info, `150` TFTP (Cisco IP phones). |
| **DHCPv6** | **UDP 546 (client) / 547 (server)**; **Stateful** (assigns IPv6 + DNS) vs. **Stateless** (SLAAC for IPv6, DHCPv6 for DNS/options). |

---

## 2. IP Helper / DHCP Relay (Cisco vs. Juniper)

Routers drop L2/L3 broadcasts (`255.255.255.255`) by default. A **DHCP relay** intercepts client broadcasts, sets **`giaddr`** to the ingress SVI/interface IP (identifying the target subnet scope), and **unicasts** the request to the DHCP server(s).

| Platform | Configuration | Key Gotchas |
|----------|---------------|-------------|
| **Cisco IOS-XE** | `interface Vlan10` -> `ip helper-address 10.10.100.10` (and secondary server) | `ip helper-address` forwards **8 UDP ports by default** (BOOTP `67/68`, TFTP `69`, DNS `53`, Time `37`, NetBIOS `137/138`, TACACS `49`). Disable extras with `no ip forward-protocol udp <port>`. IPv6: `ipv6 dhcp relay destination <ipv6>`. |
| **Juniper Junos** | `set forwarding-options dhcp-relay server-group DHCP-SERVERS 10.10.100.10`<br>`set forwarding-options dhcp-relay active-server-group DHCP-SERVERS`<br>`set forwarding-options dhcp-relay group LAN interface irb.10` | Relays **DHCP only** (does not forward legacy UDP broadcasts). For VRFs, configure under `routing-instances <vrf> forwarding-options dhcp-relay`. |

### Relay Troubleshooting Checklist
1. **Return route:** The DHCP server must have a route back to **`giaddr`** (the client's SVI IP).
2. **DHCP Snooping:** On switches with `ip dhcp snooping`, uplinks toward the router/server must be `ip dhcp snooping trust`, or Option 82 insertion (`no ip dhcp snooping information option` on access switches if the server rejects it) must be aligned.
3. **Verify:** Cisco `show ip interface Vlan10` (*Helper address*), `show ip dhcp binding`; Junos `show dhcp relay statistics`, `show dhcp relay binding`.

---

## 3. DNS (Domain Name System)

| Concept | Details |
|---------|---------|
| **Ports** | **UDP 53** (standard queries), **TCP 53** (zone transfers `AXFR`/`IXFR` & large DNSSEC responses), **TCP 853** (DoT), **TCP 443** (DoH). |
| **Roles** | **Recursive Resolver** (queries on behalf of clients, caches by **TTL**) vs. **Authoritative Server** (hosts zone records). |
| **Record Types** | `A` (IPv4), `AAAA` (IPv6), `CNAME` (alias), `PTR` (reverse IP->name), `MX` (mail), `TXT` (SPF/DKIM/verification), `SRV` (service/port discovery). |
| **Split-Horizon DNS** | Returns internal RFC 1918 IPs to internal clients and public IPs to external clients for the same domain. |
| **Verify** | `dig @<dns> <name> A`, `nslookup <name> <dns>`, PowerShell `Resolve-DnsName <name> -Server <dns>`. |
