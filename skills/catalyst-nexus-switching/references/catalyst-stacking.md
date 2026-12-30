# Catalyst Stacking & StackWise Virtual

Based on Cisco's IOS XE 17.9 guides for Catalyst 9300 and 9500.

## Catalyst 9300 stack

One **active** switch runs the stack, one **standby** is ready to take over, and the rest are members.

### How the active switch is chosen

1. The switch that is already active
2. Highest priority (1 to 15, default 1)
3. Shortest start-up time
4. Lowest MAC address

```text
switch 1 priority 15          ! run in EXEC mode, not configuration mode
switch 2 priority 14
```

**Changing the priority does not move the active role.** It counts at the next election. An old active switch does not take the role back when it returns.

### Replacing a member

- Port configuration belongs to the **member number**. The same model with the same number picks up the old configuration.
- Match the software release and license before connecting it.
- **Power off the new switch before cabling it in.** Joining two powered-on stacks causes a merge, and the losing side reloads. (Confirm the procedure for your model.)
- Removing powered-on members splits the stack into two with the **same configuration and IP addresses**.

### Stack MAC address

By default the stack uses the first active switch's MAC address. To keep it from changing after a failover:

```text
stack-mac persistent timer 0
```

Do not reuse the removed switch elsewhere in the network while the stack still uses its MAC address.

### Verification

```text
show switch                       ! roles, priority, state should be Ready
show switch detail
show switch stack-ports summary   ! cable and link problems
show switch neighbors
show redundancy
```

## StackWise Virtual (SVL)

Joins two chassis into one logical switch over a **StackWise Virtual link**.

### Setup order

Do this in a maintenance window. It needs **reloads of both switches**. Check that the model, ports, and license (Network Advantage) support it.

```text
! 1. Make the second chassis switch 2 (EXEC mode, second chassis only)
switch 1 renumber 2

! 2. On both chassis: same domain number, 1 to 255. Then save and reload both
stackwise-virtual
 domain 10

! 3. On both chassis: SVL links, at least two on separate modules or port groups where possible
interface TenGigabitEthernet1/0/1
 stackwise-virtual link 1

! 4. On both chassis: dual-active detection, on different links from the SVL
interface TenGigabitEthernet1/0/40
 stackwise-virtual dual-active-detection

! 5. Save and reload both again
```

After it forms, interface names gain the switch number, for example `TenGigabitEthernet1/0/1` becomes `TenGigabitEthernet1/1/0/1` on chassis models that use that format. Update monitoring and documentation.

### Dual-active detection

If every SVL link fails, both chassis could become active with the same addresses. Detection links prevent that.

- **Fast hello:** direct links between the chassis, up to four
- **Enhanced PAgP:** uses a trusted port-channel to a neighbor that supports it

The old active switch then enters **recovery mode** and shuts its interfaces, except the SVL and detection links.
When the SVL is repaired, it reloads by itself and returns as standby. `dual-active recovery-reload-disable` turns off that automatic reload.

**A prompt showing `(recovery-mode)` means fix the SVL.** Do not re-enable ports by hand: that recreates the split brain.

### Limits to check first

- No 1G ports for SVL on Catalyst 9400, 9500 high performance, or 9600R
- Some models allow SVL and detection links only on certain ports. On the C9500-32C, use ports 1 to 16
- Breakout ports cannot be used on the C9500-32C or 9600R
- `shutdown` is disabled on SVL and detection ports
- Mismatched software shows as `V-Mismatch`

### Verification

```text
show switch
show stackwise-virtual
show stackwise-virtual link                      ! expect link U, protocol R
show stackwise-virtual dual-active-detection     ! expect up
show redundancy
show interfaces status err-disabled
```

## Not confirmed

- The StackWise Virtual setup order, the recovery-mode behavior, and `recovery-reload-disable` come from a summary of Cisco's 17.9 guide, not its exact text. Follow the guide for your model when making the change.
- Stack merge and power-off advice, and placing SVL links on separate modules, are general practice.

## Sources

- [Managing Switch Stacks, Catalyst 9300, 17.9](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-9/configuration_guide/stck_mgr_ha/b_179_stck_mgr_ha_9300_cg/managing_switch_stacks.html)
- [Configuring StackWise Virtual, Catalyst 9500, 17.9](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9500/software/release/17-9/configuration_guide/ha/b_179_ha_9500_cg/configuring_cisco_stackwise_virtual.html)
- [Troubleshoot SVL on Catalyst 9000](https://www.cisco.com/c/en/us/support/docs/switches/catalyst-9500-series-switches/216537-troubleshoot-svl-on-catalyst-9000-switch.html)
