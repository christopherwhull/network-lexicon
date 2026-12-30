---
name: solarwinds-excel-visio-pipeline
description: End-to-end network data pipeline for moving inventory, topology, and configuration data between SolarWinds Orion/SWIS (SWQL), Excel (.xlsx), CSV, JSON, XML, and Visio (.vsdx) via cisco-visio. Triggers on: "SolarWinds", "SWQL", "orionsdk", "Orion", "Excel to Visio", "CSV to Visio", "XML to JSON", "ImportExcel", "openpyxl", "Visio XML", "network data pipeline".
---

# SolarWinds, Excel, CSV, JSON, XML & Visio Pipeline

Operational patterns for extracting network inventory and topology data from **SolarWinds Orion (SWIS / SWQL)**, normalizing it across **Excel (`.xlsx`)**, **CSV**, **JSON**, and **XML**, and rendering **Visio (`.vsdx`)** diagrams via `cisco-visio` (`build_ooxml.py` and `clone.py`).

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
