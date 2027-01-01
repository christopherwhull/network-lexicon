# BIG-IQ: iHealth and Software Image Staging

BIG-IQ is useful when BIG-IP management and support workflows need a controlled central point. For iHealth, it can collect QKViews from managed BIG-IP devices, upload them to F5 iHealth, and retrieve reports. For software, it can hold a BIG-IP image in its repository and copy it to managed devices. These are application-level management workflows: BIG-IQ is not a transparent network proxy, and it is not the upgrade manager for the VELOS/F5OS host layer.

## BIG-IQ as the iHealth Upload Path

### What happens

1. BIG-IQ creates or obtains a QKView from a managed BIG-IP over the management relationship.
2. BIG-IQ transfers that diagnostic archive to F5 iHealth using the configured iHealth credentials.
3. iHealth analyzes the QKView and returns a report to BIG-IQ. An upload task can be associated with an F5 support case.

This lets security teams keep direct Internet access off the BIG-IP management plane while permitting an approved outbound path from BIG-IQ. BIG-IQ still needs DNS and outbound HTTPS access to the current F5 iHealth service names. Check F5's live hosted-service requirements rather than pinning firewall rules to old addresses; F5 documents endpoint/IP changes and required services in [K15202](https://my.f5.com/manage/s/article/K15202).

### Operational workflow

- In BIG-IQ, configure the iHealth credentials and test them before scheduling or starting uploads. Use a controlled F5 Support SSO account with the required access.
- Start with an on-demand QKView and verify the sequence through collection, transfer, upload, analysis, and report retrieval. Schedule recurring uploads only after the on-demand path works.
- Attach the support case number when applicable, so the upload is associated with the case.
- If BIG-IQ cannot reach iHealth, investigate BIG-IQ DNS, its egress firewall/proxy route, TLS trust, credentials, and BIG-IQ version. F5 documents an iHealth API-token issue for BIG-IQ 8.2 and earlier; the fix is in 8.3 and later. See [K000134752](https://my.f5.com/manage/s/article/K000134752).

F5's [BIG-IQ iHealth guide](https://techdocs.f5.com/en-us/bigiq-8-1-0/big-iq-monitoring-and-reports/troubleshooting-using-ihealth.html) describes QKView collection, upload tasks, reports, and scheduled uploads. The [F5 service endpoint list](https://my.f5.com/manage/s/article/K15202) identifies the egress requirements.

### Trust and data handling

A QKView is a diagnostic snapshot with configuration, logs, command output, and platform information. Treat it as sensitive operational data even though some secrets are excluded by default. F5 describes QKView collection and sensitive-data obfuscation in [K55559493](https://my.f5.com/manage/s/article/K55559493).

- Restrict who can create, upload, view, export, and delete QKViews and reports in BIG-IQ and iHealth.
- Collect only the devices and time periods needed for the task; use the available exclusion or obfuscation controls where appropriate.
- Use the approved outbound path and keep audit records of device, operator/task, time, and support case.
- Apply the organization's retention and deletion rules to local QKViews and downloaded reports.

BIG-IQ centralizes this workflow; it does not make QKViews non-sensitive, replace access approvals, or provide a general-purpose proxy for unrelated traffic.

## Moving BIG-IP Upgrade Images into a Restricted Network

BIG-IQ can act as a managed software-image repository and transfer point when a BIG-IP cannot accept an ISO directly from an admin workstation. F5 documents importing an ISO into BIG-IQ and then using a managed-device install task to copy it to a BIG-IP. See [K000151916](https://my.f5.com/manage/s/article/K000151916) and the [BIG-IQ upgrade guide](https://my.f5.com/manage/s/article/K14812626).

### Controlled staging path

1. **Select the right image.** Confirm the BIG-IP target platform, current version, supported upgrade path, and required release/hotfix. Do not substitute a recovery image for an upgrade image. F5 describes the image variants in [K03203114](https://my.f5.com/manage/s/article/K03203114).
2. **Download from the approved source.** Obtain the ISO and its matching verification files from MyF5 Downloads on a controlled staging system. Record the exact filenames, version/build, source, and acquisition date.
3. **Verify before crossing the boundary.** Prefer F5's `.sig` and `.pem` authenticity verification where provided. F5 recommends this over MD5; use the matching MD5 file as an additional transfer-integrity check if required by local process. See [K24341140](https://my.f5.com/manage/s/article/K24341140) and [K8337](https://my.f5.com/manage/s/article/K8337).
4. **Transfer through the approved path.** Move the image and verification files using the organization's approved malware-scanning, media, file-transfer, and custody controls. Keep hashes and transfer approvals with the change record. Do not fetch images from an unapproved mirror.
5. **Stage on BIG-IQ.** In BIG-IQ, use **Devices > Software Management > Software Images > Upload**. Confirm the expected image name and version are visible in the repository. Uploading the file to BIG-IQ does not install it.
6. **Copy only, if separating transfer from activation.** Create a Managed Device Install task and select **Pause after the software image has been copied to devices** without selecting the installation action. Run the task, then confirm the image is present on the target BIG-IP under `/shared/images`. F5 documents this copy-only option in [K000151916](https://my.f5.com/manage/s/article/K000151916).
7. **Verify at the destination.** Re-check the file identity and integrity after transfer using the approved signature/checksum method. Keep the image staged until the separately approved upgrade procedure begins.
8. **Install in the maintenance workflow.** BIG-IQ can orchestrate supported BIG-IP software installations, but it does not decide compatibility or replace the platform-specific HA/guest sequence. Follow the version-specific BIG-IP or vCMP runbook and release notes.

### Boundary and product limits

- A disconnected BIG-IQ cannot upload a QKView to F5 iHealth unless an approved network path becomes available. The alternative is controlled export of the QKView and an approved manual upload from a system that can reach iHealth.
- BIG-IQ's managed image workflow is for supported BIG-IP devices and versions. Do not assume that uploading an ISO to BIG-IQ updates a VIPRION vCMP host, VELOS chassis, F5OS controller/partition, or tenant. Those layers have their own image, compatibility, and upgrade procedures.
- Uploading an image to BIG-IQ or copying it to `/shared/images` is staging, not installation. Keep the install task separate so image transfer and service-impacting activation have distinct approvals.
- A checksum confirms file integrity against the referenced value; the signature/PEM verification provides the stronger authenticity check. Preserve both verification evidence and the original vendor files through the transfer process.

## References

- [F5 BIG-IQ troubleshooting using iHealth](https://techdocs.f5.com/en-us/bigiq-8-1-0/big-iq-monitoring-and-reports/troubleshooting-using-ihealth.html)
- [F5 hosted services and firewall endpoints, K15202](https://my.f5.com/manage/s/article/K15202)
- [QKView sensitive-data obfuscation, K55559493](https://my.f5.com/manage/s/article/K55559493)
- [Copying a BIG-IP software image through BIG-IQ, K000151916](https://my.f5.com/manage/s/article/K000151916)
- [BIG-IP upgrade using BIG-IQ, K14812626](https://my.f5.com/manage/s/article/K14812626)
- [F5 image variants, K03203114](https://my.f5.com/manage/s/article/K03203114)
- [Image authenticity verification, K24341140](https://my.f5.com/manage/s/article/K24341140)
- [Checksum verification, K8337](https://my.f5.com/manage/s/article/K8337)
