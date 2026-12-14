"""item 6: '!' de fraqueza e tink em todos os chefes"""
from t15 import *
WEAK = {2: 5, 3: 1, 4: 4, 5: 2, 6: 3, 7: 0}
import sys
for st in [int(x) for x in sys.argv[1:]] or [2, 3, 4, 5, 6, 7]:
    e = to_arena(st)
    wear(e, WEAK[st]); e.run(30)
    ex = tk = 0; got = None
    for i in range(1500):
        god(e)
        if e.r16('say_on') == 1: e.press(A, 3, 10); continue
        if e.r16('et_hp') < 6: e.w16('et_hp', 30)
        bx = e.r16('et_x', True); p = e.r16('px', True) >> 4
        d = bx + 32 - (p + 16)
        e.step((RIGHT if d > 20 else LEFT if d < -20 else 0) | (Y if i % 6 < 2 else 0))
        o = oam(e, 57)
        if o[0]:
            k = e.r16('ic_k')
            if k == 0:
                ex += 1
                if ex % 40 == 1: print('   ! em', o[1], o[2], 'tile', o[3], 'chefe', bx - e.r16('cam_x'), e.r16('et_y', True))
                if ex in (3, 60, 150): shot(e, 'excl_chefe%d_ex_%d' % (st, ex))
            else:
                tk += 1
                if tk == 3: shot(e, 'excl_chefe%d_tink' % st)
    print('chefe', st, 'roupa', e.r16('outfit'), 'quadros com "!"', ex, 'com escudo/tink', tk)
