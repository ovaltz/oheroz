from bot import *
from a1_aura import oam, god
from run_stage import BossBot
OUT='shots/k13'
e = Emu(); e.load_file('st_k13e_boss.bin')
b = BossBot(e, None, OUT, every=0, tag='c'); n = 0
for i in range(3000):
    god(e)
    if i in (60, 400, 800) and e.r16('outfit') != 5 and e.r16('say_on') != 1: e.press(L, 3, 40)
    b.tick()
    if oam(e, 57)[0] and e.r16('ic_k') == 0 and n < 6:
        e.shot('%s/x_excl_%05d.png' % (OUT, e.frames)); n += 1
        print(e.frames, 'hitstop', e.r16('hitstop'), 'fb_flash', e.r16('fb_flash'))
    if n >= 6 or e.r16('phase') != 3: break
