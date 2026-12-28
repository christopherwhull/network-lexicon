#!/usr/bin/env python3
"""IPv4/IPv6 subnet helper (stdlib only).

Usage:
  python subnet_calc.py info 192.0.2.77/26
  python subnet_calc.py split 10.0.0.0/16 --prefix 24 [--limit 16]
  python subnet_calc.py vlsm 10.10.0.0/24 100 50 25 10 2
  python subnet_calc.py summarize 10.1.0.0/24 10.1.1.0/24 10.1.2.0/24 10.1.3.0/24
  python subnet_calc.py contains 10.0.0.0/8 10.1.2.3
  python subnet_calc.py plan6 2001:db8::/32 --prefix 48 [--limit 8]
"""
import argparse
import ipaddress as ip
import math
import sys


def info(a):
    i = ip.ip_interface(a)
    n = i.network
    print(f"Address      : {i.ip}")
    print(f"Network      : {n}  (/{n.prefixlen})")
    print(f"Version      : IPv{n.version}")
    if n.version == 4:
        print(f"Netmask      : {n.netmask}   Wildcard: {n.hostmask}")
        print(f"Broadcast    : {n.broadcast_address}")
        if n.prefixlen <= 30:
            print(f"Usable hosts : {n.num_addresses - 2}  ({n[1]} - {n[-2]})")
        elif n.prefixlen == 31:
            print(f"Usable hosts : 2 (RFC 3021 point-to-point)  ({n[0]} - {n[1]})")
        else:
            print(f"Usable hosts : 1 (/32 host route)")
    else:
        print(f"Range        : {n[0]} - {n[-1]}")
        print(f"Addresses    : 2^{128 - n.prefixlen}")
        print(f"/64 subnets  : {2 ** (64 - n.prefixlen) if n.prefixlen <= 64 else 0}")
    print(f"Private/ULA  : {i.ip.is_private}   Global: {i.ip.is_global}   Link-local: {i.ip.is_link_local}")


def split(cidr, prefix, limit):
    n = ip.ip_network(cidr, strict=False)
    total = 2 ** (prefix - n.prefixlen)
    print(f"{n} -> {total} x /{prefix}")
    for k, s in enumerate(n.subnets(new_prefix=prefix)):
        if k >= limit:
            print(f"... ({total - limit} more)")
            break
        print(s)


def vlsm(cidr, sizes):
    n = ip.ip_network(cidr, strict=False)
    if n.version != 4:
        sys.exit("vlsm is IPv4 only; for IPv6 use plan6 (everything is /64)")
    cur = int(n.network_address)
    end = int(n.broadcast_address)
    for need in sorted(sizes, reverse=True):
        host_bits = max(2, math.ceil(math.log2(need + 2)))
        block = 2 ** host_bits
        cur = (cur + block - 1) // block * block  # align
        if cur + block - 1 > end:
            sys.exit(f"Out of space allocating {need} hosts in {n}")
        s = ip.ip_network((cur, 32 - host_bits))
        print(f"{need:>6} hosts -> {s}  usable {block - 2}  ({s[1]} - {s[-2]})")
        cur += block
    print(f"Remaining    : {end - cur + 1} addresses")


def summarize(nets):
    parsed = [ip.ip_network(x, strict=False) for x in nets]
    out = list(ip.collapse_addresses(parsed))
    for o in out:
        print(o)
    if len(out) > 1:
        print("(not a single clean summary; a covering supernet would include extra space)")


def contains(cidr, addr):
    print(ip.ip_address(addr) in ip.ip_network(cidr, strict=False))


def main():
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("info").add_argument("addr")
    s = sp.add_parser("split"); s.add_argument("cidr"); s.add_argument("--prefix", type=int, required=True); s.add_argument("--limit", type=int, default=16)
    v = sp.add_parser("vlsm"); v.add_argument("cidr"); v.add_argument("sizes", type=int, nargs="+")
    m = sp.add_parser("summarize"); m.add_argument("nets", nargs="+")
    c = sp.add_parser("contains"); c.add_argument("cidr"); c.add_argument("addr")
    q = sp.add_parser("plan6"); q.add_argument("cidr"); q.add_argument("--prefix", type=int, default=48); q.add_argument("--limit", type=int, default=8)
    a = p.parse_args()
    if a.cmd == "info": info(a.addr)
    elif a.cmd in ("split", "plan6"): split(a.cidr, a.prefix, a.limit)
    elif a.cmd == "vlsm": vlsm(a.cidr, a.sizes)
    elif a.cmd == "summarize": summarize(a.nets)
    elif a.cmd == "contains": contains(a.cidr, a.addr)


if __name__ == "__main__":
    main()
