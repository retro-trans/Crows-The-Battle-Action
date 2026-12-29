"""LZSS re-encoder that keeps the original tokens outside an edited span."""
import struct
def tokens(d):
    n = struct.unpack_from('<I', d)[0]; d = d[4:4 + n]; i = 0; pos = 0; out = []
    while i < len(d):
        f = d[i]; i += 1
        for b in range(8):
            if i >= len(d): break
            if f >> b & 1: out.append((pos, 1, d[i:i + 1])); i += 1; pos += 1
            else:
                k = (d[i + 1] & 15) + 3; out.append((pos, k, d[i:i + 2])); i += 2; pos += k
    return out
def pack(toks):
    o = bytearray()
    for i in range(0, len(toks), 8):
        g = toks[i:i + 8]; o.append(sum((len(t[2]) == 1) << b for b, t in enumerate(g)))
        for t in g: o += t[2]
    return struct.pack('<I', len(o)) + bytes(o)
def encode(data, a, b):
    """Optimal parse of data[a:b]; matches may look back 4078 bytes (never into the preset ring)."""
    best = [(1, 0)] * (b - a); tab = {}
    for p in range(max(0, a - 4078), b):
        if p >= a:
            m = min(18, b - p); bl, bd = 1, 0
            if m >= 3:
                for q in reversed(tab.get(data[p:p + 3], ())[-256:]):
                    if p - q > 4078: break
                    k = 3
                    while k < m and data[q + k] == data[p + k]: k += 1
                    if k > bl: bl, bd = k, q
                    if k == m: break
            best[p - a] = (bl, bd)
        tab.setdefault(bytes(data[p:p + 3]), []).append(p)
    n = b - a; cost = [0] * (n + 1); ch = [1] * n
    for i in range(n - 1, -1, -1):
        cost[i] = 9 + cost[i + 1]
        for k in range(3, best[i][0] + 1):
            if 17 + cost[i + k] < cost[i]: cost[i] = 17 + cost[i + k]; ch[i] = k
    out = []; i = 0
    while i < n:
        p = a + i; k = ch[i]
        if k == 1: out.append((p, 1, bytes(data[p:p + 1])))
        else:
            r = (best[i][1] + 0xFEE) & 4095; out.append((p, k, bytes((r & 255, r >> 4 & 0xF0 | k - 3))))
        i += k
    return out
def recompress(orig_cmp, old, new):
    assert len(old) == len(new)
    diff = [i for i in range(len(old)) if old[i] != new[i]]
    if not diff: return orig_cmp
    t = tokens(orig_cmp); lo, hi = diff[0], diff[-1] + 4096
    head = [x for x in t if x[0] + x[1] <= lo]; a = head[-1][0] + head[-1][1] if head else 0
    tail = [x for x in t if x[0] >= hi]; b = tail[0][0] if tail else len(new)
    return pack(head + encode(bytes(new), a, b) + tail)
