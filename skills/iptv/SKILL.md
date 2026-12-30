---
name: iptv
description: >
  IPTV and cable TV video delivery for network engineers: headends (SHE/LHE/hub),
  MPEG-TS over multicast, SCTE 35/30 ad splicing, Cisco DCM and cBR-8 video sessions,
  QAM, PON and MoCA, fiber/SRT feeds that replace satellite, set-top box and CableCARD
  channel problems, and TV maintenance windows. Use when designing, documenting, or
  troubleshooting TV or live video over a network. Triggers on: "IPTV", "headend",
  "set-top box", "drop and insert", "SCTE 35", "ad insertion", "MPEG-TS", "tiling",
  "macroblocking", "QAM", "cBR-8 video", "PON", "MoCA", "missing channel",
  "slow channel change", "video multicast".
---

# IPTV & Cable TV Delivery

Load only the reference that fits the task:

| Reference | Use it for |
|---|---|
| [`references/triage.md`](./references/triage.md) | **Start here for any fault.** Outage size to likely site, picture symptom to cause, missing-channel trace |
| [`references/multicast-video.md`](./references/multicast-video.md) | IGMP, SSM, group addressing, slow channel change, bandwidth math, QoS, stream measurements |
| [`references/headend-and-splicing.md`](./references/headend-and-splicing.md) | SHE/LHE/hub roles, signal chain, SCTE 35/30, EAS and PEG, cBR-8 session config, product status |
| [`references/feeds-and-contribution.md`](./references/feeds-and-contribution.md) | Satellite, fiber and off-air feeds, exchange vendors, SRT/RIST/ST 2022-7, event production |
| [`references/last-mile-and-home.md`](./references/last-mile-and-home.md) | QAM, MER, PON light budget, MoCA, CableCARD and SDV |
| [`references/operations.md`](./references/operations.md) | Maintenance windows, event freezes, who earns the ad money, what an outage costs |

Diagrams, worked examples and source links are on the public page:
<https://christopherwhull.github.io/network-lexicon/cable-headend-drop-insert.html>

More on the public site: [IOS and NX-OS multicast commands](https://christopherwhull.github.io/network-lexicon/multicast-command-reference.html) and the [Wireshark column layout for video](https://christopherwhull.github.io/network-lexicon/wireshark-column-layouts.html#mcast).

## Working rules

1. **Size the outage before touching a device.** Which markets, which channels and which homes usually name the site.
2. **Follow one stream.** Pick one channel and record its source, group, program number and output port. Check it at each stage in order.
3. **Clean network graphs do not prove a good picture.** A wrong frame rate, a missing audio track, or a stripped SCTE 35 cue arrives with no loss.
4. **"QAM" has three meanings:** the modulation, the 6 MHz carrier, and the edge device. Say which one. "PoE" in a home coax context means point of entry.
5. **Check time-sensitive facts before relying on them.** Product dates, FCC rules and carriage deals here are as of December 2026.
6. **Never recommend TV maintenance on Saturday or Sunday morning.** See `operations.md`.
7. Use documentation ranges in examples: sources from RFC 5737, and groups such as `232.1.1.10`.

## Related skills

These are separate and may not be installed. This skill works without them.

- `qos-buffers-and-telemetry`: PIM modes, RP, RPF, DSCP tables, microbursts
- `layer1-optics-and-cdp`: optical power and transceiver checks
- `packet-capture-and-tls`: capturing the stream
- `cisco-visio`: drawing the headend or multicast tree
