from t15 import *
from run_stage import BossBot
from PIL import Image
e = Emu(); e.load_file('st15_f1_chefe.bin')
b = BossBot(e, None, None, every=0)
seen = {}; full = []
for i in range(9000):
    god(e)
    if e.r16('phase') == 3 and e.r16('et_hp') > 3: e.w16('et_hp', 3)
    b.tick()
    st = (e.r16('phase'), e.r16('et_state'), e.r16('et_f'))
    if st[0] == 8 and e.r16('say_on') != 1: e.save_file('st15_f1_valtz.bin')
    if st not in seen and e.r16('say_on') != 1:
        seen[st] = 1
        if len(full) < 30: full.append(e.image().copy()); print(len(full)-1, st, e.frames)
s = Image.new('RGB', (256 * 6, 224 * 5))
for k, im in enumerate(full): s.paste(im, ((k % 6) * 256, (k // 6) * 224))
s.save(OUT + '/folha_f1_estados.png')
e.save_file('st15_f1_fim.bin')
