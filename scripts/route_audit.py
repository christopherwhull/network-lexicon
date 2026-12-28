#!/usr/bin/env python3
"""Offline auditor for pasted Cisco/Junos route output (stdlib only).

Extracts CIDR prefixes from text (advertised/received routes, route tables), then reports
duplicates, default routes, over-specific prefixes, bogon/private space, and (optionally)
differences against an expected list.

  python route_audit.py out.txt [--expect intended.txt] [--internet]
                        [--max-len4 24] [--max-len6 48] [--aggregate]
Use '-' as the file to read stdin.
"""
import argparse
import ipaddress as ip
import re
import sys
from collections import Counter

V4 = re.compile(r"(?<![\d.])((?:\d{1,3}\.){3}\d{1,3})/(\d{1,2})(?![\d])")
V6 = re.compile(r"(?<![0-9A-Fa-f:])((?:[0-9A-Fa-f]{0,4}:){2,7}[0-9A-Fa-f]{0,4})/(\d{1,3})(?![\d])")

BOGONS = [ip.ip_network(n) for n in (
    "0.0.0.0/8", "10.0.0.0/8", "100.64.0.0/10", "127.0.0.0/8", "169.254.0.0/16",
    "172.16.0.0/12", "192.0.0.0/24", "192.0.2.0/24", "192.168.0.0/16", "198.18.0.0/15",
    "198.51.100.0/24", "203.0.113.0/24", "224.0.0.0/4", "240.0.0.0/4",
    "fc00::/7", "fe80::/10", "ff00::/8", "2001:db8::/32", "::1/128", "::/128")]


def extract(text):
    out = []
    for rx in (V4, V6):
        for m in rx.finditer(text):
            try:
                out.append(ip.ip_network(f"{m.group(1)}/{m.group(2)}", strict=False))
            except ValueError:
                pass
    return out


def load_expected(path):
    nets = []
    for line in open(path, encoding="utf-8-sig"):
        line = line.split("#")[0].strip()
        if line:
            nets.append(ip.ip_network(line, strict=False))
    return set(nets)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--expect")
    p.add_argument("--internet", action="store_true", help="flag bogon/private/documentation space")
    p.add_argument("--max-len4", type=int, default=32)
    p.add_argument("--max-len6", type=int, default=128)
    p.add_argument("--aggregate", action="store_true")
    a = p.parse_args()

    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8-sig", errors="replace").read()
    found = extract(text)
    counts = Counter(found)
    uniq = sorted(counts, key=lambda n: (n.version, n.network_address, n.prefixlen))
    v4 = [n for n in uniq if n.version == 4]
    v6 = [n for n in uniq if n.version == 6]
    print(f"Prefixes found: {len(found)} total, {len(uniq)} unique ({len(v4)} IPv4, {len(v6)} IPv6)")

    issues = 0

    def report(title, items):
        nonlocal issues
        if items:
            issues += len(items)
            print(f"\n[{title}] {len(items)}")
            for i in items:
                print(f"  {i}")

    report("DEFAULT ROUTE", [n for n in uniq if n.prefixlen == 0])
    report("DUPLICATES (listed more than once)", [f"{n} x{c}" for n, c in counts.items() if c > 1])
    report("TOO SPECIFIC", [f"{n} (> /{a.max_len4 if n.version == 4 else a.max_len6})" for n in uniq
                            if n.prefixlen > (a.max_len4 if n.version == 4 else a.max_len6)])
    if a.internet:
        report("BOGON / PRIVATE / DOCUMENTATION", [n for n in uniq if n.prefixlen > 0 and any(
            n.version == b.version and n.subnet_of(b) for b in BOGONS)])
    if a.expect:
        exp = load_expected(a.expect)
        got = set(uniq)
        report("MISSING (expected, not present)", sorted(exp - got, key=lambda n: (n.version, n)))
        report("UNEXPECTED (present, not expected)", sorted(got - exp, key=lambda n: (n.version, n)))
    if a.aggregate:
        print("\n[AGGREGATE SUMMARY]")
        for ver in (v4, v6):
            for n in ip.collapse_addresses(ver):
                print(f"  {n}")
    print(f"\nResult: {'OK, no findings' if issues == 0 else f'{issues} finding(s)'}")
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
