"""13: a fala 'A sombra saiu dele!' so no 1o chefe possuido. Joga do state, deixa o chefe com 1 de vida e conta as falas."""
import sys, os
from bot import *
from a1_aura import god
from run_stage import BossBot
OUT = 'shots/k13'
for st in sys.argv[1:]:
    e = Emu(); e.load_file(st)
    b = BossBot(e, print, OUT, every=0, tag='s')
    a0 = e.r16('cur_area'); n = 0; falas = []
    for i in range(20000):
        god(e)
        if e.r16('phase') == 3 and e.r16('et_hp') > 1:
            e.w16('et_bar', 1); e.w16('et_hp', 1)
        if e.r16('say_on') == 1:
            e.run(10); e.shot('%s/s_a%d_%05d.png' % (OUT, a0, e.frames)); falas.append((e.r16('phase'), e.r16('timer')))
            e.press(A, 3, 10); continue
        b.tick()
        if e.r16('cur_area') != a0: break
    print(st, 'area', a0, '-> falas (phase,timer):', falas)
