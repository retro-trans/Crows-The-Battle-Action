"""Proportional (variable-width) text compositor for every graphic text style.

The game has no text renderer: all text is pre-drawn. Widths therefore come from the
font's own advances here, and every line is checked against its sprite's bounds.
"""
import numpy as np
from collections import Counter
from PIL import Image, ImageDraw, ImageFont
F = 'C:/Windows/Fonts/'
FONT = dict(narration='ARIALNB.TTF', title='arial.ttf', nameplate='impact.ttf', vertical='impact.ttf',
            plate='arialbd.ttf', button='arialbd.ttf', prompt='arialbd.ttf', message='arialbd.ttf')
def mask(text, font, size, aa=False, track=0.0):
    """Coverage array (0-255) cropped horizontally; row 0 is the ascender line."""
    f = ImageFont.truetype(F + font, size); w = int(f.getlength(text) + abs(track) * len(text)) + 12
    im = Image.new('L', (w, size * 2)); d = ImageDraw.Draw(im); d.fontmode = 'L' if aa else '1'
    x = 4.0
    for i, c in enumerate(text):
        d.text((round(x), 0), c, font=f, fill=255)
        x += f.getlength(text[i:i + 2]) - f.getlength(text[i + 1:i + 2]) + track
    a = np.array(im); c = np.where(a.max(0) > 60)[0]
    return a[:, c[0]:c[-1] + 1], f.getmetrics()[0]
def fit(text, font, sizes, width, aa=False, track=0.0):
    for s in sizes:
        m, asc = mask(text, font, s, aa, track)
        if m.shape[1] <= width: return m, asc, s
    raise ValueError('does not fit %d px: %r (%d)' % (width, text, m.shape[1]))
def grow(m, cells):
    o = np.zeros_like(m)
    for dy, dx in cells:
        o |= np.roll(np.roll(m, dy, 0), dx, 1)
    return o
RING = [(y, x) for y in (-1, 0, 1) for x in (-1, 0, 1)]
def place(shape, m, x, y):
    o = np.zeros(shape, m.dtype); h, w = shape
    ys, xs = np.where(m > 0)
    if len(ys) and (ys.min() + y < 0 or ys.max() + y >= h or xs.min() + x < 0 or xs.max() + x >= w):
        raise ValueError('text leaves its sprite: %s at %d,%d in %s' % (m.shape, x, y, shape))
    o[ys + y, xs + x] = m[ys, xs]; return o
def narration(px, rec):
    h, w = px.shape; o = np.zeros_like(px); t = rec['text'][0]
    al = rec['align']; room = w - 4 if al != 'justify' else 96
    m, asc, s = fit(t, FONT['narration'], (16,), room, True)
    if al == 'justify':
        tr = 0.0
        while mask(t, FONT['narration'], s, True, tr + .1)[0].shape[1] <= 96: tr += .1
        m, asc = mask(t, FONT['narration'], s, True, tr)
    x = 2 if al != 'right' else w - 2 - m.shape[1]
    a = place(px.shape, m, x, 18 - asc)
    sh = grow(a > 100, [(1, 1), (0, 1), (1, 0)]); o[sh] = 193
    o[a > 50] = 205; o[a > 110] = 206; o[a > 170] = 207
    return o, s
def dot(px, rec):
    o = np.zeros_like(px); x = rec['x']; o[17:20, x + 1:x + 4] = 193; o[16:19, x:x + 3] = 207; return o, 0
def title(px, rec):
    o = np.zeros_like(px); s = 0; L = rec['text']
    for i, t in enumerate(L):
        m, asc, s = fit(t, FONT['title'], (22, 21, 20, 19, 18), px.shape[1] - 4)
        a = place(px.shape, grow(m, [(0, 0), (0, 1)]) if 0 else m, 1, 24 * i + 20 - asc) > 0
        a |= np.roll(a, 1, 1); o[grow(a, [(1, 1), (1, 2), (0, 2)]) & (o == 0)] = 194; o[a] = 193
    return o, s
