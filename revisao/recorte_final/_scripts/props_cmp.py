"""python props_cmp.py antes.pkl depois.pkl saida.png nomes  (props: antes em cima, depois embaixo, 3x)"""
import pickle, sys
import numpy as np
from PIL import Image, ImageDraw
A = pickle.load(open(sys.argv[1], 'rb'))['props']; B = pickle.load(open(sys.argv[2], 'rb'))['props']
names = sys.argv[4].split(',')
s = 3
def img(c, a):
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    im = np.where((((yy // 4 + xx // 4) % 2) == 0)[..., None], np.array([96, 96, 110]), np.array([70, 70, 84])).astype(np.uint8)
    im[a > 0] = np.asarray(c)[a > 0].clip(0, 255).astype(np.uint8)
    return Image.fromarray(im).resize((w * s, h * s), Image.NEAREST)
ims = [(n, img(*A[n]), img(*B[n])) for n in names]
W = sum(max(a.width, b.width) + 12 for _, a, b in ims) + 12
H = max(a.height for _, a, _ in ims) + max(b.height for _, _, b in ims) + 50
sh = Image.new('RGB', (W, H), (30, 30, 36)); d = ImageDraw.Draw(sh)
x = 12; h1 = max(a.height for _, a, _ in ims)
for n, a, b in ims:
    d.text((x, 2), n + ' (antes / depois)', fill=(230, 230, 230))
    sh.paste(a, (x, 16)); sh.paste(b, (x, 30 + h1))
    x += max(a.width, b.width) + 12
sh.save(sys.argv[3])
