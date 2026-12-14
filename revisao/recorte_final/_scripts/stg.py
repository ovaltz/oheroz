"""python stg.py <tools_dir> <saida.pkl> stageN [areas,...] -> tiles BG1/BG2 por area, imagem RGB do BG1 e props."""
import os
import pickle
import sys

import numpy as np

GAME = r'C:\Users\Valter Kobayashi\Downloads\oHeroz\oheroz-claude-code\oheroz-snes'
tools = os.path.abspath(sys.argv[1])
OUT = os.path.abspath(sys.argv[2])
sys.path.insert(0, tools)
os.chdir(GAME)
import build_snes as B  # noqa
os.chdir(GAME)
import importlib
mod = importlib.import_module(sys.argv[3])
want = sys.argv[4].split(',') if len(sys.argv) > 4 and sys.argv[4] else None


def render(idx, cpal, pals):
    h, w = idx.shape
    im = np.zeros((h, w, 3), np.uint8)
    im[:] = (60, 60, 72)
    for ty in range(h // 8):
        for tx in range(w // 8):
            p = np.vstack([[0, 0, 0], np.array(pals[int(cpal[ty, tx]) - 1], float)])
            t = idx[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
            blk = p[t].astype(np.uint8)
            o = im[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
            o[t > 0] = blk[t > 0]
    return im


res = {'areas': {}, 'props': {}}
for sfx, area in mod.AREAS:
    if want and sfx not in want:
        continue
    lidx, lcpal, lpals, coll = area.build_level()
    lt, _ = B.dedupe_tiles(lidx, lcpal)
    sidx, scpal, spals = area.build_sky()
    st, _ = B.dedupe_tiles(sidx, scpal)
    res['areas'][sfx] = dict(bg1=len(lt), bg2=len(st), img=render(lidx, lcpal, lpals))
    print('%s: bg1 %d + bg2 %d = %d (limite 1248)' % (sfx, len(lt), len(st), len(lt) + len(st)), flush=True)
if hasattr(mod, 'PROPS') and hasattr(mod, 'prop_img'):
    for n in mod.PROPS:
        try:
            c, a = mod.prop_img(n)
            res['props'][n] = (np.asarray(c), np.asarray(a))
        except Exception as e:  # noqa
            print('prop', n, e)
pickle.dump(res, open(OUT, 'wb'))
