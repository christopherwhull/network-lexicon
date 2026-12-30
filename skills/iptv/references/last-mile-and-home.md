# Last Mile & Home: QAM, PON, MoCA

## QAM

| Type | Bits/symbol | MER needed (typical) | Common use |
|---|---|---|---|
| QPSK | 2 | ~18 dB | Satellite, noisy upstream |
| 16-QAM | 4 | ~24 dB | Older upstream |
| 64-QAM | 6 | ~27 dB | Upstream, older digital TV |
| 256-QAM | 8 | ~31 dB | Most digital cable TV, DOCSIS 3.0 downstream |
| 1024 / 4096-QAM | 10 / 12 | Mid 30s dB and up | DOCSIS 3.1 on clean plant |

Operators set their own limits. 256-QAM in 6 MHz: 5.36 Msym/s x 8 = 42.88 Mbps raw, **38.81 Mbps** usable. That is two or three MPEG-2 HD channels, or more in H.264, and they all fail together.

**Digital cliff:** the picture is perfect until errors pass what correction can repair, then fails within a few dB. Watch MER and *corrected* errors.

## PON

One fiber, a passive splitter, many homes. Downstream is broadcast and encrypted; upstream is time slots assigned by the OLT.

| Type | Down / up (shared) | Wavelengths down / up |
|---|---|---|
| GPON | 2.5 / 1.25 Gbps | 1490 / 1310 nm |
| XGS-PON | 10 / 10 Gbps | 1577 / 1270 nm |

Both can share one fiber. Example light budget:

```
1:32 splitter            17.0 dB
10 km at 0.35 dB/km       3.5 dB
Connectors and splices    2.0 dB
Total                    22.5 dB    Budget 28.0 dB    Margin 5.5 dB
```

A 1:64 splitter costs about 3 to 4 dB more.

**TV over PON:** either an *RF overlay* at 1550 nm (QAM runs over the fiber, so CableCARD can still work) or *IP video* (no QAM, so CableCARD cannot).

**Rogue ONT:** every home on one splitter fails while light levels look normal. Disconnect ONTs one at a time.

## MoCA (home network over coax)

| Version | Shared top speed |
|---|---|
| 1.1 | ~175 Mbps |
| 2.0 | ~400 Mbps, 1 Gbps bonded |
| 2.5 | 2.5 Gbps (usual choice) |
| 3.0 | Up to 10 Gbps; check that products exist |

Up to 16 devices, and roughly 3 to 5 ms of delay on 2.5.

- **No link:** outlets are not on the same splitter.
- **Slow:** replace 5–1000 MHz splitters with 1675 MHz ones, and remove spares.
- **Amplifier in the path:** many block MoCA.
- **Fit a point of entry (PoE) filter**, or signals reach the neighbors. Turn on MoCA encryption.
- **DOCSIS 3.1 up to 1218 MHz overlaps the bottom of the MoCA band.** Use upper MoCA channels and a matching filter.
- **Satellite dish coax** often uses the same frequencies. Do not run standard MoCA on it.
- **Ethernet and MoCA between the same two switches** makes a Layer 2 loop.

## Operator box vs. CableCARD device

| Channel sent as | Operator set-top | CableCARD TV or DVR |
|---|---|---|
| Normal QAM | Works if in the package | Works if the card is authorized |
| Switched digital video | Works | Needs a tuning adapter |
| IP only | IP-capable boxes and apps | Not available |
| H.264 / HEVC | Newer boxes | Older sets may decode MPEG-2 only |

The FCC ended its consumer CableCARD support rules in 2020, and Comcast stopped issuing cards in October 2024. Other operators differ.
