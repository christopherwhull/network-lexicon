# Nexus 9000 vPC

Based on Cisco's Nexus 9000 interfaces guide (titled 10.2(x), but its text spans several releases) and vPC best-practices document (tested on 10.2(3)).
A vPC lets one downstream device bundle links to two Nexus switches. Each switch keeps its own control plane and configuration.

## Parts

| Part | Job |
|---|---|
| **Peer-link** | Port-channel between the two switches. Carries synchronization and some traffic |
| **Peer-keepalive** | Small heartbeat over a separate Layer 3 path. Shows whether the peer is alive when the peer-link is down |
| **vPC member port** | Port-channel with the same `vpc <number>` on both peers |
| **Orphan port** | A port outside any vPC, such as a server connected to only one peer |

**Never run the keepalive over the peer-link.** Use a separate VRF with a Layer 3 path. If no VRF is given, it uses the management VRF.

## Base configuration

Mirror this on the second peer with the keepalive addresses swapped and a higher role priority, such as 16384.

```text
feature vpc
feature lacp

vpc domain 1
  role priority 8192
  peer-keepalive destination 192.0.2.2 source 192.0.2.1 vrf management
  peer-switch
  peer-gateway
  ip arp synchronize
  auto-recovery

interface port-channel10
  switchport mode trunk
  vpc peer-link

interface port-channel20
  switchport mode trunk
  vpc 20
```

| Command | Why |
|---|---|
| `role priority` | **Lower wins** and becomes primary |
| `peer-switch` | Both peers appear as one spanning-tree root. Configure on both, with matching spanning-tree priorities |
| `peer-gateway` | Lets a peer forward packets addressed to the other peer's router MAC. Helps with devices that reply to the physical MAC instead of the gateway's virtual MAC |
| `ip arp synchronize` | Speeds up ARP recovery after a peer-link flap or a peer reload. IPv6: `ipv6 nd synchronize` |
| `auto-recovery` | Lets a surviving switch bring up its vPCs when the peer does not return. Default wait is 240 seconds. Cisco recommends it but notes that it can, rarely, lead to dual-active |
| `delay restore` | Holds vPC ports down after a reload while routing converges. Tune it to the site's convergence time |

Check whether auto-recovery is on with `show vpc brief`. Do not assume the default.

## What happens when something fails

| Failure | Result |
|---|---|
| **Peer-link down, keepalive up** | The **secondary** shuts its vPC ports and the related VLAN interfaces. Traffic uses the primary. Orphan ports on the secondary can be stranded |
| **Keepalive down, peer-link up** | Traffic normally continues, because the keepalive matters only when the peer-link fails. **Fix it at once:** the protection against split brain is gone. (Confirm on your release) |
| **Peer-link down, then no keepalive** | The secondary assumes the peer is dead and takes the primary role. Correct if the peer really is dead. If it is alive, both forward: **split brain** |
| **One peer loses power** | The survivor forwards. Devices attached only to the failed peer are down |

Keepalive defaults: every 1 second, 5-second timeout, 3-second hold time after the peer-link fails, UDP port 3200.

## Orphan ports

- List them with `show vpc orphan-ports`.
- For a dual-homed device in active/standby mode, such as a firewall or a server with NIC teaming, suspend its port along with the vPCs. This makes it fail over to the primary:

```text
interface Ethernet1/20
  vpc orphan-ports suspend
```

The Nexus 9000 guide writes `orphan-ports`; other examples use `orphan-port`. Use `vpc ?` to see which your release accepts.

## Consistency checks

Peers compare settings before bringing vPCs up.

| Kind | Examples | Mismatch |
|---|---|---|
| **Type 1** (must match) | Spanning-tree mode, port-channel mode, speed, trunk mode, MTU | vPC is suspended, fully or partly |
| **Type 2** (should match) | ACLs, QoS, DHCP snooping, SVI settings | vPC stays up, but traffic can behave unpredictably |

The Type 1 and Type 2 examples are common ones. Trust the switch's own output for your release.
**Graceful consistency check** is on by default. With it, a Type 1 mismatch suspends only the secondary's links.

## Routing over a vPC

A router or firewall that forms OSPF or BGP sessions with both Nexus switches across a vPC needs this on **both** peers:

```text
vpc domain 1
  peer-gateway
  layer3 peer-router
```

`peer-gateway` must be enabled first. Separate routed links to each Nexus are simpler where ports allow.

## Verification

```text
show vpc brief                                   ! start here: peer status, keepalive, consistency
show vpc role
show vpc peer-keepalives
show vpc statistics peer-keepalive
show vpc consistency-parameters global
show vpc consistency-parameters interface port-channel20
show vpc consistency-parameters vlans
show vpc orphan-ports
show port-channel summary
show run vpc all                                 ! includes defaults
```

## Common mistakes

- VLAN created on one peer only, or missing from the peer-link's allowed list
- Keepalive routed over the peer-link or an SVI that depends on it
- Different `vpc domain` numbers on the two peers, or the **same** domain number on two connected vPC pairs
- Change made on one peer and forgotten on the other
- Single-attached server placed on the secondary, then lost when the peer-link failed

## Before maintenance

1. Save `show vpc brief`, `show port-channel summary`, and `show vpc orphan-ports` from both peers.
2. Confirm the keepalive is alive and consistency is `success`.
3. Work on one peer at a time. Wait for every vPC to return before starting the second.
4. Expect single-attached devices on that peer to go down. Tell their owners.

## Not confirmed

From general practice, not found in the sources below: `show vpc orphan-ports`, the Type 1 and Type 2 names and examples, matching spanning-tree priorities with `peer-switch`, the keepalive-only failure result, the common mistakes list, and the maintenance steps.

## Sources

- [Understand and Configure Nexus 9000 vPC](https://www.cisco.com/c/en/us/support/docs/switches/nexus-9000-series-switches/218333-understand-and-configure-nexus-9000-vpc.html)
- [Nexus 9000 Interfaces Configuration Guide: Configuring vPCs](https://www.cisco.com/c/en/us/td/docs/dcn/nx-os/nexus9000/102x/configuration/interfaces/cisco-nexus-9000-nx-os-interfaces-configuration-guide-102x/b-cisco-nexus-9000-nx-os-interfaces-configuration-guide-93x_chapter_01000.html)
