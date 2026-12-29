"""Saturn MODE1/2352 disc access: read the ISO9660 tree and user data.

usage: python tools/disc.py list | extract
"""
import sys, os, struct, hashlib, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "Crows - The Battle Action for SegaSaturn (Japan)"
TRACK1 = os.path.join(ROOT, BASE + " (Track 1).bin")
TRACK2 = os.path.join(ROOT, BASE + " (Track 2).bin")
DISC = os.path.join(ROOT, "work", "source", "disc")

def read_sectors(f, lba, n):
    f.seek(lba * 2352)
    raw = f.read(n * 2352)
    return b"".join(raw[i + 16:i + 16 + 2048] for i in range(0, len(raw), 2352))

def walk(f, lba=None, size=None, prefix=""):
    if lba is None:
        pvd = read_sectors(f, 16, 1)
        assert pvd[1:6] == b"CD001"
        lba, = struct.unpack_from(">I", pvd, 156 + 6)
        size, = struct.unpack_from(">I", pvd, 156 + 14)
    d = read_sectors(f, lba, (size + 2047) // 2048)
    p = 0
    while p < size:
        n = d[p]
        if n == 0:
            p = (p // 2048 + 1) * 2048
            continue
        e = d[p:p + n]
        name = e[33:33 + e[32]]
        flba, = struct.unpack_from(">I", e, 6)
        fsize, = struct.unpack_from(">I", e, 14)
        if name not in (b"\0", b"\1"):
            nm = prefix + name.decode("ascii").split(";")[0]
            if e[25] & 2:
                yield from walk(f, flba, fsize, nm + "/")
            else:
                yield dict(name=nm, lba=flba, size=fsize, dirent=lba * 2048 + p)
        p += n

def main():
    with open(TRACK1, "rb") as f:
        hdr = read_sectors(f, 0, 1)[:256]
        print(hdr[:0xD0].decode("ascii", "replace"))
        for e in sorted(walk(f), key=lambda e: e["lba"]):
            data = read_sectors(f, e["lba"], (e["size"] + 2047) // 2048)[:e["size"]]
            print(f'{e["lba"]:7d} {e["size"]:9d} {e["name"]:28s} {data[:16].hex()}')
            if sys.argv[1:] == ["extract"]:
                p = os.path.join(DISC, e["name"])
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, "wb").write(data)

if __name__ == "__main__":
    main()
