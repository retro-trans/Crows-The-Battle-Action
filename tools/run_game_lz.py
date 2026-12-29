"""Run the game's own SH-2 LZSS routine (060366f4) on original and built .CMP files.
Interprets just the opcodes that routine uses; any other opcode raises. usage: run_game_lz.py VERSION FILE"""
import sys, struct; V, N = sys.argv[1:]; sys.path.insert(0, 'tools')
import disc, gfx
EXE = gfx.load('0SL.BIN'); B = 0x06004000; M = 0xffffffff
sx = lambda v, n: (v & (1 << n) - 1) - ((v & 1 << n - 1) << 1)
def run(packed):
    n, = struct.unpack_from('<I', packed); hi = bytearray(0x100000); hi[0x4000:0x4000 + len(EXE)] = EXE; lo = bytearray(0x100000); lo[:len(packed)] = packed
    def mem(a):
        a &= 0x07ffffff
        if 0x200000 <= a < 0x300000: return lo, a - 0x200000
        assert 0x06000000 <= a < 0x06100000, hex(a); return hi, a - 0x06000000
    def rd(a, s): m, o = mem(a); return int.from_bytes(m[o:o + s], 'big')
    def wr(a, s, v): m, o = mem(a); m[o:o + s] = (v & (1 << 8 * s) - 1).to_bytes(s, 'big')
    R = [0] * 16; R[4], R[5], R[6], R[15] = 0x200004, 0x260000, n, 0x060ff000; pc = 0x060366f4; T = 0; PR = 1
    code = struct.unpack('>124H', EXE[pc - B:pc - B + 248]); steps = 0
    def ex(w, pc):
        nonlocal T
        h, a, b, l = w >> 12, w >> 8 & 15, w >> 4 & 15, w & 15
        if h == 2 and l == 6: R[a] -= 4; wr(R[a], 4, R[b])
        elif h == 6:
            if l == 3: R[a] = R[b]
            elif l == 6: R[a] = rd(R[b], 4); R[b] += 4
            elif l == 12: R[a] = R[b] & 255
            else: raise NotImplementedError(hex(w))
        elif h == 14: R[a] = sx(w, 8) & M
        elif h == 7: R[a] = R[a] + sx(w, 8) & M
        elif h == 9: R[a] = sx(rd(pc + 4 + (w & 255) * 2, 2), 16) & M
        elif h == 13: R[a] = rd((pc & ~3) + 4 + (w & 255) * 4, 4)
        elif h == 0 and l == 4: wr(R[0] + R[a], 1, R[b])
        elif h == 0 and l == 12: R[a] = sx(rd(R[0] + R[b], 1), 8) & M
        elif h == 3 and l == 7: T = sx(R[a], 32) > sx(R[b], 32)
        elif h == 3 and l == 2: T = R[a] >= R[b]
        elif h == 3 and l == 12: R[a] = R[a] + R[b] & M
        elif h == 2 and l == 9: R[a] &= R[b]
        elif h == 2 and l == 11: R[a] |= R[b]
        elif h == 2 and l == 8: T = not R[a] & R[b]
        elif w & 0xf0ff == 0x4008: R[a] = R[a] << 2 & M
        elif w & 0xf0ff == 0x4001: T = R[a] & 1; R[a] >>= 1
        elif w != 9: raise NotImplementedError(hex(w))
    while True:
        w = code[(pc - 0x060366f4) >> 1]; steps += 1; t = w >> 8
        if w == 0x000b: ex(code[(pc + 2 - 0x060366f4) >> 1], pc + 2); return bytes(lo[0x60000:0x60000 + R[0]]), steps
        if t in (0x8b, 0x8d, 0x8f):
            go = (T if t == 0x8d else not T); d = pc + 4 + sx(w, 8) * 2
            if t != 0x8b: ex(code[(pc + 2 - 0x060366f4) >> 1], pc + 2); pc = d if go else pc + 4
            else: pc = d if go else pc + 2
        elif w >> 12 == 10: d = pc + 4 + sx(w, 12) * 2; ex(code[(pc + 2 - 0x060366f4) >> 1], pc + 2); pc = d
        else: ex(w, pc); pc += 2
f = open('work/output/Crows - The Battle Action (English v%s) (Track 1).bin' % V, 'rb'); e = next(e for e in disc.walk(f) if e['name'] == N)
for tag, d in (('original', gfx.load(N)), ('built', disc.read_sectors(f, e['lba'], (e['size'] + 2047) // 2048)[:e['size']])):
    o, s = run(d); assert o == gfx.lz_dec(d); print(N, tag, 'game routine output', len(o), 'bytes matches codec;', s, 'instructions', flush=True)
