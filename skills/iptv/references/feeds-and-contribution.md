# Feeds & Contribution

**Contribution** is raw camera and audio going to the people who make the show. **Distribution** is the finished channel going to operators.

## How channels arrive

| Path | Strength | Weakness |
|---|---|---|
| C-band satellite | Reaches any site with a dish; another site costs almost nothing | Sun outages, ice, shrinking spectrum |
| Fiber / managed IP | No weather, two-way, sender can see delivery | Fiber cuts, circuit cost, several companies to troubleshoot |
| Off-air antenna | Cheap backup for local stations | Interference, fading, transmitter outages |
| Microwave | Reaches sites without fiber | Rain fade, line of sight |

National networks usually enter at the super headend, local stations at the local headend. A must-carry station must deliver a good signal to the principal headend; the FCC digital threshold is −61 dBm (47 CFR 76.55).

**C-band timing (as of December 2026):** after the FCC's July 2026 vote, satellite keeps 4.16 to 4.2 GHz in the contiguous US. Deadlines are December 30, 2030 for the 75 largest market areas and June 30, 2031 for the rest. Recheck before planning around these.

## Unicast between companies, multicast inside

200 channels x 10 Mbps = about 2 Gbps per super headend, which fits a 10 Gbps circuit. The same to 300 separate headends would be 600 Gbps in total, so consolidation is what makes unicast practical.

Exchange vendors (LTN, Lumen Vyvx, The Switch) let each network and each operator connect once instead of to each other.

## Protecting the stream

| Method | How it works | Use when |
|---|---|---|
| **SRT, RIST, Zixi** | Resend lost packets within a delay buffer | Internet or lossy paths. Set the buffer to several round trips. |
| **SMPTE ST 2022-7** | Two identical RTP streams; the receiver merges them | Managed paths. A single path failure is invisible. |
| **FEC (ST 2022-1)** | Extra packets rebuild small losses | One-way paths with light loss |

ST 2022-7 helps only if the two paths are really separate, and the receiver's buffer must cover the delay difference between them.

## New fiber feed checklist

- [ ] Two circuits, different carriers, **fiber maps compared**. Carriers often share a conduit.
- [ ] One path into each super headend, or both into both.
- [ ] Addresses, ports, protocol, bit rate and encryption agreed in writing.
- [ ] Firewall open only to the sender's addresses. Check UDP idle timeouts on stateful firewalls.
- [ ] SCTE 35 cues, captions and every audio track confirmed, not just the picture.
- [ ] A separate alarm on each path, so a dead backup is noticed.
- [ ] Satellite and fiber run side by side before the dish is removed.

## Event production over fiber (REMI)

Cameras stay at the venue and production moves elsewhere.

- One uncompressed 1080p60 feed is about **3 Gbps**. Forty need about 120 Gbps, so long-haul feeds are normally compressed.
- The circuit limits the number of cameras. Size for the biggest event.
- Plan the return path: program video, intercom and cues. Delay affects how well a remote director can work.
- Keep a simpler show ready at the venue in case the fiber fails.
- Pull more fiber than you need. Conduit runs out before fiber capacity does.

Notre Dame and Formula 1 case studies are on the [public page](https://christopherwhull.github.io/network-lexicon/cable-headend-drop-insert.html#notre-dame-fiber).

## Frame rate

Keep the source frame rate from camera to screen. 50 to 60 fps conversion repeats or blends frames, which shows on fast motion. If you must convert, use motion-compensated conversion and test with fast motion, not color bars.
