from t15 import *
import pwgen
e = to_map(pwgen.code(0, 0x1F, 0, 0)); enter(e, 5); closebox(e, 120)
e.w16('px', (1792 - 60) << 4)
for i in range(300):
    e.step(RIGHT)
    if e.r16('cur_area') == 19: break
e.run(60)
e.w16('px', 560 << 4); e.run(40)
i = 1; e.w16('e_x+2', 470); e.w16('e_state+2', 2); e.w16('e_timer+2', 30); e.w16('e_kb+2', 10); e.w16('e_dir+2', 1)
xs = []
for t in range(20): god(e); e.step(0); xs.append(e.r16('e_x+2', True))
print(os.environ.get('TAG','depois'), 'aranha acertada em x=470 (ronda 520-620), empurrada para a esquerda:', xs)
