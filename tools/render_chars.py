"""Render the textures of *_C.BIN sprite sets. usage: render_chars.py NAME..."""
import sys; sys.argv, args = [sys.argv[0], 'none'], sys.argv[1:]
sys.path.insert(0, 'tools')
from render_screens import *
def cset(d):
    px, ps, po, nc, t1, n1, t2, n2 = struct.unpack_from('>8I', d, 0)
    return px, ps, po, nc, t1, n1, t2, n2
if __name__ == '__main__':
    for n in args:
        d = load(n + '.BIN'); px, ps, po, nc, t1, n1, t2, n2 = cset(d)
        tex = [struct.unpack_from('>3H', d, t1 + 6 * i) for i in range(n1)]
        rec = [d[t2 + 10 * i:t2 + 10 * i + 10].hex(' ', 2) for i in range(3)]
        tot = sum(a * b for a, b, c in tex)
        print(n, [hex(v) for v in (px, ps, po, nc, t1, n1, t2, n2)], len(d), 'pixels', hex(tot), 'modes', {c for a, b, c in tex}, rec)
        o = px; p = d[po:po + 2 * nc]; its = []
        for i, (a, b, c) in enumerate(tex):
            raw = np.frombuffer(d, np.uint8, a * b // 2, o); o += a * b // 2
            v = np.stack([raw >> 4, raw & 15], 1).reshape(b, a)
            q = p[:32].ljust(32, b'\0'); its.append((i, rgba(v, q)))
        flow(its, n + '.png', 1000)
