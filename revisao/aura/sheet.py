import sys, pickle, numpy as np
from PIL import Image
out = pickle.load(open(sys.argv[1], 'rb'))
names = ['IDLE0', 'AURA0', 'AURA1', 'AURA2', 'AURA3', 'AURA4', 'AURA5', 'DANCE', 'JAB', 'DASH']
H = 66
im = np.zeros((H * len(out), 50 * len(names), 3), np.uint8) + 40
for r, (k, (p, f)) in enumerate(out.items()):
    P = np.array([(255, 0, 255)] + [tuple(c) for c in p], np.uint8)
    for c, n in enumerate(names):
        a = f[n]
        rgb = P[a]; rgb[a == 0] = (40, 40, 40)
        im[r * H + H - a.shape[0]: r * H + H, c * 50: c * 50 + a.shape[1]] = rgb
        im[r * H + H - 1 - 46, c * 50:c * 50 + 48] = (255, 255, 0)   # linha dos 46 px
Image.fromarray(im).resize((im.shape[1] * 3, im.shape[0] * 3), Image.NEAREST).save(sys.argv[2])
