"""Contact sheet of MAME snapshots. usage: contact.py DIR OUT [COLUMNS]"""
import sys, glob, os
from PIL import Image, ImageDraw
d, o = sys.argv[1:3]; c = int(sys.argv[3]) if len(sys.argv) > 3 else 4
F = sorted(glob.glob(d + '/**/*.png', recursive=True)); I = [Image.open(f).convert('RGB').resize((320, 224)) if Image.open(f).size[0] > 400 else Image.open(f).convert('RGB') for f in F]
w = max(i.size[0] for i in I) + 4; h = max(i.size[1] for i in I) + 14
S = Image.new('RGB', (w * c, h * ((len(I) + c - 1) // c)), (60, 0, 60)); D = ImageDraw.Draw(S)
for k, i in enumerate(I): S.paste(i, (k % c * w, k // c * h + 12)); D.text((k % c * w, k // c * h), os.path.basename(F[k]), fill=(255, 255, 0))
S.save(o); print(len(I), Image.open(F[0]).size, S.size)
