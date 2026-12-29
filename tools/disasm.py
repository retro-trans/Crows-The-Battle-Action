"""SH-2 disassembly of 0SL.BIN with literal-pool values. usage: disasm.py START LEN (hex)"""
import sys, struct, os
sys.stdout.reconfigure(encoding="utf-8")
from capstone import Cs, CS_ARCH_SH, CS_MODE_SH2, CS_MODE_BIG_ENDIAN
BASE = 0x06004000
d = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work/source/disc/0SL.BIN'), 'rb').read()
md = Cs(CS_ARCH_SH, CS_MODE_SH2 | CS_MODE_BIG_ENDIAN)
a = int(sys.argv[1], 16); e = a + int(sys.argv[2], 16)
while a < e:
    w, = struct.unpack_from('>H', d, a - BASE); x = ''
    if w >> 12 == 13:
        t = (a & ~3) + 4 + (w & 255) * 4; v, = struct.unpack_from('>I', d, t - BASE); x = '=%08x' % v
        q = v - BASE
        if 0 <= q < len(d) - 12 and all(32 <= c < 127 for c in d[q:q + 5]): x += ' "%s"' % d[q:q + 14].split(b'\0')[0].decode('latin1')
    if w >> 12 == 9:
        t = a + 4 + (w & 255) * 2; x = '=%04x' % struct.unpack_from('>H', d, t - BASE)
    i = next(md.disasm(d[a - BASE:a - BASE + 2], a), None)
    print('%08x %04x %s %s' % (a, w, (i.mnemonic + ' ' + i.op_str) if i else '.word', x)); a += 2
