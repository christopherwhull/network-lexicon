# VELOS / F5OS Host and BIG-IP Tenant Upgrade Runbook

> Draft operational sequence for **VELOS**. F5OS system controllers and chassis partitions are the platform layer; BIG-IP tenants are separate guest systems. This is not the VIPRION/vCMP procedure: do not apply vCMP host/guest state or K14088 sequencing to VELOS.

## Required service order

Before platform maintenance, move or drain service traffic in this order:

1. **BIG-IP DNS (formerly GTM) tenants**: fail over or route DNS service to healthy DNS peers outside the platform being maintained, then use the release-specific DNS sync-group procedure.
2. **APM/VPN tenants**: move the service to a healthy alternate tenant/platform and plan for VPN users to reconnect during the software upgrade.
3. **All other tenant workloads**, one HA pair/service at a time.

This is the service priority for draining and returning workloads. The software layers must still be upgraded in F5's supported platform order: system controllers, then chassis partitions, then BIG-IP tenants. A system-controller or partition upgrade can interrupt tenant operation, so verify the service peers have capacity before proceeding.

## 1. Pre-change gates

1. Inventory the VELOS model, F5OS source/target versions, system-controller states, chassis partitions, blades, tenant types (BIG-IP vs BIG-IP Next), tenant software versions, HA peers, traffic groups, DNS sync groups, and licensed modules.
2. Check the F5OS hardware/software matrix and the supported tenant versions for the target F5OS release. Check the BIG-IP platform/version compatibility and supported upgrade path for every BIG-IP tenant. Review F5OS and BIG-IP tenant release notes and known issues. F5OS 2.0 unifies F5OS-A/F5OS-C releases, but the exact image types and procedures still depend on hardware and target release.
3. Confirm both system controllers and every chassis partition are healthy and that HA/synchronization is clean. Confirm sufficient capacity on alternate service peers to carry traffic while controllers or partition blades reboot.
4. Export backups of the system-controller and each chassis-partition configuration to external storage. Back up every BIG-IP tenant from inside that tenant and export its UCS. Keep backups separate from the system being upgraded.
5. Confirm management access and console/recovery access, licensing, storage, and image integrity. Import only the matching F5OS controller/partition image set and the correct tenant software image. Use the target-release compatibility check; do not force a failed compatibility check.
6. Determine whether the transition supports a rolling upgrade. F5 documents rolling controller/partition upgrades for supported releases (1.2.0 and later in the relevant manuals); older or otherwise unsupported transitions require an out-of-service procedure. A rolling upgrade is not a guarantee of uninterrupted tenant traffic.
7. Define abort and rollback criteria. Preserve the old versions/boot locations until the acceptance period ends. Recovery and rollback must follow the exact F5OS and tenant release manuals.

## 2. Drain services in the requested order

