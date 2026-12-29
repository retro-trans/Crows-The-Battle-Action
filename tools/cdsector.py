"""Mode 1 sector writer: recomputes EDC and P/Q ECC."""
import struct
_edc = []
for i in range(256):
    v = i
    for _ in range(8): v = v >> 1 ^ (0xD8018001 if v & 1 else 0)
    _edc.append(v)
_f = [0] * 256; _b = [0] * 256
for i in range(256):
    j = (i << 1) ^ (0x11D if i & 0x80 else 0); _f[i] = j; _b[i ^ j] = i
def edc(b):
    v = 0
    for c in b: v = v >> 8 ^ _edc[(v ^ c) & 255]
    return v
def _ecc(s, major, minor, mm, mi, dst):
    size = major * minor
    for m in range(major):
        i = (m >> 1) * mm + (m & 1); a = b = 0
        for _ in range(minor):
            t = s[12 + i]; i += mi
            if i >= size: i -= size
            a ^= t; b ^= t; a = _f[a]
        a = _b[_f[a] ^ b]; s[dst + m] = a; s[dst + m + major] = a ^ b
def seal(raw, user):
    """Return the 2352-byte sector `raw` carrying the 2048 bytes `user`."""
    s = bytearray(raw); assert s[15] == 1 and len(user) == 2048
    s[16:2064] = user; s[2064:2068] = struct.pack('<I', edc(s[:2064])); s[2068:2076] = bytes(8)
    _ecc(s, 86, 24, 2, 86, 2076); _ecc(s, 52, 43, 86, 88, 2248)
    return bytes(s)
