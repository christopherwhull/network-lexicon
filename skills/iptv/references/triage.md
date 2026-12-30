# IPTV Triage

## 1. Size of the outage points to the site

| Report | Start here |
|---|---|
| One national channel out in every market | Super headend receiver or encoder, or the TV network itself |
| All national channels out in one market, locals fine | Backbone or multicast into that headend |
| Local channels out, nationals fine | Local headend antenna or station fiber |
| All channels out in a few neighborhoods | Hub, CCAP, or fiber node |
| Several channels fail together | What they share: one QAM carrier, wavelength, or source |
| One home | Set-top, coax, ONT, or home network |
| Wrong or missing local ads | Ad server and splicer. See `headend-and-splicing.md` |

Local channel bad on cable but good on an antenna: suspect the handoff or headend. Bad on both: suspect the station.

## 2. Picture symptom to likely cause

| Symptom | Likely cause | First check |
|---|---|---|
| Tiling, brief audio drops | Packet loss, or RF errors | Loss at the last clean point; MER on coax |
| Black screen, nothing arrives | No multicast join, RPF failure, inactive session | `show ip mroute`, `show ip rpf`, session state |
| Plays a few seconds or minutes, then stops | No IGMP querier, so snooping ages the port out | `show ip igmp snooping querier` |
| Every port in the VLAN is busy | Multicast flooding | Snooping state, group address choice |
| Black screen with sound, or an error | Device cannot decode the codec, or encryption/authorization | Another device model on the same channel |
| Sharp when still, jerky on motion | Frame rate converted badly | Compare source and output frame rate |
| Smearing on grass, gravel, rain | Bit rate too low | Encoder or transrate setting |
| Washed out or too dark | HDR or color conversion | Compare with an SDR source |
| Perfect, then suddenly gone | Digital cliff on QAM | MER and corrected errors |
| Buffering or lower resolution in an app | TCP streaming, not multicast | Throughput and path, not IGMP |

Streaming apps resend lost data, so they buffer rather than tile. Managed multicast normally does not resend, so loss is visible.

**Fast isolation test:** same TV, same device, same network, two sources. If only one looks bad, it is probably not the network.

## 3. Walk one stream through the chain

| Stage | Unit | Typical fault | Check |
|---|---|---|---|
| ROADM | Wavelength | Low power; all channels on it fail together | Per-channel power, pre-FEC errors |
| Router | Group (S,G) | RPF failure, missing join | `show ip mroute`, `show ip rpf <source>`, `show ip igmp groups` |
| DCM / splicer | Program and PID | Missed splice, wrong PID, oversubscribed output | Input and output bit rate, TS alarms |
| cBR-8 | Session on a QAM carrier | Pending: no input. Or carrier over its bit budget | `show cable video session all` |
| HFC / PON | RF carrier / light level | Tiling in one service area | MER and level / optical power at ONT |

## 4. Missing channel or subchannel (5.2, 5.3)

Stop at the first "no":

1. Is it on the air? Check with an antenna.
2. Is it in the feed reaching the headend? A direct fiber handoff carries only what the station puts on it.
3. Does the DCM output include that program number? Grooming drops anything not selected.
4. Does the cBR-8 have an active session?
5. Is it in the channel map and the customer's package?
6. Works on the operator box but not a CableCARD device? Check switched digital video (needs a tuning adapter), IP-only delivery (CableCARD cannot tune it), video format, and card authorization.

The operator may simply not carry it. FCC must-carry covers only a station's primary program.

## What to collect before escalating

Channel name, source and group, program number, markets or nodes affected, start time with time zone, device models, one capture or analyzer reading at the last good stage and one at the first bad stage.