1. **GTM/DNS first:** verify alternate BIG-IP DNS members can answer the required records and perform GSLB monitoring. Follow [K11661449](https://my.f5.com/manage/s/article/K11661449) for DNS sync-group and iQuery handling during a BIG-IP DNS version upgrade; it is not ordinary LTM ConfigSync. Temporarily move DNS service away from tenants on the VELOS platform being maintained.
2. **VPN/APM second:** fail over or drain new VPN logins to the healthy peer/platform. Plan for users to authenticate/reconnect; the exact APM session interruption and Edge Client package behavior is release-specific.
3. Move remaining workload tenants to their healthy peers, verify actual traffic there, and only then begin platform-layer maintenance.

## 3. Upgrade F5OS platform layers

### A. System controllers first

1. Use the VELOS/F5OS upgrade procedure for the exact source and target releases. For a supported rolling upgrade, F5 upgrades one system controller at a time; the active controller maintains chassis operation while the peer is updated, then controller roles switch and the second controller is updated. Expect a brief controller-management interruption during failover.
2. Verify both controllers return healthy, the expected software is active on both, controller HA is ready, and imported images remain available. Do not proceed while either controller is failed or the F5OS version state is unclear.

### B. Chassis partitions second

1. After the controllers are upgraded, upgrade the chassis partition software to the compatible matching F5OS release. F5's standard VELOS process is **controller first, then partitions**; running unsupported controller/partition version mismatch is not supported.
2. If the target manual supports a rolling partition upgrade, it processes one blade at a time, but F5 warns that running tenants may still be interrupted. Keep critical GTM/DNS and VPN/APM service off the platform during the partition work. If the procedure is out-of-service, all relevant blades/controllers can reboot and tenant service is unavailable until they recover.
3. Verify each partition and its blades are healthy, partition configuration is intact, and tenant management/traffic interfaces are present. Check F5OS system events and tenant status before returning any service.

## 4. Upgrade tenant software in priority order

Upgrading F5OS does **not** upgrade the software inside an existing BIG-IP tenant. F5 says an existing tenant must be upgraded from within that tenant's web UI or CLI after uploading the compatible BIG-IP software image there.

1. **BIG-IP DNS/GTM tenant(s):** follow the DNS sync-group procedure for the target BIG-IP release. Coordinate members in the sync group, temporarily handle DNS synchronization/iQuery as prescribed, upgrade, and restore synchronization only when all group members are in the planned compatible state. Check `tmsh show /gtm iquery` and representative Wide IP answers after restoring the mesh.
2. **APM/VPN tenant pair(s):** upgrade using the BIG-IP target-release HA/APM procedure, generally standby peer first when applicable. Tell operations that VPN users may have to log in again; verify the APM client/EPSEC/Guided Configuration versions against the target release.
3. **Other BIG-IP tenants:** for each HA pair, verify the peer is active and carrying traffic; back up the tenant; validate config; install the tenant image and boot into it; verify configuration, pool/virtual-server health, sync, and traffic; then fail over deliberately and upgrade the remaining peer. Do not upgrade both members of a pair simultaneously.
4. Upgrade one tenant at a time unless the exact F5OS and tenant release guidance, slot layout, and capacity plan explicitly support more. Monitor tenant state, CPU/memory, and resource allocation after each restart.

## 5. Post-upgrade validation

- **F5OS:** controller versions match the approved target; controller HA is healthy; partition software matches the supported target; all required blades/partition services are healthy; backups and monitoring work.
- **Each tenant:** status is Running, correct BIG-IP version is active, configuration loads, licenses/modules are available, and HA sync/failover state is clean.
- **GTM/DNS:** restore DNS sync/iQuery settings per the version-specific guide; confirm all DNS sync-group members are on supported versions, `tmsh show /gtm iquery` is healthy, monitoring is stable, and external DNS queries return expected answers.
- **APM/VPN:** test new authentication, access policy, address assignment, route/DNS delivery, and internal reachability; verify real client reconnect and package behavior.
- **Other applications:** verify virtual servers, pool members, monitors, SNAT/return path, logs, and application transactions; only then rebalance traffic to the upgraded members.

## 6. Stop and recovery criteria

Stop if the matrix rejects a version combination, an image compatibility check fails, either controller/partition is unhealthy, tenant status remains Pending/Failed, sync is inconsistent, or a service peer cannot carry traffic. Keep critical DNS/VPN traffic on the known-good alternate system. Do not proceed to the next layer or tenant until the current layer is stable. Do not attempt clean installation or tenant redeployment as an upgrade shortcut; clean installation is destructive. Use the F5OS backup/restore manual and target-release rollback procedures if recovery is needed.

## F5 references

- [VELOS Systems: Software Installation and Upgrade (F5OS 2.0)](https://techdocs.f5.com/en-us/f5os-2-0-0/velos-systems-installation-upgrade/title-install-upgrade-software.html) — controller/partition upgrade methods and existing-tenant upgrade distinction.
- [K86001294: F5OS hardware/software support matrix](https://my.f5.com/manage/s/article/K86001294) and [K9476: F5 hardware/software compatibility matrix](https://my.f5.com/manage/s/article/K9476).
- [K000152827: Controller/partition version mismatch guidance](https://my.f5.com/manage/s/article/K000152827) — controller first, then partition; matching supported versions.
- [VELOS Systems: Backup, Restore, and Migration](https://techdocs.f5.com/en-us/f5os-2-0-0/implementations/velos-systems-backup-restore-migration.html) — back up controller, partition, and tenants.
- [K13845: Supported BIG-IP upgrade paths](https://my.f5.com/manage/s/article/K13845) and [K11661449: BIG-IP DNS upgrade](https://my.f5.com/manage/s/article/K11661449).
- [APM High Availability and Upgrade](https://techdocs.f5.com/en-us/bigip-15-1-0/big-ip-access-policy-manager-authentication-essentials/aaa-high-availability-and-upgrade.html) (version-specific example) and [K01733249: APMClient ISO index](https://my.f5.com/manage/s/article/K01733249).
- [K33251052: BIG-IP tenant upgrade considerations on VELOS](https://my.f5.com/manage/s/article/K33251052) and [K34745165: Managing software images on BIG-IP](https://my.f5.com/manage/s/article/K34745165).