def outlined(shape, lines, font, sizes, white, black, grey, gap=1):
    h, w = shape; o = np.zeros(shape, np.uint8); H = h // len(lines); s0 = 0
    for i, t in enumerate(lines):
        for s in sizes:
            m, asc = mask(t, font, s); r = np.where(m.max(1) > 0)[0]; m = m[r[0]:r[-1] + 1]
            if m.shape[1] <= w - 2 and m.shape[0] <= H - 2: break
        else: raise ValueError('name does not fit ' + t)
        a = place(shape, m, (w - m.shape[1]) // 2, H * i + (H - m.shape[0]) // 2) > 0
        o[grow(a, RING)] = white; o[a] = black; s0 = s
    return o, s0
def nameplate(px, rec):
    o = px.copy(); t, s = outlined((28, 64), rec['text'], FONT['nameplate'], range(24, 8, -1), 15, 1, 3)
    o[64:] = 0; o[65:93] = t; return o, s
def vertical(px, rec):
    t, s = outlined((32, 88), rec['text'], FONT['vertical'], range(26, 8, -1), 15, 1, 3)
    return np.rot90(t, -1).copy(), s
def clean(stack, text, shade=()):
    """Blank backing shared by several plates: the most common non-text index per pixel."""
    a = np.stack(stack); o = np.zeros(a.shape[1:], np.uint8)
    H, W = o.shape
    for y, x in np.ndindex(o.shape):
        # inside the bevel and between the rivets, the lettering's own shading goes too
        bad = text | set(shade) if 2 <= y < H - 2 and 12 <= x < W - 12 else text
        c = Counter(v for v in a[:, y, x].tolist() if v not in bad)
        if c: o[y, x] = c.most_common(1)[0][0]
        else: o[y, x] = o[y, x - 5 if x > 16 else x - 1]
    return o
def label(back, rec, kind):
    o = back.copy(); h, w = o.shape; t = rec['text'][0]
    room = w - (8 if kind == 'plate' else 20)
    try: m, asc, s = fit(t, FONT[kind], (13, 12), room, track=1)
    except ValueError: m, asc, s = fit(t, FONT[kind], (13, 12, 11), room)
    r = np.where(m.max(1) > 0)[0]; m = m[r[0]:r[-1] + 1]
    a = place(o.shape, m, (w - m.shape[1]) // 2, (h - m.shape[0]) // 2) > 0
    if kind == 'plate': o[grow(a, [(1, 1), (1, 0), (0, 1), (1, 2), (-1, 0), (0, -1)])] = 9; o[a] = 11
    else: o[a] = 15
    return o, s
def message(px, rec, edge, fill):
    o = np.zeros_like(px); s = 0
    for i, t in enumerate(rec['text']):
        m, asc, s = fit(t, FONT['message'], (14, 13, 12), px.shape[1] - 4)
        a = place(px.shape, m, 1 + (rec['style'] == 'prompt') * 2, 16 * i + 12 - asc) > 0
        o[grow(a, RING + [(1, 2), (0, 2)]) & (o == 0)] = edge; o[a] = fill
    return o, s
SP = ["01110111", "10000101", "01100111", "00010100", "11100100"]
def icon(px, rec, p):
    """Replace the small white 'extra-large' kanji inside rec['box'] with SP."""
    x0, y0, x1, y1 = rec['box']; o = px.copy(); c = np.frombuffer(p, '>u2').astype(int)
    lum = np.stack([c & 31, c >> 5 & 31, c >> 10 & 31]).min(0)
    b = o[y0:y1, x0:x1]; back = Counter(b[lum[b] < 20].tolist()).most_common(1)[0][0]
    # the kanji is the light ink; the pink card around it is the commonest darker index
    ink = Counter(b[lum[b] >= 20].tolist()).most_common(1)[0][0]
    b[lum[b] >= 20] = back
    g = np.array([[int(v) for v in r[:4] + '0' + r[4:]] for r in SP]).repeat(2, 0)[:9]
    y, x = (y1 - y0 - 9) // 2, (x1 - x0 - 9) // 2; b[y:y + 9, x:x + 9][g > 0] = ink
    return o, 0
