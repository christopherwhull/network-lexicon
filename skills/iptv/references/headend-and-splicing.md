# Headends & Ad Splicing

## Sites

| | Super headend (SHE) | Local headend (LHE) | Hub |
|---|---|---|---|
| Serves | Whole company or region | One market | Neighborhoods |
| Brings in | National networks | Local stations, PEG, SHE feed | Finished channels |
| Work | Receive, decrypt, encode, multicast | Local lineup, ad splicing, EAS | RF or digital fiber to nodes |
| If it fails | Nationals fail everywhere unless the other SHE takes over | One market loses locals or everything | Some neighborhoods lose everything |

Names vary (VHO, regional headend, master headend). Ask what the site does.

**SHE redundancy:** two sites, both always sending, each with its own source address. The LHE picks the good copy. Keep the paths physically separate; two sources in one conduit fail together. C-band has predictable sun outages twice a year, so switch beforehand.

## Signal chain

National feed → ROADM drops the wavelength → transponder to Ethernet → router (multicast) → DCM selects, splices, scrambles → cBR-8 modulates to QAM → HFC → set-top.

There are two separate drop/insert points. The **ROADM** handles whole wavelengths and never looks inside. The **DCM** handles programs inside the transport stream; ads, PEG and EAS go in there.

## SCTE 35 and SCTE 30

**SCTE 35** is the cue inside the stream. **SCTE 30** is the conversation between splicer and ad server.

1. The network sends a cue on its own PID (stream_type `0x86` in the PMT), at least 4 seconds before the splice.
2. Splicer sends `Cue_Request` to the ad server over TCP.
3. Ad server sends `Splice_Request` at least 3 seconds ahead, and streams the ad.
4. Splicer switches, sends `SpliceComplete_Response`, then returns to the network at the end of the duration.

**Ads never play: find the first missing step.** No cue in the stream (often stripped by a re-encode), no `Cue_Request` (TCP or firewall), a late `Splice_Request` (clock or load), or no ad stream.

**PEG and EAS are not splices.** PEG is a full-time local channel. EAS is a legal duty under 47 CFR 11.51. Never disable or filter EAS to fix another fault.

## cBR-8 table-based multicast session

A logical edge device (LED) holds sessions, a virtual carrier group (VCG) holds QAM carriers, and a service distribution group (SDG) holds RF ports.

```
cable video
 multicast-uplink TenGigabitEthernet4/1/2 access-list VIDEO-SSM
 service-distribution-group SDG-HUB1 id 1
  onid 100
  rf-port integrated-cable 1/0/3
 virtual-carrier-group VCG-HUB1 id 1
  service-type narrowcast
  rf-channel 32-35 tsid 1032-1035 output-port-number 1-4
 bind-vcg
  vcg VCG-HUB1 sdg SDG-HUB1
 logical-edge-device LED-HUB1 id 1
  protocol table-based
   virtual-edge-input-ip 198.51.100.1 input-port-number 1
   vcg VCG-HUB1
   active
 table-based
  vcg VCG-HUB1
   rf-channel 32
    session NEWS1 group 232.1.1.10 source 192.0.2.10 processing-type remap start-program 1 jitter 100 cbr
```

```
show cable video session all
show cable video logical-edge-device id 1
show cable video virtual-carrier-group all
```

- Needs `rf-chan` type VIDEO on the controller, multicast routing and IGMPv3 on the uplink, `ip pim ssm range VIDEO-SSM`, and an ACL permitting the group.
- Jitter buffer 10 to 200 ms. More tolerance adds delay.
- Up to four source/group pairs per multicast label for backup; one forwards at a time.
- Pass-through and data-piping sessions cannot be encrypted on the cBR-8. Scramble upstream.
- Bit budget per 6 MHz carrier: **38.81 Mbps** at 256-QAM, **26.97 Mbps** at 64-QAM.

## Product status (December 2026; recheck)

| Product | Status |
|---|---|
| cBR-8 | End of sale April 11, 2026; support ends April 30, 2031. No Cisco replacement listed. |
| NCS2K-9-SMR ROADM cards | Last order February 12, 2027; support ends February 29, 2032. Successor NCS2K-20-SMRFS. |
| DCM | Sold in 2018 with Cisco's video business, now Synamedia (vDCM). Confirm who supports Cisco-branded units. |
