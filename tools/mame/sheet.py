"""Sheet of an unattended run, skipping black frames. usage: sheet.py ID OUT [FROM] [TO]"""
import sys, csv
from PIL import Image, ImageDraw
i, o = sys.argv[1:3]; a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; z = int(sys.argv[4]) if len(sys.argv) > 4 else 9999
I = []
for r in csv.reader(open(f'work/emulator/mame/auto_{i}.csv')):
    k = int(r[0])
    if not a <= k <= z: continue
    try: m = Image.open(f'work/emulator/mame/snap_{i}/saturnjp/{k:04d}.png').convert('RGB')
    except OSError: continue
    if max(e[1] for e in m.getextrema()) > 40: I.append((f'{k} f{r[1]} s{r[3]} {r[4][:8]}', m.resize((240, 168))))
c = 8; S = Image.new('RGB', (c * 242, max(1, -(-len(I) // c)) * 181)); D = ImageDraw.Draw(S)
for n, (t, m) in enumerate(I): S.paste(m, (n % c * 242, n // c * 181 + 12)); D.text((n % c * 242, n // c * 181), t, fill=(255, 255, 0))
S.save(o); print(len(I), S.size)
