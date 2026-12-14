import os, sys
import numpy as np
from PIL import Image
GAME = r'C:\Users\Valter Kobayashi\Downloads\oHeroz\oheroz-claude-code\oheroz-snes'
sys.path.insert(0, os.path.abspath(sys.argv[1])); os.chdir(GAME)
import build_snes as B
os.chdir(GAME)
import stage2 as M
lidx, lcpal, lpals, _ = M.AREA_A.build_level()
lt, lmap = B.dedupe_tiles(lidx, lcpal)
rm = M.room_fill(lmap, lt, lpals) if hasattr(M, 'room_fill') else lmap
img = np.zeros((224, 256, 3), np.uint8)
for i, c in enumerate(M.ROOM_COLS):
    for r in range(28):
        w = int(rm[r, c]); t = lt[w & 0x3FF]
        if w & 0x4000: t = t[:, ::-1]
        if w & 0x8000: t = t[::-1]
        p = np.vstack([[0, 0, 0], np.array(lpals[((w >> 10) & 7) - 1], float)]) if (w >> 10) & 7 else np.zeros((16, 3))
        img[r*8:r*8+8, i*8:i*8+8] = p[t].astype(np.uint8)
print('tiles', len(lt))
Image.fromarray(img).resize((512, 448), Image.NEAREST).save(sys.argv[2])
