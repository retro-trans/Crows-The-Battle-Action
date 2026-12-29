"""Compose the opening's narration pages from the position table at 06074030 (x+40, y)."""
import sys; sys.argv = ['x', 'none']; sys.path.insert(0, 'tools')
from render_screens import *
import build
files, _ = build.make()
def pages(cmp):
    d = lz_dec(cmp); p = d[:512]; out = []
    for g in range(3):
        c = np.zeros((224, 320), np.uint8)
        for i in range(8 * g, 8 * g + 8):
            x, y = struct.unpack_from('>2H', EXE, 0x06074030 - BASE + 4 * i); w, h = struct.unpack_from('>2H', EXE, 0x06074094 - BASE + 8 * i)
            t = np.frombuffer(d, np.uint8, w * h, struct.unpack_from('>I', EXE, 0x0607432c - BASE + 8 * i + 4)[0] - 0x260000).reshape(h, w)
            for X in ([x + 44 + 8 * k for k in range(4)] if i == 18 else [x + 40]):
                e = min(320, X + w); r = c[y:y + h, X:e]; q = t[:, :e - X]; r[q > 0] = q[q > 0]
        out.append(rgba(c, p))
    return out
flow([('JP p%d' % i, v) for i, v in enumerate(pages(load('SPRDAT.CMP')))] + [('EN p%d' % i, v) for i, v in enumerate(pages(files['SPRDAT.CMP']))], 'narration_pages.png', 990)
