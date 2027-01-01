# VIPRION vCMP Host and Guest Upgrade Runbook

> Draft operational sequence. Confirm the exact source/target releases, blade model, licensing, and every version-specific step against F5's current release notes and the VIPRION vCMP upgrade procedure before the change. This runbook covers VIPRION with vCMP guests; VELOS/F5OS tenants are a different platform and have a separate runbook.

## Required service order

Prioritize service continuity in this order:

1. **BIG-IP DNS (formerly GTM) guest pairs**: move DNS service away from the host being maintained and follow F5's DNS synchronization-group upgrade procedure. DNS sync groups are not ordinary LTM Sync-Failover groups; do not substitute generic ConfigSync or Force-to-Standby steps for the DNS procedure.
2. **APM/VPN guest pairs**: move service to the healthy peer/platform before the host maintenance. Plan for VPN users to reconnect; do not promise seamless APM session preservation across a software upgrade.
3. **All other guest pairs**, one service pair at a time.

This is the traffic-drain and guest-upgrade priority. The vCMP host/guest compatibility matrix still determines whether the software installation order must be host-first or use F5's guest-first exception below. Never take both hosts or both members of a service pair out of service together.

## 1. Pre-change gates

1. Record the VIPRION model, blade models and slot inventory, current host version, each guest version, target versions, hotfixes, and each guest's HA peer/traffic groups. Confirm every service has a healthy peer with enough capacity to take the load.
2. Check the VIPRION hardware/software matrix, vCMP host/guest compatibility matrix, supported upgrade path, and target release notes. Check module-specific release notes for DNS and APM. Resolve any unsupported intermediate host/guest combination before scheduling.
3. Confirm every blade/slot is healthy and management connectivity is physically available for each slot. F5 calls out per-slot management wiring because the primary blade can change during upgrade/reboot.
4. Verify device-group and DNS sync health, guest failover health, configuration load status, storage space, and license service-check dates. Clear sync errors and unrelated faults before proceeding. A host license reactivation can interrupt guest traffic; perform it only if required and as a separately planned operation.
5. Save running configurations. Export a UCS archive from each vCMP host and each guest to storage outside the devices. Verify the saved files are readable and that console access and recovery credentials work.
6. Import and verify the exact host and guest software images and checksums. Do not assume one image is suitable for both host and guests.
7. Agree on an abort threshold and keep the current boot locations available. A rollback after configuration migration is version-dependent; use the target-release rollback instructions rather than assuming an older peer can accept a newer configuration.
8. If a guest must be forced offline to keep it from becoming active, read [K15122](https://my.f5.com/manage/s/article/K15122) first. On VIPRION and vCMP guests on VIPRION, plain Force Offline terminates self-IP connections and can break DSC. F5's Minimum Blades Up procedure is the platform-specific way to make a VIPRION system or guest offline while retaining self-IP connectivity.

## 2. Decide the host/guest software order

### Normal case: host first

F5's usual vCMP sequence upgrades the host before the guests. Use it only after the matrix and release notes confirm the temporary and final combinations are supported.

### Compatibility exception: guest first

If the matrix says the planned transition would temporarily leave a host and its guest on an incompatible combination, follow F5's explicit exception: upgrade the guest first, activate the new guest boot location, set that guest to **Provisioned** on the host, upgrade the host, and set the guest to **Deployed** after the host is on the compatible release. Do not improvise this exception or leave an unsupported guest active. See F5 K15930 and the target-specific K14088 matrix.

## 3. VIPRION/vCMP host-first procedure

Repeat one host at a time. Do not start the second host until the first host and its priority guest upgrades have passed their checks.

### A. Drain and prepare the host

1. Start with the planned host that is not currently carrying the primary service traffic, when practical.
2. Move **GTM/DNS** service off the host first using the DNS sync-group procedure in [K11661449](https://my.f5.com/manage/s/article/K11661449). Verify other DNS members answer and monitor the required health checks. F5's DNS procedure includes temporary sync-group/iQuery handling; confirm the target release's exact steps and restore the group afterward.
3. Move **APM/VPN** service off the host next. Confirm new VPN logins work on the peer and communicate the expected reconnect impact to users/operations.
4. Move remaining guest traffic off the host. In each guest HA pair, force the traffic group to the peer if required and verify that peer is **Active**, its virtual servers are available, and real traffic is passing.
5. On the host, confirm every guest instance on that host is standby. Gracefully shut down/disable the local guest instance as the F5 procedure requires before host reboot. Do not shut down a guest until its peer is confirmed active.
6. Validate the host configuration (`tmsh load sys config verify`) and confirm the host archive and target image are available.

### B. Upgrade the vCMP host

1. Install the host image to the planned boot volume using the VIPRION/vCMP procedure for the target release.
2. Activate/reboot to that boot location. Monitor all slots, not just the primary blade.
3. Stop if the host does not return cleanly, any slot is unhealthy, management connectivity is lost, or configuration load fails. Do not proceed to guests or the second host until resolved.
4. Confirm the active host version, cluster and slot health, vCMP status, VLAN/management connectivity, and absence of new critical host errors.

### C. Restore and upgrade guest pairs in priority order

1. Deploy the standby guest instance on the upgraded host and verify it reaches a stable standby state. Check configuration-load status and guest version.
2. For the **GTM/DNS guest**, use the separate DNS upgrade process for all members in its DNS synchronization group. Follow the target-release guidance for temporarily disabling synchronization/iQuery, upgrading, and restoring synchronization. F5 notes that DNS group members must be handled as a coordinated group; don't use ordinary LTM traffic-group sequencing as a substitute. Confirm the sync group is healthy and query representative Wide IPs after restoration.
3. For the **APM/VPN guest**, upgrade the standby guest using the target release's APM HA steps. F5's APM guidance says connected users may need to log on again; check the exact target-release behavior and the bundled/compatible APM client, EPSEC, and guided-configuration packages.
4. Upgrade remaining standby guests one service pair at a time. Before each guest upgrade, verify its peer is active and passing traffic, save a fresh guest UCS if configuration changed, run `tmsh load sys config verify`, and use the guest-specific image. If the target-release procedure requires Force Offline, use the VIPRION Minimum Blades Up method in K15122; do not apply ordinary Force Offline to a VIPRION vCMP guest while relying on its self IPs for device-group communication. Restore the minimum-blades setting according to that procedure after maintenance.
5. Do not install images on multiple guests at once on the same slot. Although F5 allows parallel guest upgrades on separate slots in some cases, use sequential upgrades unless the exact target release and capacity plan explicitly support parallel work.
6. After a guest boots, verify the running version and config load; bring it back online as standby. Then deliberately fail over the service from the old peer to the upgraded guest. Verify the new active unit, service health, and actual traffic before continuing.

### D. Upgrade the second host and remaining guest instances

After the first host is healthy and the priority services are passing traffic on upgraded guests, repeat the host drain/upgrade on the other host. Then upgrade the remaining standby guest instances on that host in the same priority order, fail over only after validation, and finish all guest pairs. Keep at least one healthy service path up throughout; don't batch all guest reboots together.

## 4. GTM/DNS-specific handling

BIG-IP DNS uses its own synchronization group and iQuery mesh. Before starting, review [K11661449](https://my.f5.com/manage/s/article/K11661449) for the release-specific procedure. It calls for temporary DNS sync-group changes and synchronization/iQuery handling during version mixing, and documents checking iQuery with `tmsh show /gtm iquery`. Plan how to restore DNS synchronization, verify all members are on the intended compatible release, and update `big3d` agents from the newest BIG-IP DNS system in the iQuery mesh where required. Do not re-enable synchronization early or let an older peer overwrite the upgraded DNS configuration.

## 5. Post-upgrade validation

- **Host:** both VIPRION hosts report expected active versions; every blade/slot and management interface is healthy; no guest remains unexpectedly Configured, Provisioned, Failed, or Offline.
- **Each guest pair:** expected versions, healthy HA/device-group state, clean sync, correct active traffic group, green virtual-server/pool health, successful application request, and expected routing/SNAT behavior.
- **GTM/DNS:** DNS sync group healthy and on its intended release; `tmsh show /gtm iquery` shows expected iQuery peers; wide IP/GSLB answers and monitor state verified from representative external resolvers; required `big3d` version alignment checked.
- **APM/VPN:** new login, authentication, assigned address/route, DNS, access policy, and internal reachability tested. Confirm reconnect behavior with a real client and check the target release's client package guidance.
- **Operations:** restore normal DNS synchronization/iQuery and any temporarily adjusted failover/monitoring settings; confirm alerts, telemetry, backups, and documented current boot locations. Keep the old boot locations until the acceptance window closes.

## 6. Stop and recovery criteria

Stop the sequence if a peer is unhealthy, a service cannot fail over, a DNS sync group is inconsistent, configuration verification fails, a VIPRION slot is unhealthy, a guest does not boot/deploy, or post-failover traffic does not pass. Keep workloads on the known-good peer and do not proceed to the next host. Use the F5 release-specific rollback/recovery guidance and saved UCS files; do not force a guest or host onto an unsupported version combination. Escalate to F5 Support for a failed host/guest boot, missing configuration, or unclear rollback state.

## F5 references

- [K14166297: Upgrade BIG-IP VIPRION systems (vCMP)](https://my.f5.com/manage/s/article/K14166297) — VIPRION-specific host/guest procedure.
- [K14088: vCMP host and compatible guest version matrix](https://my.f5.com/manage/s/article/K14088) — compatibility and guest-first exception.
- [K9476: F5 hardware/software compatibility matrix](https://my.f5.com/manage/s/article/K9476) and [K13845: supported BIG-IP upgrade paths](https://my.f5.com/manage/s/article/K13845).
- [K02693745: Prepare to update or upgrade BIG-IP](https://my.f5.com/manage/s/article/K02693745) and [K15930: vCMP configuration/upgrade considerations](https://my.f5.com/manage/s/article/K15930).
- [K11661449: BIG-IP DNS system software upgrades](https://my.f5.com/manage/s/article/K11661449).
- [K15122: Force Offline and Minimum Blades Up](https://my.f5.com/manage/s/article/K15122) and [K15496: Force Offline self-IP warning for VIPRION/vCMP](https://my.f5.com/manage/s/article/K15496).
- [APM High Availability and Upgrade](https://techdocs.f5.com/en-us/bigip-15-1-0/big-ip-access-policy-manager-authentication-essentials/aaa-high-availability-and-upgrade.html) (version-specific example) and [K01733249: APMClient ISO index](https://my.f5.com/manage/s/article/K01733249).
- [K7727: License activation may be required before BIG-IP upgrade](https://my.f5.com/manage/s/article/K7727).
