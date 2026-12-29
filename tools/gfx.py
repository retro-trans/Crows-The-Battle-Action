"""Graphics codecs for Crows (Saturn): sprite banks, S2D/DAT/EYE screens, LZSS."""
import os, struct
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISC = os.path.join(ROOT, "work", "source", "disc")

def load(name):
    return open(os.path.join(DISC, name), "rb").read()

def lz_dec(d):
    """LZSS, 4-byte little-endian packed size, 4 KiB ring starting at 0xFEE."""
    n = struct.unpack_from("<I", d)[0]
    d = d[4:4 + n]
    out = bytearray(); ring = bytearray(4096); r = 0xFEE; i = 0
    while i < len(d):
        f = d[i]; i += 1
        for b in range(8):
            if i >= len(d): break
            if f >> b & 1:
                c = d[i]; i += 1
                out.append(c); ring[r] = c; r = (r + 1) & 4095
            else:
                p = d[i] | (d[i + 1] & 0xF0) << 4; k = (d[i + 1] & 15) + 3; i += 2
                for j in range(k):
                    c = ring[(p + j) & 4095]
                    out.append(c); ring[r] = c; r = (r + 1) & 4095
    return bytes(out)

def pal(raw):
    v = np.frombuffer(raw, ">u2").astype(int)
    c = np.stack([(v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3], 1)
    c = c | c >> 5
    a = np.full((len(v), 1), 255)
    return np.hstack([c, a]).astype(np.uint8)

def bank(d):
    """Yield (index, offset, w, h, bpp, palette bytes, index array)."""
    n = struct.unpack_from(">I", d)[0]
    base = 4 + 4 * n
    for i, o in enumerate(struct.unpack_from(">%dI" % n, d, 4)):
        a = base + o
        code, w, h = struct.unpack_from(">3H", d, a)
        if code == 0x5050:
            px = np.frombuffer(d, np.uint8, w * h, a + 6 + 512).reshape(h, w)
            yield i, a, w, h, 8, d[a + 6:a + 518], px
        else:
            b = np.frombuffer(d, np.uint8, w * h // 2, a + 38)
            px = np.stack([b >> 4, b & 15], 1).reshape(h, w)
            yield i, a, w, h, 4, d[a + 6:a + 38], px

def cells(cel, idx, w):
    """8bpp 8x8 cells picked by an index array laid out w cells wide."""
    c = np.frombuffer(cel[:len(cel) // 64 * 64], np.uint8).reshape(-1, 8, 8)
    idx = np.where(np.asarray(idx) < len(c), idx, 0)
    h = len(idx) // w
    return c[idx[:h * w]].reshape(h, w, 8, 8).swapaxes(1, 2).reshape(h * 8, w * 8)

def rgba(px, p):
    return Image.fromarray(pal(p)[px], "RGBA").convert("RGB")
