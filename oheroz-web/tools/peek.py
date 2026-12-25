"""Mostra as poses achadas em cada folha, numeradas: python peek.py saida.png folha [folha...]"""
import sys
from PIL import Image, ImageDraw
import cut as C
rows = []
for p in sys.argv[2:]:
    cs = C.comps(p)
    ims = [C.to_img(*C.grab(p, c), 170 / max(c[3] - c[1], c[2] - c[0])) for c in cs]
    W = 175 * max(1, len(ims)); r = Image.new('RGB', (W, 200), (70, 90, 110)); d = ImageDraw.Draw(r)
    d.text((2, 0), p + ' n=%d' % len(cs), fill=(255, 255, 0))
    for i, (im, c) in enumerate(zip(ims, cs)):
        r.paste(im, (i * 175, 28), im); d.text((i * 175 + 2, 12), '%d: %d,%d %dx%d' % (i, c[0], c[1], c[2] - c[0], c[3] - c[1]), fill=(255, 255, 255))
    rows.append(r)
o = Image.new('RGB', (max(r.width for r in rows), 200 * len(rows)))
for i, r in enumerate(rows): o.paste(r, (0, 200 * i))
o.save(sys.argv[1]); print(o.size)
