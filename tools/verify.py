"""Verify a built disc against the original. usage: verify.py VERSION"""
import sys; V = sys.argv[1]; sys.argv = ['x', 'none']; sys.path.insert(0, 'tools')
from render_screens import *
import build, cdsector, disc, random
src = open(disc.TRACK1, 'rb').read(); out = open('work/output/Crows - The Battle Action (English v%s) (Track 1).bin' % V, 'rb').read()
assert len(src) == len(out)
random.seed(1); S = random.sample(range(len(src) // 2352), 300)
m1 = [s for s in S if src[s * 2352 + 15] == 1]
print('sealer reproduces original sectors:', all(cdsector.seal(src[s*2352:s*2352+2352], src[s*2352+16:s*2352+2064]) == src[s*2352:s*2352+2352] for s in m1), len(m1))
a, b = np.frombuffer(src, np.uint8).reshape(-1, 2352), np.frombuffer(out, np.uint8).reshape(-1, 2352)
ch = np.where((a != b).any(1))[0]; ents = [e for e in disc.walk(open(disc.TRACK1, 'rb'))]
own = {}
for s in ch: own.setdefault(next((e['name'] for e in ents if e['lba'] <= s < e['lba'] + (e['size'] + 2047) // 2048), 'OUTSIDE'), []).append(int(s))
print('changed sectors', len(ch), {k: len(v) for k, v in own.items()}); assert 'OUTSIDE' not in own
for s in ch: r = out[s*2352:s*2352+2352]; assert cdsector.seal(r, r[16:2064]) == r and r[:16] == src[s*2352:s*2352+16]
print('headers, EDC and ECC valid on every changed sector')
files, _ = build.make(); f = open('work/output/Crows - The Battle Action (English v%s) (Track 1).bin' % V, 'rb')
for n, d in files.items():
    e = next(e for e in ents if e['name'] == n); g = disc.read_sectors(f, e['lba'], (e['size'] + 2047) // 2048)[:e['size']]
    assert g == d; o = load(n)
    if n.endswith('.CMP'): g, o = lz_dec(g), lz_dec(o); assert len(g) == len(o)
    edits = [r for r in build.T if r['id'].split('/')[0] == n.split('.')[0]]; k = {int(r['id'].split('/')[1]) for r in edits}
    if n.endswith('.CMP'):
        t = build.CMP[n[:-4]]; spans = [(o_, o_ + w * h) for i, w, h, o_, _ in vdp1(n, *t)[0] if i in k]
    else: spans = [(t[1] + 6 + 2 * (256 if t[4] == 8 else 16), t[1] + 6 + 2 * (256 if t[4] == 8 else 16) + t[2] * t[3] * t[4] // 8) for t in bank(o) if t[0] in k]
    x = np.where(np.frombuffer(g, np.uint8) != np.frombuffer(o, np.uint8))[0]; ok = np.zeros(len(o), bool)
    for p, q in spans: ok[p:q] = True
    changed = sum((x >= p).any() and ((x >= p) & (x < q)).any() for p, q in spans)
    print(n, 'records', len(k), 'changed', int(changed), 'bytes outside records', int((~ok[x]).sum())); assert ok[x].all() and changed == len(k)
print('VERIFIED')
