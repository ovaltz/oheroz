"""python prev.py <tools_dir> <saida.png> <modulo> <area_sfx> [cam_x,...]
Monta a tela como o SNES desenha: BG2 (fundo, parallax cam*9>>7) atras do BG1 (fase).
Sem cam_x: a fase inteira (telas de 256 lado a lado). Imprime tiles BG1+BG2."""
import os
import sys

import numpy as np
from PIL import Image

GAME = r'C:\Users\Valter Kobayashi\Downloads\oHeroz\oheroz-claude-code\oheroz-snes'
tools = os.path.abspath(sys.argv[1])
OUT = os.path.abspath(sys.argv[2])
sys.path.insert(0, tools)
os.chdir(GAME)
import build_snes as B  # noqa
os.chdir(GAME)
import importlib
mod = importlib.import_module(sys.argv[3])
sfx = sys.argv[4]
area = dict(mod.AREAS)[sfx] if hasattr(mod, 'AREAS') else mod


def render(idx, cpal, pals, bg=None):
    h, w = idx.shape
    im = np.zeros((h, w, 3), np.uint8) if bg is None else bg
    for ty in range(h // 8):
        for tx in range(w // 8):
            p = np.vstack([[0, 0, 0], np.array(pals[int(cpal[ty, tx]) - 1], float)])
            t = idx[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
            o = im[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
            o[t > 0] = p[t].astype(np.uint8)[t > 0]
    return im


lidx, lcpal, lpals, coll = area.build_level()
sidx, scpal, spals = area.build_sky()
lt, _ = B.dedupe_tiles(lidx, lcpal)
st, smap = B.dedupe_tiles(sidx, scpal)
print('%s %s: bg1 %d + bg2 %d = %d (limite 1248)' % (sys.argv[3], sfx, len(lt), len(st), len(lt) + len(st)))
pal_all = list(lpals) + list(spals)
lv = render(lidx, lcpal, pal_all, np.zeros(lidx.shape + (3,), np.uint8))
# BG2: 32x32 tiles; linhas alem de SKY_ROWS usam o tile 0
sk = render(sidx, scpal, pal_all, np.zeros(sidx.shape + (3,), np.uint8))
SR = sidx.shape[0] // 8
first = sk[0:8, 0:8]
full = np.zeros((256, 256, 3), np.uint8)
for ty in range(32):
    for tx in range(32):
        full[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8] = sk[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8] if ty < SR else first
lmask = lidx > 0
LW = lidx.shape[1]
cams = [int(c) for c in sys.argv[5].split(',')] if len(sys.argv) > 5 and sys.argv[5] else list(range(0, LW, 256))
shots = []
for cx in cams:
    cx = max(0, min(cx, LW - 256))
    b2 = (cx * 9) >> 7
    scr = np.zeros((224, 256, 3), np.uint8)
    cols = (np.arange(256) + b2) % 256
    scr[:] = full[0:224][:, cols]
    m = lmask[0:224, cx:cx + 256]
    scr[m] = lv[0:224, cx:cx + 256][m]
    shots.append(scr)
img = np.concatenate(shots, axis=1)
SC = int(os.environ.get("SC", "2"))
Image.fromarray(img).resize((img.shape[1] * SC, img.shape[0] * SC), Image.NEAREST).save(OUT)
