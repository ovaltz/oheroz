"""item 2: aranha nao pode 'teleportar' (reaparecer na outra ponta) depois de tomar golpe"""
from t15 import *
import pwgen
e = to_map(pwgen.code(0, 0x1F, 0, 0)); enter(e, 5); closebox(e, 120)
e.w16('px', (1792 - 60) << 4)
for i in range(300):
    e.step(RIGHT)
    if e.r16('cur_area') == 19: break
b = Bot(e, None, None, every=0)
sp = [1, 3, 5, 7]; last = {}; jumps = []; hits = 0
for t in range(6000):
    god(e)
    for i in sp: e.w16('e_hp+%d' % (2 * i), 3)     # nao morrem: apanham varias vezes
    # anda para os dois lados para pegar a aranha dos dois lados
    b.right = ((t // 300) % 3) != 2
    b.tick()
    for i in sp:
        x = e.r16('e_x+%d' % (2 * i), True); st = e.r16('e_state+%d' % (2 * i))
        if t > 30 and i in last and abs(x - last[i][0]) > 12 and st != 9:
            jumps.append((t, i, last[i][0], x, last[i][1], st)); shot(e, 'aranha_pulo_%s_%d' % (os.environ.get('TAG', 'depois'), len(jumps)))
        if st == 2 and last.get(i, (0, 0))[1] != 2: hits += 1
        last[i] = (x, st)
    if e.r16('cur_area') != 19: break
print(os.environ.get('TAG', 'depois'), 'golpes nas aranhas', hits, 'saltos de posicao >12px:', jumps[:10], len(jumps))
