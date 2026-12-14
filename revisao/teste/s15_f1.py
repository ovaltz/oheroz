"""item 1: fase 1 (ET e oValtz): o que aparece embaixo dos pes"""
from t15 import *
from run_stage import BossBot
e = Emu(); boot_to_title(e); title_start_new(e)
b = BossBot(e, None, None, every=0)
n = 0; ph = None
for i in range(30000):
    god(e); b.tick()
    p = e.r16('phase')
    if p != ph: print('phase', p, e.frames); ph = p
    if p >= 2 and i % 25 == 0 and n < 40:
        shot(e, 'f1_%05d' % e.frames); n += 1
    if n >= 40: break
e.save_file('st15_f1_chefe.bin')
