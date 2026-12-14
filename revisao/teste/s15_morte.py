"""extra: chefe caido (Shin, T-Rex) antes e depois da caixa 'Voce venceu'"""
from t15 import *
from run_stage import BossBot
from PIL import Image
import sys
for st in [int(x) for x in sys.argv[1:]]:
    e = to_arena(st); b = BossBot(e, None, None, every=0)
    for i in range(6000):
        god(e)
        if e.r16('phase') == 3 and e.r16('et_hp') > 1: e.w16('et_hp', 1); e.w16('et_bar', 1)
        if e.r16('phase') == 14: break
        b.tick()
    ims = []
    for t in range(140):
        if e.r16('say_on') == 1:
            ims.append(e.image().copy()); e.run(10); e.press(A, 3, 4); continue
        e.step(0)
        if t % 12 == 0: ims.append(e.image().copy())
    ims.append(e.image().copy())
    s = Image.new('RGB', (256 * 5, 224 * ((len(ims) + 4) // 5)))
    for k, im in enumerate(ims): s.paste(im, ((k % 5) * 256, (k // 5) * 224))
    s.save(OUT + '/morte_chefe%d%s.png' % (st, os.environ.get('TAG', '')))
    print(st, e.state('phase', 'et_state', 'et_f', 'et_cur', 'et_want'))
