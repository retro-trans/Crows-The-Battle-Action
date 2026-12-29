"""Render S2D, EYE/DEMO and stage DAT screens. usage: render_screens.py s2d|eye|dat"""
import sys; sys.path.insert(0, 'tools')
from gfx import *
from PIL import ImageDraw
OUT = 'work/source/render/'; os.makedirs(OUT, exist_ok=True)
def s2d(d):
    ch = [struct.unpack_from('>II', d, 32 + 16 * i) for i in range(4)]
    m = d[ch[0][0] + 16:ch[0][0] + ch[0][1]]
    cel = d[ch[1][0] + 16:ch[1][0] + ch[1][1]]
    p = d[ch[2][0] + 16:ch[2][0] + 16 + 512]
    return m, cel, p
def u16(b): return np.frombuffer(b, '>u2').astype(int)
def sheet(items, name, cols):
    w = max(i.size[0] for _, i in items) + 6; h = max(i.size[1] for _, i in items) + 14
    im = Image.new('RGB', (w * cols, h * ((len(items) + cols - 1) // cols)), (90, 0, 90)); dr = ImageDraw.Draw(im)
    for k, (n, i) in enumerate(items):
        x, y = k % cols * w, k // cols * h; im.paste(i, (x, y + 12)); dr.text((x, y), n, fill=(255, 255, 0))
    im.save(OUT + name); print(name, im.size)
def map16(cel, words, p, w=32, step=2):
    """16x16 characters, 4 cells each"""
    i = np.asarray(words) // step; n = len(i) // w
    c = np.frombuffer(cel + bytes(-len(cel) % 256), np.uint8).reshape(-1, 2, 2, 8, 8).swapaxes(2, 3).reshape(-1, 16, 16)
    i = np.where(i < len(c), i, 0)[:n * w].reshape(n, w)
    return rgba(c[i].swapaxes(1, 2).reshape(n * 16, w * 16), p)
mode = sys.argv[1]
if mode == 's2d':
    its = []
    for n in ['END%03d.S2D' % i for i in range(11)] + ['OPTI_BG0.S2D', 'C_SERBG0.S2D', 'C_SERBG2.S2D']:
        m, cel, p = s2d(load(n)); w = u16(m)
        two = w[0::2].max() == 0 or len(m) >= 0x2000
        idx = (w[1::2] if len(m) == 0x1000 and w[0::2].max() < 16 else w)
        print(n, hex(len(m)), hex(len(cel)), 'max', idx.max(), 'step', sorted(set(np.diff(np.unique(idx)))) [:4], w[:8])
        its.append((n, rgba(cells(cel, np.arange(len(cel) // 64 // 40 * 40), 40), p)))
    sheet(its, 's2d_cells.png', 5)
if mode == 'eye':
    its = []
    for a, b, c, k in [('EYE_BG%02d', 'EYE_MAP%d', 'EYE_PAL%d', 5), ('DEMO%02d', 'DE_MAP%02d', 'DE_PAL%02d', 4)]:
        for i in range(1, k + 1):
            its.append((a % i, map16(load(a % i + '.BIN'), u16(load(b % i + '.BIN')), load(c % i + '.BIN')).crop((0, 0, 320, 224))))
    sheet(its, 'eye.png', 3)
if mode == 'dat':
    import glob
    its = []
    for f in sorted(glob.glob(DISC + '/*.DAT')):
        d = open(f, 'rb').read(); o = 0x28
        for L in range(3):
            t, z, cs, ms, ps, co, mo, po, pw, ph = struct.unpack_from('>10I', d, o); o += 40
            if t != 0x100001: continue
            cel, w, p = d[co:co + cs], u16(d[mo:mo + ms]), d[po:po + ps]
            print(os.path.basename(f), L, hex(cs), 'max', w.max(), 'step', sorted(set(np.diff(np.unique(w))))[:4], pw, ph, w[:6])
EXE = load('0SL.BIN'); BASE = 0x06004000
def vdp1(cmp, tab, lst, n):
    """VDP1 textures of a .CMP: (index, w, h, offset in unpacked data, pixels), palette."""
    d = lz_dec(load(cmp)); r = []
    for i in range(n):
        t, _, src = struct.unpack_from('>HHI', EXE, lst - BASE + 8 * i)
        w, h, v, s = struct.unpack_from('>4H', EXE, tab - BASE + 8 * t); o = src - 0x260000
        if o + w * h > len(d): print('short', cmp, i, w, h, hex(o)); continue
        r.append((t, w, h, o, np.frombuffer(d, np.uint8, w * h, o).reshape(h, w)))
    return r, d[:512]
def map2w(cel, raw, p, pw=1):
    """2-word patterns, 16x16 characters, 32x32 per page, pw pages wide."""
    v = np.frombuffer(raw, '>u4').astype(np.int64); n = len(v) // 1024
    c = np.frombuffer(cel + bytes(-len(cel) % 256), np.uint8).reshape(-1, 2, 2, 8, 8).swapaxes(2, 3).reshape(-1, 16, 16)
    out = np.zeros((n, 512, 512), np.uint8)
    for k, e in enumerate(v):
        i = int(e & 0x7fff) // 8; t = c[i] if i < len(c) else c[0] * 0
        if e >> 30 & 1: t = t[:, ::-1]
        if e >> 31: t = t[::-1]
        y, x = k % 1024 // 32 * 16, k % 32 * 16; out[k // 1024, y:y + 16, x:x + 16] = t
    return rgba(np.hstack(list(out)), p)
def flow(items, name, W=1280, s=1):
    x = y = rh = 0; pos = []
    for n, i in items:
        w, h = i.size[0] * s, i.size[1] * s
        if x + w > W: x = 0; y += rh; rh = 0
        pos.append((x, y)); x += w + 6; rh = max(rh, h + 14)
    im = Image.new('RGB', (W, y + rh), (90, 0, 90)); dr = ImageDraw.Draw(im)
    for (n, i), (x, y) in zip(items, pos):
        im.paste(i.resize((i.size[0] * s, i.size[1] * s), 0), (x, y + 12)); dr.text((x, y), str(n), fill=(255, 255, 0))
    im.save(OUT + name); print(name, im.size)
if mode == 'cmp':
    for f, t, l, n in [('SPRDAT', 0x06074094, 0x0607432c, 83), ('SPR_EYE', 0x060758f4, 0x06075964, 14)]:
        r, p = vdp1(f + '.CMP', t, l, n); flow([(a[0], rgba(a[4], p)) for a in r], f + '.png')
if mode == 'op':
    cel = lz_dec(load('BGCEL.CMP')); m = u16(load('OP_MAP.BIN')); p = load('OP_PAL.BIN')
    its, base = [], 0
    for k in range(11):   # every screen has its own run of characters
        w = m[1024 * k:1024 * k + 1024]; its.append(('OP%d' % k, map16(cel[base * 256:], w, p[512 * k:512 * k + 512]).crop((0, 0, 320, 224)))); base += w.max() // 2 + 1
    sheet(its, 'op.png', 4)
if mode == 'maps':
    its = []
    for n in ['END%03d.S2D' % i for i in range(11)] + ['OPTI_BG0.S2D', 'C_SERBG0.S2D', 'C_SERBG2.S2D']:
        m, cel, p = s2d(load(n)); its.append((n, map2w(cel, m[:4096], p).crop((0, 0, 320, 240))))
    sheet(its, 's2d.png', 5)
if mode == 'dat2':
    import glob
    pre = sys.argv[2]
    its = []
    for f in sorted(glob.glob(DISC + '/' + pre + '*.DAT')):
        d = open(f, 'rb').read(); o = 0x28
        for L in range(3):
            t, z, cs, ms, ps, co, mo, po, pw, ph = struct.unpack_from('>10I', d, o); o += 40
            if t != 0x100001: continue
            its.append(('%s/%d' % (os.path.basename(f), L), map2w(d[co:co + cs], d[mo:mo + ms], d[po:po + ps])))
    its = [(n, i.crop((0, 0, i.size[0], 256))) for n, i in its]
    flow(its, 'dat_%s.png' % pre, 2060)
