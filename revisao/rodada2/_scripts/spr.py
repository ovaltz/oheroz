"""python spr.py <tools> <saida.png> modulo funcao [nomes]"""
import os, sys
import numpy as np
from PIL import Image
OUT = os.path.abspath(sys.argv[2])
GAME = r'C:\Users\Valter Kobayashi\Downloads\oHeroz\oheroz-claude-code\oheroz-snes'
sys.path.insert(0, os.path.abspath(sys.argv[1])); os.chdir(GAME)
import importlib
mod = importlib.import_module(sys.argv[3])
pal, fr = getattr(mod, sys.argv[4])()
names = sys.argv[5].split(',') if len(sys.argv) > 5 else list(fr)
P = np.vstack([[255, 0, 255], np.array(pal, float)])
ims = []
for n in names:
    f = fr[n]
    im = P[f].astype(np.uint8)
    im[f == 0] = (90, 90, 110)
    pad = np.full((68, f.shape[1] + 4, 3), 30, np.uint8)
    pad[2:2 + f.shape[0], 2:2 + f.shape[1]] = im
    ims.append(pad)
img = np.concatenate(ims, axis=1)
Image.fromarray(img).resize((img.shape[1] * 3, img.shape[0] * 3), Image.NEAREST).save(OUT)
print(names)
