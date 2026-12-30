# IOS-XE vs. NX-OS

General reference from working knowledge, not checked line by line against Cisco documents. Use `?` on the switch if a command is refused.

## Commands

| Task | Catalyst (IOS-XE) | Nexus (NX-OS) |
|---|---|---|
| Interface summary | `show interfaces status` | `show interface status` |
| IP interfaces | `show ip interface brief` | `show ip interface brief vrf all` |
| Trunks | `show interfaces trunk` | `show interface trunk` |
| Port-channels | `show etherchannel summary` | `show port-channel summary` |
| MAC table | `show mac address-table` | `show mac address-table` |
| Interface errors | `show interfaces counters errors` | `show interface counters errors` |
| Optics | `show interfaces transceiver detail` | `show interface transceiver details` |
| Gateway redundancy | `show standby brief` | `show hsrp brief` |
| Pair or stack health | `show switch`, `show stackwise-virtual link` | `show vpc brief` |
| Hardware | `show inventory`, `show platform` | `show inventory`, `show module` |
| Recent config changes | `show archive log config all` (if enabled) | `show accounting log` |
| One feature's config | `show running-config \| section <word>` | `show running-config <feature>` |
| Config including defaults | `show running-config all` | `show running-config all` |
| Bundle for TAC | `show tech-support` | `show tech-support` (add the feature name for a smaller one) |

## Behavior that catches people out

| Topic | Catalyst (IOS-XE) | Nexus (NX-OS) |
|---|---|---|
| **Features** | Mostly available once licensed | Must be turned on: `feature lacp`, `feature vpc`, `feature interface-vlan`, `feature hsrp`, `feature ospf`. Missing commands usually mean a missing feature |
| **Interface names** | Speed in the name: `GigabitEthernet1/0/1` | Always `Ethernet1/1` |
| **Management VRF** | `Mgmt-vrf` on the management port | `management`. Ping needs `vrf management` |
| **Interface config `show`** | Needs `do` in configuration mode | Works directly |
| **Edge ports** | `spanning-tree portfast` | `spanning-tree port type edge` |
| **ACL and subnet format** | Often wildcard masks | Prefix lengths: `10.10.10.0/24` |
| **Saving** | `write memory` or `copy running-config startup-config` | `copy running-config startup-config`. `write memory` is not built in |
| **Undo a change** | `configure replace` | `checkpoint before-change`, then `rollback running-config checkpoint before-change` |
| **Upgrade** | `install add file ... activate commit` | `install all nxos bootflash:<image>`. Run `show install all impact nxos bootflash:<image>` first |
| **Jumbo frames** | `system mtu <bytes>` for the switch, or per port on newer releases | `mtu 9216` per port |

## Adding a VLAN to a trunk

**Always use `add`.** Without it, the command replaces the whole allowed list and can cut off every other VLAN. This applies to both platforms:

```text
interface port-channel10
  switchport trunk allowed vlan add 30
```

On a vPC pair, do all of these on **both** peers: create the VLAN, add it to the peer-link, and add it to the member port-channel.
