import os, sys
import numpy as np
GAME = r'C:\Users\Valter Kobayashi\Downloads\oHeroz\oheroz-claude-code\oheroz-snes'
sys.path.insert(0, os.path.abspath(sys.argv[1])); os.chdir(GAME)
import importlib
for m in sys.argv[2].split(','):
    mod = importlib.import_module(m)
    print('==', m)
    for n in mod.PROPS:
        try:
            c, a = mod.prop_img(n)[:2]
        except Exception as e:
            print(' ', n, 'ERR', e); continue
        a = np.asarray(a) > 0
        h, w = a.shape
        cnt = a.sum(axis=1)
        nz = np.nonzero(cnt)[0]
        last = nz.max() if len(nz) else -1
        tail = ' '.join(str(int(v)) for v in cnt[-8:])
        print('  %-14s %3dx%3d vazio_embaixo=%d  ult8=[%s] max=%d' % (n, w, h, h - 1 - last, tail, cnt.max()))
