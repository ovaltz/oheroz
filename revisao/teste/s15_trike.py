"""item 4: no triciclo so atira com o poder do 67 (bau da Escola)"""
from t15 import *
import pwgen
for abil in (0x1E, 0x1F):
    e = to_map(pwgen.code(0, abil, 0, 0)); enter(e, 3); closebox(e, 120)
    e.w16('px', (1792 - 60) << 4)
    for i in range(300):
        e.step(RIGHT)
        if e.r16('cur_area') == 15: break
    closebox(e, 200)
    shots = 0
    for i in range(300):
        god(e)
        if e.r16('say_on') == 1: e.press(A, 3, 10); continue
        e.step(Y if i % 10 < 2 else 0)
        if e.r16('pj_v'): shots += 1
        if i == 150: shot(e, 'triciclo_abil%02X' % abil)
    print('abil %02X aura_unlocked %d area %d: quadros com tiro %d' % (abil, e.r16('aura_unlocked'), e.r16('cur_area'), shots))
