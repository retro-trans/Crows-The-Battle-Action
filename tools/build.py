"""Build the English disc. usage: build.py preview | build VERSION"""
import sys, json, hashlib; sys.argv, A = ['x', 'none'], sys.argv[1:]
sys.path.insert(0, 'tools')
from render_screens import *
import draw, lz, cdsector, disc
T = json.load(open('work/translation/en/ui.en.json', encoding='utf-8'))
CMP = dict(SPRDAT=(0x06074094, 0x0607432c, 83), SPR_EYE=(0x060758f4, 0x06075964, 14))
def make():
    files, shots = {}, []
    for f in ('BUILD', 'CHARSLCT'):
        d = bytearray(load(f + '.BIN')); it = {t[0]: t for t in bank(bytes(d))}
        if f == 'BUILD':
            back = dict(plate=draw.clean([it[i][6] for i in range(4, 34)], {9, 10, 11, 15}),
                        blue=draw.clean([it[i][6] for i in range(93, 98)], {15}, {7, 8, 9}), red=draw.clean([it[i][6] for i in (88, 89, 90)], {15}, {7, 8, 9}))
        for r in (r for r in T if r['id'].startswith(f + '/')):
            i = int(r['id'].split('/')[1]); _, a, w, h, bpp, p, px = it[i]; s = r['style']
            if s == 'plate': n, sz = draw.label(back['plate'], r, s)
            elif s == 'button': n, sz = draw.label(back['red' if i == 90 else 'blue'], r, s)
            elif s == 'prompt': n, sz = draw.message(px, r, 2, 6)
            elif s == 'message': n, sz = draw.message(px, r, 7, 6)
            elif s == 'icon': n, sz = draw.icon(px, r, p)
            else: n, sz = getattr(draw, s)(px, r)
            assert n.shape == px.shape
            raw = n.tobytes() if bpp == 8 else (n[:, ::2] << 4 | n[:, 1::2]).astype(np.uint8).tobytes()
            o = a + 6 + (512 if bpp == 8 else 32); d[o:o + len(raw)] = raw
            shots.append((r['id'], n, p, sz))
        files[f + '.BIN'] = bytes(d)
    for f, (t, l, n) in CMP.items():
        orig = load(f + '.CMP'); old = lz_dec(orig); d = bytearray(old); tex, p = vdp1(f + '.CMP', t, l, n)
        for r in (r for r in T if r['id'].startswith(f + '/')):
            i, w, h, o, px = tex[int(r['id'].split('/')[1])]
            v, sz = getattr(draw, r['style'])(px, r); d[o:o + w * h] = v.tobytes(); shots.append((r['id'], v, p, sz))
        c = lz.recompress(orig, old, d); assert lz_dec(c) == bytes(d)
        print(f, 'packed', len(orig), '->', len(c)); assert len(c) <= len(orig), 'packed file grew'
        files[f + '.CMP'] = c + bytes(len(orig) - len(c))   # same size: no directory change
    return files, shots
def write(ver, files):
    out = 'work/output'; os.makedirs(out, exist_ok=True); b = 'Crows - The Battle Action (English v%s)' % ver
    src = open(disc.TRACK1, 'rb').read(); img = bytearray(src)
    ents = {e['name']: e for e in disc.walk(open(disc.TRACK1, 'rb'))}
    for n, d in files.items():
        e = ents[n]; assert e['size'] == len(d)
        for k in range(0, len(d), 2048):
            s = (e['lba'] + k // 2048) * 2352; raw = src[s:s + 2352]; u = d[k:k + 2048]
            u += raw[16 + len(u):16 + 2048]           # keep the tail of the last sector
            if u != raw[16:2064]: img[s:s + 2352] = cdsector.seal(raw, u)
    open('%s/%s (Track 1).bin' % (out, b), 'wb').write(img)
    t2 = open(disc.TRACK2, 'rb').read(); open('%s/%s (Track 2).bin' % (out, b), 'wb').write(t2)
    cue = open(disc.BASE + '.cue').read().replace(disc.BASE, b); open('%s/%s.cue' % (out, b), 'w').write(cue)
    print('track 1 sha1', hashlib.sha1(img).hexdigest())
if __name__ == '__main__':
    files, shots = make()
    flow([('%s s%d' % (i, z), rgba(v, p)) for i, v, p, z in shots], 'en.png', 1300, 2)
    if A[0] == 'build': write(A[1], files)
