---
name: solarwinds-excel-visio-pipeline
description: End-to-end network data pipeline for moving inventory, topology, and configuration data between SolarWinds Orion/SWIS (SWQL), Excel (.xlsx), CSV, JSON, XML, and Visio (.vsdx) via cisco-visio. Triggers on: "SolarWinds", "SWQL", "orionsdk", "Orion", "Excel to Visio", "CSV to Visio", "XML to JSON", "ImportExcel", "openpyxl", "Visio XML", "network data pipeline".
---

# SolarWinds, Excel, CSV, JSON, XML & Visio Pipeline

Operational patterns for extracting network inventory and topology data from **SolarWinds Orion (SWIS / SWQL)**, normalizing it across **Excel (`.xlsx`)**, **CSV**, **JSON**, and **XML**, and rendering **Visio (`.vsdx`)** diagrams via `cisco-visio` (`build_ooxml.py` and `clone.py`).

For direct read-only MSSQL host-list extraction from Orion (`dbo.Nodes` / `dbo.Interfaces` -> `.txt` host lists, `nodes.csv`, `interfaces.csv`), see [`solarwinds-node-export`](https://christopherwhull.github.io/solarwinds-node-export/) (`C:\Users\johnsmith\Projects\solarwinds-node-export`).

---

## 1. SolarWinds Orion / SWIS (`orionsdk` & SWQL) -> JSON / CSV

Use the SolarWinds Information Service (SWIS) REST/JSON API via Python `orionsdk` (port `17774` HTTPS).

### Python `orionsdk` Connection & Query Helper

```python
import json
import csv
from orionsdk import SwisClient

swis = SwisClient("orion.example.com", "svc_swis", "PASSWORD", verify=False)  # or pass CA bundle path

def swql_to_json(query: str, out_path: str) -> list[dict]:
    results = swis.query(query)["results"]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    return results

def swql_to_csv(query: str, out_path: str) -> None:
    results = swis.query(query)["results"]
    if not results:
        return
    with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)
```

### Core SWQL Queries

- **Nodes & CustomProperties** (site, role, rack, tier):
```sql
SELECT
    n.NodeID, n.Caption, n.IPAddress, n.Vendor, n.MachineType,
    n.IOSVersion, n.StatusDescription,
    cp.SiteCode, cp.DeviceRole, cp.RackName, cp.RackUnit, cp.Environment
FROM Orion.Nodes n
LEFT JOIN Orion.NodesCustomProperties cp ON n.NodeID = cp.NodeID
WHERE n.Vendor IN ('Cisco', 'F5 Networks', 'Juniper')
ORDER BY cp.SiteCode, n.Caption
```

- **Interfaces** (trunk/access, speed, oper status):
```sql
SELECT
    i.NodeID, n.Caption AS NodeName, i.InterfaceIndex, i.Name,
    i.Alias, i.Speed, i.OperStatus, i.MAC
FROM Orion.NPM.Interfaces i
JOIN Orion.Nodes n ON i.NodeID = n.NodeID
WHERE i.OperStatus = 1
```

- **TopologyConnections** (L2/L3 CDP/LLDP neighbor links for Visio edges):
```sql
SELECT
    t.SrcNodeID, sn.Caption AS SrcNode, t.SrcInterfaceID, si.Name AS SrcPort,
    t.DestNodeID, dn.Caption AS DestNode, t.DestInterfaceID, di.Name AS DestPort,
    t.LayerType
FROM Orion.TopologyConnections t
JOIN Orion.Nodes sn ON t.SrcNodeID = sn.NodeID
JOIN Orion.Nodes dn ON t.DestNodeID = dn.NodeID
LEFT JOIN Orion.NPM.Interfaces si ON t.SrcInterfaceID = si.InterfaceID
LEFT JOIN Orion.NPM.Interfaces di ON t.DestInterfaceID = di.InterfaceID
```

- **NCM Configs** (latest running config per node):
```sql
SELECT
    c.NodeID, n.NodeCaption, c.ConfigType, c.DownloadTime, c.Config
FROM NCM.ConfigArchive c
JOIN NCM.Nodes n ON c.NodeID = n.NodeID
WHERE c.ConfigType = 'Running'
  AND c.DownloadTime = (
      SELECT MAX(c2.DownloadTime) FROM NCM.ConfigArchive c2
      WHERE c2.NodeID = c.NodeID AND c2.ConfigType = 'Running'
  )
```

---

## SolarWinds Orion Schema: Nodes, Interfaces & IPs

Understanding how SolarWinds Orion's SWIS entities relate is essential for accurate inventory exports, IPAM reconciliation, and Visio topology generation.

### Entity Overview

1. **`Orion.Nodes`** (Primary managed device table)
   - `NodeID` (Int32, PK): Unique Orion node identifier.
   - `Caption` (String): Display name in Orion (usually hostname or FQDN).
   - `IPAddress` (String): Primary polling/management IP address.
   - `IPAddressType` (String): `IPv4` or `IPv6`.
   - `DNS` (String): Resolved DNS name.
   - `SysName` (String): SNMP `sysName` reported by the device.
   - `Vendor` (String): Device vendor (e.g., `Cisco`, `F5 Networks`, `Juniper`).
   - `MachineType` (String): Hardware model / OS family (e.g., `Cisco Catalyst 9300`, `BIG-IP`).
   - `Status` (Int32): Numeric Orion status (`1` = Up, `2` = Down, `3` = Warning, `9` = Unmanaged, `14` = Critical).
   - `EngineID` (Int32): Polling engine ID managing the node.
   - `Location` (String): SNMP `sysLocation`.
   - `ObjectSubType` (String): Polling method (`SNMP`, `ICMP`, `WMI`, `Agent`).

2. **`Orion.NPM.Interfaces`** (Discovered physical and logical interfaces)
   - `InterfaceID` (Int32, PK): Unique Orion interface identifier.
   - `NodeID` (Int32, FK -> `Orion.Nodes.NodeID`): Owning node.
   - `InterfaceIndex` (Int32): SNMP `ifIndex` (unique per `NodeID`, **not** globally unique).
   - `InterfaceName` (String): Short interface name (`Gi1/0/1`, `Vlan100`, `Loopback0`).
   - `Caption` (String): Full Orion interface caption (often `InterfaceName - Alias`).
   - `Alias` (String): SNMP `ifAlias` / interface description.
   - `MAC` (String): Layer 2 MAC address (without colons in some Orion versions).
   - `Speed` (Int64): Interface speed in bps (`ifSpeed` / `ifHighSpeed`).
   - `MTU` (Int32): Interface MTU in bytes.
   - `AdminStatus` (Int32): Administrative status (`1` = Up, `2` = Down, `3` = Testing).
   - `OperStatus` (Int32): Operational status (`1` = Up, `2` = Down, `3` = Testing, `4` = Unknown, `5` = Dormant).
   - `TypeDescription` (String): Interface media/type description (e.g., `Ethernet`, `L3IPVLAN`, `SoftwareLoopback`).

3. **`Orion.NodeIPAddresses`** (All IP addresses bound to a node)
   - `NodeID` (Int32, FK -> `Orion.Nodes.NodeID`): Owning node.
   - `InterfaceIndex` (Int32): SNMP `ifIndex` of the interface hosting this IP.
   - `IPAddress` (String): IPv4 or IPv6 address.
   - `SubnetMask` (String): Subnet mask (e.g., `255.255.255.0`).
   - `IPAddressType` (String): `IPv4` or `IPv6`.
   - **How secondary IPs, SVIs, Loopbacks, and VIPs map back:** `Orion.Nodes.IPAddress` only stores the single *polling* IP. Every additional IP on the device—secondary interface IPs, VLAN SVIs (`Vlan100`), Loopbacks (`Loopback0`), and F5/load-balancer VIPs or Self-IPs—appears as a row in `Orion.NodeIPAddresses` keyed by `(NodeID, InterfaceIndex)`. Joining on **both** `NodeID` and `InterfaceIndex` maps each IP to its exact `Orion.NPM.Interfaces` record (use `LEFT JOIN` because some Loopbacks, VIPs, or unmonitored interfaces may exist in `NodeIPAddresses` without a corresponding monitored row in `Orion.NPM.Interfaces`).

### Exact SWQL `JOIN` Query (Nodes + Interfaces + IPs)

```sql
SELECT
    n.NodeID,
    n.Caption AS NodeCaption,
    n.IPAddress AS PollingIP,
    n.Vendor,
    n.MachineType,
    n.Status AS NodeStatus,
    ip.IPAddress AS BoundIP,
    ip.SubnetMask,
    ip.IPAddressType,
    ip.InterfaceIndex,
    i.InterfaceID,
    i.InterfaceName,
    i.Caption AS InterfaceCaption,
    i.Alias,
    i.MAC,
    i.Speed,
    i.MTU,
    i.AdminStatus,
    i.OperStatus,
    i.TypeDescription
FROM Orion.Nodes n
JOIN Orion.NodeIPAddresses ip
    ON n.NodeID = ip.NodeID
LEFT JOIN Orion.NPM.Interfaces i
    ON ip.NodeID = i.NodeID
   AND ip.InterfaceIndex = i.InterfaceIndex
ORDER BY n.Caption, ip.InterfaceIndex, ip.IPAddress
```

### F5 BIG-IP LTM SWIS Entities (`Orion.F5.*`)

When SolarWinds NPM polls an F5 BIG-IP appliance, LTM objects are exposed under the `Orion.F5.LTM.*` namespace, linked back to the parent BIG-IP device in `Orion.Nodes` via `NodeID`:

1. **`Orion.F5.LTM.VirtualServer` (VIP):**
   - `VirtualServerID` (Int32, PK), `NodeID` (Int32, FK -> `Orion.Nodes.NodeID`), `Name` (String), `IPAddress` (String), `Port` (Int32), `Protocol` (String), `PoolID` (Int32, FK -> `Orion.F5.LTM.Pool.PoolID`), `F5Status` (Int32), `EnabledState` (Int32), `ConnectionLimit` (Int64).
2. **`Orion.F5.LTM.Pool` (Pool):**
   - `PoolID` (Int32, PK), `NodeID` (Int32, FK -> `Orion.Nodes.NodeID`), `Name` (String), `LoadBalancingMode` (String), `MonitorAssociation` (String), `F5Status` (Int32), `ActiveMemberCount` (Int32).
3. **`Orion.F5.LTM.Node` (Node):**
   - `F5NodeID` (Int32, PK), `NodeID` (Int32, FK -> `Orion.Nodes.NodeID`), `Name` (String), `IPAddress` (String), `F5Status` (Int32), `EnabledState` (Int32), `MonitorStatus` (Int32).
4. **`Orion.F5.LTM.PoolMember` (Member):**
   - `MemberID` (Int32, PK), `PoolID` (Int32, FK -> `Orion.F5.LTM.Pool.PoolID`), `F5NodeID` (Int32, FK -> `Orion.F5.LTM.Node.F5NodeID`), `NodeID` (Int32, FK -> `Orion.Nodes.NodeID`), `Name` (String), `IPAddress` (String), `Port` (Int32), `F5Status` (Int32), `EnabledState` (Int32), `Ratio` (Int32), `CurrentConnections` (Int64).
5. **Profiles & Policies:**
   - `Orion.F5.LTM.Profile` and `Orion.F5.LTM.VirtualServerProfile` map attached LTM profiles (`TCP`, `ClientSSL`, `ServerSSL`, `HTTP`, `Persistence`) to each virtual server.
   - `Orion.F5.LTM.Policy` and `iRule` associations track LTM traffic policies and iRules bound to a `VirtualServerID`.

#### SWQL `JOIN` Query (VIP -> Pool -> Pool Member -> Node -> Orion Device)

```sql
SELECT
    n.NodeID,
    n.Caption AS F5Device,
    vs.VirtualServerID,
    vs.Name AS VIPName,
    vs.IPAddress AS VIPIP,
    vs.Port AS VIPPort,
    vs.Protocol,
    vs.F5Status AS VIPStatus,
    vs.EnabledState AS VIPEnabled,
    vs.ConnectionLimit,
    p.PoolID,
    p.Name AS PoolName,
    p.LoadBalancingMode,
    p.MonitorAssociation,
    p.ActiveMemberCount,
    pm.MemberID,
    pm.Name AS MemberName,
    pm.IPAddress AS MemberIP,
    pm.Port AS MemberPort,
    pm.F5Status AS MemberStatus,
    pm.EnabledState AS MemberEnabled,
    pm.Ratio,
    pm.CurrentConnections,
    fn.F5NodeID,
    fn.Name AS F5NodeName,
    fn.MonitorStatus AS NodeMonitorStatus
FROM Orion.Nodes n
JOIN Orion.F5.LTM.VirtualServer vs
    ON n.NodeID = vs.NodeID
LEFT JOIN Orion.F5.LTM.Pool p
    ON vs.PoolID = p.PoolID
   AND vs.NodeID = p.NodeID
LEFT JOIN Orion.F5.LTM.PoolMember pm
    ON p.PoolID = pm.PoolID
   AND p.NodeID = pm.NodeID
LEFT JOIN Orion.F5.LTM.Node fn
    ON pm.F5NodeID = fn.F5NodeID
   AND pm.NodeID = fn.NodeID
ORDER BY n.Caption, vs.Name, pm.IPAddress, pm.Port
```

---

## 2. Excel (`.xlsx`) <-> CSV <-> JSON Normalization

### Key Pitfalls & Rules
- **Leading zeros (VLANs, ports, rack units, ASNs):** Never let Excel or `pandas` auto-parse `"0010"` or `"01/01"` as integers or dates. Force string types (`dtype=str` in `pandas`, `@` text format in `openpyxl`, or `utf-8-sig` CSV).
- **IPv4 / IPv6 sorting:** Sort by `ipaddress.ip_address(x)` rather than lexicographical string order (`10.0.0.2` before `10.0.0.10`).
- **Multi-tab workbooks:** Map each workbook tab (`Nodes`, `Links`, `RackAssets`, `Subnets`) to a dedicated JSON array or CSV file.

### Python `openpyxl` (Preserving Leading Zeros & Multi-Tab Export)

```python
import ipaddress
import openpyxl

wb = openpyxl.load_workbook("network_inventory.xlsx", data_only=True)
nodes = []
ws = wb["Nodes"]
headers = [cell.value for cell in ws[1]]
for row in ws.iter_rows(min_row=2, values_only=True):
    if not any(row):
        continue
    rec = dict(zip(headers, [str(v) if v is not None else "" for v in row]))
    nodes.append(rec)

nodes.sort(key=lambda r: ipaddress.ip_address(r["IPAddress"]) if r.get("IPAddress") else ipaddress.IPv4Address("0.0.0.0"))
```

### Python `pandas` (Safe String Normalization)

```python
import pandas as pd

df = pd.read_excel("network_inventory.xlsx", sheet_name="Nodes", dtype=str).fillna("")
df.to_csv("nodes.csv", index=False, encoding="utf-8-sig")
df.to_json("nodes.json", orient="records", indent=2)
```

### PowerShell `ImportExcel` (No Excel COM Required)

```powershell
# Export multi-tab workbook from CSVs
Import-Csv .\nodes.csv | Export-Excel -Path .\inventory.xlsx -WorksheetName "Nodes" -AutoSize -FreezeTopRow -BoldTopRow
Import-Csv .\links.csv | Export-Excel -Path .\inventory.xlsx -WorksheetName "Links" -AutoSize -FreezeTopRow -BoldTopRow

# Read back as JSON
Import-Excel -Path .\inventory.xlsx -WorksheetName "Nodes" | ConvertTo-Json -Depth 5 | Set-Content .\nodes.json -Encoding UTF8
```

---

## 3. JSON / CSV -> Visio (`.vsdx`) via `cisco-visio`

Use the workspace `.venv` (`C:\Users\johnsmith\Projects\.venv\Scripts\python.exe`) from `C:\Users\johnsmith\Projects\.claude\skills\cisco-visio\scripts\`:

### A. From-Scratch Topologies & Racks (`build_ooxml.py`)
Fast (~0.05–0.70s), COM-free OOXML generation using `.vssx` Cisco & F5 stencils:
```powershell
C:\Users\johnsmith\Projects\.venv\Scripts\python.exe -m cisco_visio.build_ooxml `
  --spec C:\path\to\topology_spec.json `
  --output C:\path\to\output.vsdx
```
- Map SWQL `Nodes` -> `nodes[]` (`id`, `label`, `master`, `tier`, `width`, `height`, optional `ip`) and `TopologyConnections` -> `connectors[]` (`from`, `to`, `linkType`, `label`). Field reference: `cisco-visio` `references/spec-schema.md`.
- Map the `RackAssets` CSV -> `racksCsv` on a page with `"type": "rack"` (keep native aspect ratio; pass `"ru": 2` explicitly for F5 `r10000`).

### B. Template Tab Cloning & Shape Data Injection (`clone.py`)
Duplicates existing template tabs and patches text / Shape Data from JSON and/or CSV:
```powershell
C:\Users\johnsmith\Projects\.venv\Scripts\python.exe -m cisco_visio.clone `
  --template C:\path\to\Branch-Template.vsdx `
  --spec C:\path\to\sites.json `
  --csv C:\path\to\branch_assets.csv `
  --output C:\path\to\All-Branches.vsdx
```
- Always run `python -m cisco_visio.validate <file.vsdx>` (auto-runs after `build_ooxml` and `clone`) to verify zero OOXML defects.

---

## 4. XML <-> JSON / OOXML

### SolarWinds XML Exports & Config Parsing (`xml.etree.ElementTree`)
```python
import json
import xml.etree.ElementTree as ET

tree = ET.parse("solarwinds_export.xml")
root = tree.getroot()
records = [{child.tag: (child.text or "").strip() for child in elem} for elem in root]
with open("solarwinds_export.json", "w", encoding="utf-8") as f:
    json.dump(records, f, indent=2)
```

### Visio `.vsdx` Internal OOXML (`page*.xml`, `masters.xml`)
A `.vsdx` file is a ZIP archive containing `visio/pages/page1.xml`, `visio/masters/masters.xml`, etc.:
```python
import zipfile
import xml.etree.ElementTree as ET

NS = {"v": "http://schemas.microsoft.com/office/visio/2012/main"}
with zipfile.ZipFile("diagram.vsdx", "r") as z:
    with z.open("visio/pages/page1.xml") as f:
        root = ET.parse(f).getroot()
        for shape in root.findall(".//v:Shape", NS):
            name = shape.attrib.get("NameU", "")
            text_el = shape.find("v:Text", NS)
            text = "".join(text_el.itertext()).strip() if text_el is not None else ""
            if name or text:
                print(f"{name}: {text}")
```

---

## 5. End-to-End Pipeline Example (SolarWinds -> Excel/CSV -> Visio `.vsdx` + App Dictionary)

```python
import json
from orionsdk import SwisClient

swis = SwisClient("orion.example.com", "svc_swis", "PASSWORD", verify=False)

nodes = swis.query("""
    SELECT n.Caption AS id, n.Caption AS label, n.IPAddress AS ip,
           cp.DeviceRole AS role, cp.SiteCode AS site
    FROM Orion.Nodes n
    LEFT JOIN Orion.NodesCustomProperties cp ON n.NodeID = cp.NodeID
    WHERE cp.SiteCode = 'DAL01'
""")["results"]

links = swis.query("""
    SELECT sn.Caption AS [from], dn.Caption AS [to],
           si.Name + ' <-> ' + di.Name AS label
    FROM Orion.TopologyConnections t
    JOIN Orion.Nodes sn ON t.SrcNodeID = sn.NodeID
    JOIN Orion.Nodes dn ON t.DestNodeID = dn.NodeID
    LEFT JOIN Orion.NPM.Interfaces si ON t.SrcInterfaceID = si.InterfaceID
    LEFT JOIN Orion.NPM.Interfaces di ON t.DestInterfaceID = di.InterfaceID
    WHERE sn.CustomProperties.SiteCode = 'DAL01'
""")["results"]

spec = {
    "diagram": {"title": "DAL01 Topology (SolarWinds Live)", "pageName": "DAL01"},
    # Set master and tier per node from its role; tier drives the automatic layout.
    "nodes": [{"id": n["id"], "label": f"{n['label']}\n{n['ip']}", "ip": n["ip"],
               "master": "Router", "tier": "core", "width": 1.0, "height": 0.75} for n in nodes],
    "connectors": links,
}
with open("dal01_spec.json", "w", encoding="utf-8") as f:
    json.dump(spec, f, indent=2)
```
Then render:
```powershell
C:\Users\johnsmith\Projects\.venv\Scripts\python.exe -m cisco_visio.build_ooxml --spec dal01_spec.json --output DAL01.vsdx
```
