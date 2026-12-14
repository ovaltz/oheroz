import sys, os, pickle
sys.argv=['x']
sys.path.insert(0, 'C:/dev/oheroz/tools')
os.chdir('C:/dev/oheroz')
import numpy as np
import build_snes as BS
OF = BS.OF; F8 = BS.F8
out = {}
dpal, dfr = BS.build_dante(); out['normal'] = (dpal, dfr)
order = BS.DANTE_ORDER
epal, _ = BS.build_energy()
p, f, _ = OF.build_trainer(order); out['treinador'] = (p, f)
p, f, *_ = OF.build_pirate(order); out['pirata'] = (p, f)
p, f, *_ = OF.build_megaman(order, epal); out['megaman'] = (p, f)
p, f, *_ = OF.build_dragonball(order, epal); out['dragonball'] = (p, f)
p, f = OF.build_ssj(order); out['loiro'] = (p, f)
p, f, *_ = OF.build_chapolin(order); out['chapolin'] = (p, f)
for k in ('mae', 'pai'):
    p, f, *_ = F8.build_parent(k, order); out[k] = (p, f)
tag = sys.argv[1] if len(sys.argv) > 1 else 'antes'
pickle.dump(out, open(os.environ.get('MOUT', 'C:/dev/oheroz/build/measure.pkl'), 'wb'))
def hw(a):
    ys = np.nonzero((a > 0).any(axis=1))[0]; xs = np.nonzero((a > 0).any(axis=0))[0]
    return (ys[-1] - ys[0] + 1, xs[-1] - xs[0] + 1) if len(ys) else (0, 0)
for k, (p, f) in out.items():
    print(k, ' '.join('%s=%dx%d' % ((n,) + hw(f[n])) for n in ('IDLE0', 'AURA0', 'AURA1', 'AURA2', 'DANCE', 'JAB', 'DASH') if n in f))
