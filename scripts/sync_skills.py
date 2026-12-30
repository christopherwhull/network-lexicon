"""Copy the standalone network skills into skills/ so they ship with this repo.

The folders beside this repo are the originals. Edit those, never the copies.

    python scripts/sync_skills.py           copy changes into skills/
    python scripts/sync_skills.py --check   report differences, change nothing (exit 1 if any)
"""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SOURCE = REPO.parent
DEST = REPO / "skills"
SKILLS = """
application-dictionaries arp-and-gratuitous-arp catalyst-nexus-switching common-network-skills
f5-bigip-ltm icmp-redirects-and-cisco ip-addressing-and-subnetting iptv layer1-optics-and-cdp
network-audit-and-inventory nfsv3-and-os-tcp-tuning packet-capture-and-tls
qos-buffers-and-telemetry route-advertisements routing-ospf-bgp-mpls
solarwinds-excel-visio-pipeline timeouts-and-timers tls-handshake-diagnostics
""".split()
SKIP = {".git", ".gitignore", "README.md", "__pycache__", "Thumbs.db", ".DS_Store"}


def published(path):
    """File text as published: LF endings, no personal paths, links that work from skills/."""
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    text = re.sub(r"(C:\\Users\\)[^\\\s`]+(\\)", r"\1johnsmith\2", text)
    return text.replace("](../network-lexicon/", "](../../")


def main():
    check = "--check" in sys.argv[1:]
    missing = [n for n in SKILLS if not (SOURCE / n / "SKILL.md").exists()]
    if missing:
        sys.exit("Source skills not found beside this repo: " + ", ".join(missing))
    want = {}
    for name in SKILLS:
        for f in sorted((SOURCE / name).rglob("*")):
            rel = f.relative_to(SOURCE)
            if f.is_file() and not SKIP & set(rel.parts):
                want[rel] = published(f)
    have = {f.relative_to(DEST) for f in DEST.rglob("*") if f.is_file() and "__pycache__" not in f.parts}
    changed = [r for r, t in want.items() if r not in have
               or (DEST / r).read_text(encoding="utf-8").replace("\r\n", "\n") != t]
    stale = sorted(have - set(want))
    for rel in changed:
        print("update", rel.as_posix())
        if not check:
            (DEST / rel).parent.mkdir(parents=True, exist_ok=True)
            (DEST / rel).write_text(want[rel], encoding="utf-8", newline="\n")
    for rel in stale:
        print("not in source, remove by hand:", rel.as_posix())
    print(f"{len(SKILLS)} skills, {len(want)} files, {len(changed)} changed, {len(stale)} stale")
    return 1 if (check and changed) or stale else 0


if __name__ == "__main__":
    sys.exit(main())
