# Triage

## Order of checks

1. **What changed, and when?** `show logging`, then compare the time with the change calendar.
2. **Is the pair or stack healthy?** Nexus: `show vpc brief` on both peers. Catalyst: `show switch` and `show stackwise-virtual link`.
3. **Is the port healthy?** Status, errors, drops, and optics.
4. **Is the bundle healthy?** Catalyst: `show etherchannel summary`. Nexus: `show port-channel summary`.
5. **Is the VLAN there?** It must exist, be allowed on the trunk, and be forwarding in spanning tree, on every switch in the path.
6. **Where is the MAC address?** `show mac address-table address <mac>`. Follow it hop by hop.
7. **Is the CPU busy?** See below.

## Log messages to search for

| Words in the log | Code | Meaning |
|---|---|---|
| `is flapping between port` | `MAC_MOVE-SW1-4-NOTIF` (SW1 is the switch number), or `SW_MATM-4-MACFLAP_NOTIF` on many Catalyst releases | One MAC address is seen on two ports |
| `err-disable state` | `PM-4-ERR_DISABLE` | The switch shut the port. The message names the reason |
| `changed state to down` | `LINK-3-UPDOWN`, `LINEPROTO-5-UPDOWN` | Port or protocol down |

Wording and codes vary by release. The `SW_MATM`, `PM`, and `LINK` codes are common IOS codes and were not checked against the sources below.
NX-OS uses different message names, so search for the interface or MAC address there.

## Symptom to cause

| Symptom | Likely cause | Check |
|---|---|---|
| Some users on a VLAN fail, others work | VLAN missing from one trunk or one vPC peer | Allowed VLANs on every hop; `show vpc consistency-parameters vlans` |
| vPC down on the secondary only | Type 1 mismatch | `show vpc brief`, then `show vpc consistency-parameters interface port-channel<n>` |
| One server lost when the peer-link failed | It is an orphan port on the secondary | `show vpc orphan-ports` |
| OSPF or BGP over a vPC will not form with one peer | Missing `layer3 peer-router` | `show run vpc` on both peers |
| Port is `err-disabled` | BPDU guard, port security, link flaps, or UDLD | `show interfaces status err-disabled` (Catalyst), `show interface status err-disabled` (Nexus). Fix the cause before resetting the port |
| Port-channel up, but one member is not bundled | LACP mode, speed, or trunk settings differ | Compare the member's configuration with the working one |
| Slow at peak, clean links | Microbursts | Output drops, below |
| Whole VLAN slow, CPU high, MAC addresses moving | Layer 2 loop | MAC flapping, below |

## MAC flapping

One MAC address moving between two ports is either a **loop** or a **device that legitimately uses both**.

1. Many MAC addresses flapping means a loop. Find the port where topology changes come from:
   ```text
   show spanning-tree detail | include ieee|from|occur|is exec
   ```
   Follow the `from` interface to the next switch and repeat.
2. One MAC address flapping usually means a server with both links active but no port-channel, a virtual machine moving, or a wireless client roaming.
3. To log moves on Catalyst: `mac address-table notification mac-move`

Fix a server by using LACP on both sides or active/standby teaming. Do not hide the message.

## Output drops (Catalyst 9000)

From a Cisco document tested on IOS XE 16.12.3.

```text
show interfaces <int>                                                     ! Total output drops
show platform hardware fed switch active qos queue config interface <int>  ! buffer allocation
show platform hardware fed switch active qos queue stats interface <int>   ! which queue is dropping
```

**Check the unit.** Drops in `show interfaces` are counted in **packets** from release 16.9.3, and in bytes before that. The queue statistics are in **bytes**.

Five-minute averages hide microbursts. Use a 30-second average (`load-interval 30`), or mirror the port and graph it at 1 ms.

Fixes, in the order to consider them:

1. Remove the speed mismatch or add bandwidth, such as another port-channel member.
2. Let queues borrow more shared buffer. This affects **all non-priority queues on all ports**:
   ```text
   qos queue-softmax-multiplier 1200     ! range 100 to 1200
   ```
3. Give one class more buffer in the QoS policy with `queue-buffers ratio <0-100>`. Change it in small steps, because other classes lose what this one gains.

Larger buffers assume bursts do not hit every port at once. They do not fix a link that is simply full.

On Nexus, start with `show interface <int>` and `show queuing interface <int>`.

## High CPU

```text
show processes cpu sorted                                                   ! Catalyst: 95%/8% = total/interrupt
show platform resources
show platform hardware fed switch active qos queue stats internal cpu policer  ! which queue to the CPU is dropping
show processes cpu sort                                                     ! Nexus
show policy-map interface control-plane                                     ! Nexus: CoPP drops by class
```

| Cause | Fix |
|---|---|
| Layer 2 loop or broadcast storm | Find the port (above), then shut it |
| **Device tracking (SISF) learning over trunks** | Mark trunks to other switches as trusted (below) |
| ICMP unreachables or redirects | `no ip unreachables`, `no ip redirects` on the interface |

```text
device-tracking policy DT_trunk_policy
 trusted-port
 device-role switch
interface Port-channel1
 device-tracking attach-policy DT_trunk_policy
```

DHCP snooping also turns on device tracking.

## Capturing control-plane traffic on Nexus

From the Nexus 9000 9.3(x) guide and a Nexus 7000 document.

**Ethanalyzer** sees only packets sent to or from the switch's CPU, such as routing protocols, ARP, and SSH. It does **not** see traffic forwarded in hardware. Use SPAN for that.

```text
ethanalyzer local interface inband capture-filter "host 192.0.2.10" limit-captured-frames 50
ethanalyzer local interface mgmt limit-captured-frames 20
ethanalyzer local interface inband limit-captured-frames 500 write bootflash:case.pcap
ethanalyzer local read bootflash:case.pcap
```

Capture filters use tcpdump syntax. Display filters use Wireshark syntax. Always set a frame limit.

## Not confirmed

From general practice, not found in the sources below: `load-interval 30`, `show queuing interface`, the two Nexus high-CPU commands, the server-teaming advice, and most of the symptom table. The Ethanalyzer syntax comes from a summary of the guide.

## Sources

- [Troubleshoot Output Drops on Catalyst 9000](https://www.cisco.com/c/en/us/support/docs/switches/catalyst-9300-switch/216236-troubleshoot-output-drops-on-catalyst-90.html)
- [Troubleshooting Network Latency and Packet Drops, Catalyst 9000](https://www.cisco.com/c/en/us/support/docs/switches/catalyst-9300-series-switches/225617-troubleshooting-network-latency-and.html)
- [Troubleshoot High CPU on Catalyst 9000 (SISF)](https://www.cisco.com/c/en/us/support/docs/switches/catalyst-9200-series-switches/223103-troubleshoot-high-cpu-on-catalyst-9000.html)
- [Nexus 9000 Troubleshooting Guide 9.3(x): Tools](https://www.cisco.com/c/en/us/td/docs/switches/datacenter/nexus9000/sw/93x/troubleshooting/guide/b-cisco-nexus-9000-nx-os-troubleshooting-guide-93x/b-cisco-nexus-9000-nx-os-troubleshooting-guide-93x_chapter_010001.html)
- [Ethanalyzer on Nexus 7000](https://www.cisco.com/c/en/us/support/docs/switches/nexus-7000-series-switches/116136-trouble-ethanalyzer-nexus7000-00.html)
