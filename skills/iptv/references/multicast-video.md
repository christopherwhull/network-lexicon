# Multicast for Video

PIM modes, RP and RPF basics are in the `qos-buffers-and-telemetry` skill. This file covers what is specific to TV.

## Design defaults

- **One channel = one stream = one group.** Multiple bit rates or ad zones need a group each.
- **Prefer SSM** (`232.0.0.0/8`) with IGMPv3. The source and group together identify the stream, there is no RP, and two encoders can share a group. Older set-tops may support only IGMPv2; use SSM mapping or ASM for them.
- **Multicast inside your network, unicast between companies.** Interdomain multicast needs shared routing, agreed groups and trust.
- **Avoid groups that look like link-local at Layer 2.** 32 IP groups share each multicast MAC. `x.0.0.y` and `x.128.0.y` (for example `239.0.0.5` or `239.128.0.5`) map to `01:00:5e:00:00:yy`, which switches normally flood.
- **Two live sources** from separate sites, with separate paths the whole way.

## IGMP in the access network

| Setting | Why |
|---|---|
| Snooping on | Without it, every channel floods to every port |
| A querier in every video VLAN | Without it, joins age out and video stops after a few minutes |
| Immediate / fast leave | Frees bandwidth at once on channel change. Use only with **one receiver per port**, or one TV will cut off another. |
| Limit groups per port | Protects the link from too many streams |
| Snooping on the home router and Wi-Fi | Multicast flooded onto Wi-Fi is sent at a low rate and can ruin it |

```
show ip igmp snooping querier
show ip igmp snooping groups vlan 100
show ip igmp groups
show ip mroute 232.1.1.10 192.0.2.10 count
show ip rpf 192.0.2.10
```

IOS-XE forms; confirm on your platform and release. In `count` output, rising RPF-failed drops mean the stream is arriving on the wrong interface.

## Slow channel change

Total time = leave old group + join new group + **wait for the next I-frame** + fill the decoder buffer.

The network part is often the smallest. Before tuning IGMP, check the keyframe interval (a 2-second GOP adds about 1 second on average) and set-top buffer. If the first viewer of a channel waits but the second does not, the delay is in building the multicast tree; static joins at the edge for popular channels fix that.

## Bandwidth

Usual packet: seven 188-byte TS packets = **1,316-byte** UDP payload.

```
1316 + UDP 8 + IP 20 + Ethernet 18    = 1362 bytes   (about 3.5% overhead)
Add RTP                         + 12  = 1374 bytes   (about 4.4%)
On the wire, preamble and gap   + 20                 (about 5 to 6% in total)
```

- A 10 Mbps stream is about 950 packets per second.
- Core: number of channels x rate. Unlike unicast, viewers do not matter.
- Access: number of **different** channels being watched behind that link x rate.
- Allow for channel changes: old and new streams can overlap briefly.
- Leave room for bursts. Average load hides microbursts, which drop video first.

## QoS

- Mark at the headend, trust it inside, and re-mark at the customer edge.
- RFC 4594 puts broadcast video in **CS3**. Some Cisco designs use **CS5**. Pick one and use it end to end.
- Give it a guaranteed-bandwidth queue with little drop. Do not use WRED on it: UDP video does not slow down when packets are dropped.
- If it goes in a priority queue, police it so that it cannot starve voice or routing protocols.

## Measuring a stream

| Measure | Tells you |
|---|---|
| **TS continuity counter errors** | Packets lost or reordered somewhere upstream |
| **RTP sequence gaps** | Network loss, where RTP is used |
| **MDI (RFC 4445)**: delay factor and media loss rate | Buffer needed to absorb jitter, and TS packets lost per second |
| **ETSI TR 101 290** priority 1 | Sync, PAT, PMT, PID and continuity: is it decodable? |
| **PCR jitter** | Timing problems from the encoder, a remultiplexer, or network jitter |

Measure at two points. Errors at both: the fault is upstream of the first. Errors only at the second: it is between them. Raw UDP TS has no sequence number of its own, so the continuity counter is the loss indicator; it is only 4 bits per PID, so it can undercount large gaps.

In Wireshark: decode the UDP port as `MP2T`, then filter on `mp2t.analysis.drops`.
