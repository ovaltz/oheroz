from t15 import *
import numpy as np
from PIL import Image
import sys
sys.path.insert(0, 'C:/dev/oheroz/tools')
def dec(b):
    t = np.zeros((8, 8), np.uint8)
    for y in range(8):
        for p in range(4):
            v = b[(p >> 1) * 16 + y * 2 + (p & 1)]
            for x in range(8):
                if v & (0x80 >> x): t[y, x] |= 1 << p
    return t
def frame_img(data, w_t, h_t, stride_t):
    a = np.zeros((h_t * 8, w_t * 8), np.uint8)
    for r in range(h_t):
        for c in range(w_t):
            o = (r * stride_t + c) * 32
            a[r*8:r*8+8, c*8:c*8+8] = dec(data[o:o+32])
    return a
e = Emu(); e.load_file('st15_f1_valtz.bin')
L = e.lib; L.retro_get_memory_data.restype = C.c_void_p
v = C.string_at(L.retro_get_memory_data(3), 65536)
obj2 = v[0x2000:0x4000]
print('vz_cur', e.r16('vz_cur'), 'et_cur', e.r16('et_cur'))
vz = frame_img(obj2[8*32:], 8, 8, 16)
rom = open('C:/dev/oheroz/gfx/valtz.bin', 'rb').read()
f = e.r16('vz_cur'); fr = frame_img(rom[f*2048:], 8, 8, 8)
im = np.hstack([vz, np.zeros((64, 4), np.uint8), fr]) * 16
Image.fromarray(im).resize((im.shape[1]*4, 256), Image.NEAREST).save(OUT + '/vram_valtz.png')
print('igual a ROM:', (vz == fr).all(), 'linhas diferentes:', sorted(set(np.where(vz != fr)[0] // 8)))
et = frame_img(obj2, 8, 6, 16)
rom = open('C:/dev/oheroz/gfx/et.bin', 'rb').read(); f = e.r16('et_cur')
fr = frame_img(rom[f*1536:], 8, 6, 8)
print('ET igual a ROM:', (et == fr).all())
im = np.hstack([et, np.zeros((48, 4), np.uint8), fr]) * 16
Image.fromarray(im).resize((im.shape[1]*4, 192), Image.NEAREST).save(OUT + '/vram_et.png')
