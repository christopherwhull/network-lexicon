#!/usr/bin/env python3
"""Standard enterprise network hostname generator (REGION-GEO-ROLE-NN)."""
import argparse

REGIONS = {"NA", "LATAM", "EU", "EMEA", "APAC", "AP"}
ROLES = {"CORE", "DS", "AS", "RTR", "CE", "PE", "FW", "LB", "F5", "WLC", "AP", "DEMARC", "TAP"}


def make_hostname(region: str, geo: str, role: str, num: int, domain: str = "") -> str:
    r, g, rl = region.strip().upper(), geo.strip().upper(), role.strip().upper()
    name = f"{r}-{g}-{rl}-{num:02d}"
    return f"{name}.{domain.strip('.')}" if domain else name


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Generate standardized REGION-GEO-ROLE-NN hostnames.")
    p.add_argument("region", help="Region tag (e.g. NA, EU, APAC)")
    p.add_argument("geo", help="Geographic / IATA / site tag (e.g. AUS, DAL, LON, TYO)")
    p.add_argument("role", help="Device role (e.g. CORE, DS, AS, RTR, FW, F5, WLC)")
    p.add_argument("num", type=int, help="Unit number (1 -> 01)")
    p.add_argument("--domain", default="", help="Optional DNS suffix (e.g. corp.local)")
    a = p.parse_args()
    print(make_hostname(a.region, a.geo, a.role, a.num, a.domain))
