from t15 import *
from run_stage import BossBot
from PIL import Image
e = Emu(); e.load_file('st15_f1_chefe.bin')
b = BossBot(e, None, None, every=0)
crops = []
for i in range(3000):
    god(e); b.tick()
    if e.r16('phase') != 3: continue
    if i % 30 == 0 and len(crops) < 24:
        x = e.r16('et_x', True) - e.r16('cam_x'); y = e.r16('et_y', True)
        im = e.image(); c = im.crop((max(0, x - 16), max(0, y - 8), max(0, x - 16) + 80, max(0, y - 8) + 80)).resize((240, 240), Image.NEAREST)
        crops.append((c, e.r16('et_state'), e.r16('et_f')))
s = Image.new('RGB', (240 * 6, 240 * 4))
for k, (c, st, f) in enumerate(crops): s.paste(c, ((k % 6) * 240, (k // 6) * 240)); print(k, 'state', st, 'f', f)
s.save(OUT + '/folha_f1_pes.png')
