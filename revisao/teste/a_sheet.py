"""folha de prints ampliados: python a_sheet.py saida.png x0 y0 x1 y1 escala arq1 arq2 ... ('|' quebra a linha)"""
import sys
from PIL import Image, ImageDraw
out, x0, y0, x1, y1, sc = sys.argv[1], *map(int, sys.argv[2:7])
rows, cur = [], []
for a in sys.argv[7:]:
    if a == '|':
        rows.append(cur); cur = []
    else:
        cur.append(a)
if cur:
    rows.append(cur)
w, h = (x1 - x0) * sc, (y1 - y0) * sc
n = max(len(r) for r in rows)
im = Image.new('RGB', (n * (w + 4), len(rows) * (h + 16)), (20, 20, 28))
d = ImageDraw.Draw(im)
for j, r in enumerate(rows):
    for i, f in enumerate(r):
        c = Image.open(f).convert('RGB').crop((x0, y0, x1, y1)).resize((w, h), Image.NEAREST)
        im.paste(c, (i * (w + 4), j * (h + 16) + 14))
        d.text((i * (w + 4) + 2, j * (h + 16) + 1), f.split('/')[-1][:-4][-22:], fill=(230, 230, 230))
im.save(out)
