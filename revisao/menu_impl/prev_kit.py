"""previa do painel do menu a partir dos .bin (gfx/menu_kit, menu_map) e dos icones dos poderes"""
import sys, os
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'oheroz-snes')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import menu_assets as M
kit = M.tiles_of(M.rb('menu_kit'), 4)
mp = np.frombuffer(open(os.path.join(ROOT, 'gfx', 'menu_map.bin'), 'rb').read(), '<u2')
pal = M.P4 + M.P5 + M.P6 + M.P7
img = np.zeros((224, 256, 3), np.uint8)
def put(e, r, c):
    t = kit[e & 1023]; p = ((e >> 10) & 7) - 4
    if e & 0x4000: t = t[:, ::-1]
    if e & 0x8000: t = t[::-1]
    for y in range(8):
        for x in range(8):
            if t[y, x]: img[r * 8 + y, c * 8 + x] = pal[p * 16 + t[y, x]]
for i, e in enumerate(mp): put(int(e), *divmod(i, 32))
Image.fromarray(img).resize((768, 672), Image.NEAREST).save('kit_prev.png')
o = np.frombuffer(open(os.path.join(ROOT, 'gfx', 'menu_obj.bin'), 'rb').read(), np.uint8)
t = M.tiles_of(o[1024:2048], 4)
mp_ = M.read_pal('obj_pal', 48)
im = np.zeros((16, 128, 3), np.uint8); im[:] = (40, 40, 60)
for k in range(8):
    for r in range(2):
        for c in range(2):
            tt = t[r * 16 + k * 2 + c]
            for y in range(8):
                for x in range(8):
                    if tt[y, x]: im[r * 8 + y, k * 16 + c * 8 + x] = mp_[tt[y, x]]
Image.fromarray(im).resize((1024, 128), Image.NEAREST).save('pw_prev.png')
