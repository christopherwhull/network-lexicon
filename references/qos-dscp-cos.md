# QoS: DSCP, CoS & MPLS EXP (Cisco & Juniper)

---

## 1. Marking Fields & Standard Mapping

| Layer | Field | Bits / Range | Scope |
|-------|-------|--------------|-------|
| **Layer 2 (802.1Q)** | **CoS (802.1p PCP)** | `3 bits` (`0–7`) | Trunk frames only (stripped on access/untagged ports). |
| **Layer 3 (IPv4/IPv6)** | **DSCP** | `6 bits` (`0–63`) | End-to-end across routed hops. |
| **MPLS** | **TC / EXP** | `3 bits` (`0–7`) | Label-switched core (mapped from DSCP/CoS at PE). |

| Traffic Type | DSCP Name | DSCP Decimal | CoS / EXP | Typical Queue |
|--------------|-----------|--------------|-----------|---------------|
| Network Control | `CS6` | `48` | `6` | Control / High |
| Voice (RTP) | `EF` | `46` | `5` | Strict Priority (LLQ) |
| Broadcast Video / Signaling | `CS5` / `CS4` | `40` / `32` | `5` / `4` | Priority / Real-time |
| Interactive Video | `AF41` | `34` | `4` | Guaranteed BW |
| Call Signaling / Critical | `CS3` / `AF31` | `24` / `26` | `3` | Guaranteed BW |
| Transactional Data | `AF21` / `CS2` | `18` / `16` | `2` | Assured / WRED |
| Scavenger / Bulk | `CS1` / `AF11` | `8` / `10` | `1` | Low-priority |
| Best Effort | `DF` (`CS0`) | `0` | `0` | Default |

---

## 2. Cisco (IOS-XE MQC) vs. Juniper (Junos `class-of-service`)

| Function | Cisco IOS-XE | Juniper Junos |
|----------|--------------|---------------|
| **Classify** | `class-map match-any VOICE` -> `match dscp ef` | `class-of-service classifiers dscp <name> import default` |
| **Mark / Rewrite** | `policy-map` -> `set dscp ef` / `set cos 5` | `class-of-service rewrite-rules dscp <name>` |
| **Queue / Schedule** | `priority percent 20` (LLQ), `bandwidth remaining percent 30`, `random-detect dscp-based` | `schedulers <name> transmit-rate percent 30`, `priority high`, `drop-profile-map` |
| **Apply to Interface** | `service-policy input|output <pmap>` | `class-of-service interfaces <if> unit 0 scheduler-map <map>` |
| **Verify** | `show policy-map interface <if>` | `show class-of-service interface <if>` / `show interfaces queue <if>` |
