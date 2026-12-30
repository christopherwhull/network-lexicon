# Operations: Windows, Freezes & Money

## Maintenance windows

**Default: midnight to 6:00 AM local time, Tuesday to Thursday.** Unlike office networks, TV is busiest at weekends.

| Time | Use it? | Why |
|---|---|---|
| Tue–Thu, 12–6 AM | Yes | Low viewing, full support next day |
| Mon, 12–6 AM | With care | Late Sunday games; busy support day |
| Fri, 12–6 AM | Small changes only | Problems run into the weekend |
| **Sat or Sun morning** | **No** | Football pregame, news, religious services, and little time to recover |
| Any evening | No | Prime time |

- **Use the customers' time zone.** For a national change, 3–6 AM Eastern is 12–3 AM Pacific.
- **Set a rollback time.** Not verified by about 4:00 AM: back it out.
- **Check the event calendar:** playoffs, Super Bowl, Olympics, election nights, pay-per-view, severe weather, holiday freezes.
- **Shared plant:** the same cBR-8 and fiber may carry internet and phone, including 911.
- **Tell** the operations center, customer support, ad sales, and affected stations.

**Before closing the window, test:** picture on several channels, every audio track, captions, channel map, a CableCARD device, one SCTE 35 splice, and the EAS path (with the EAS owner's agreed test; never send a live alert).

## Who earns what

| Local ad during | Sold by | Inserted at |
|---|---|---|
| A CBS, FOX, NBC or ABC station | The station | Station master control, before the headend |
| ESPN and other cable networks | The cable operator | The operator's splicer |

Cable operators typically get about two minutes per hour on cable networks. They pay those networks an affiliate fee, and pay local stations a retransmission fee.

**Why network teams should care:** a missed splice usually shows the network's own ad, so viewers notice nothing while the operator loses the sale and owes a make-good.

```
Cost of a missed break = spots missed x (homes / 1000) x CPM x zones
Example (made-up numbers): 1 x (10,000 / 1000) x $25 x 20 zones = $5,000
```

- Monitor SCTE 35 cues and splice success, not just video.
- Keep splicers and ad servers on reliable NTP. Ad logs are billing records.
- Each ad zone needs its own stream after the splicer, so plan groups and QAM capacity for it.
