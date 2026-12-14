"""item 3: Bluey Exe cavando (raiva): DIG, UNDER (montinho), BURST"""
from t15 import *
from run_stage import BossBot
from PIL import Image
e = to_arena(3)
b = BossBot(e, None, None, every=0)
crops = []; seen = 0
for i in range(12000):
    god(e)
    if e.r16('et_bar') == 2 and e.r16('et_hp') > 2: e.w16('et_hp', 2)
    if e.r16('et_bar') == 1 and e.r16('et_hp') < 10: e.w16('et_hp', 28)
    b.tick()
    st = e.r16('et_state')
    if st in (14, 15, 16, 17) and e.r16('say_on') != 1 and i % 6 == 0 and len(crops) < 24:
        x = e.r16('et_x', True) - e.r16('cam_x'); y = e.r16('et_y', True)
        x0 = max(0, min(256 - 96, x - 16)); y0 = max(0, min(224 - 96, y - 16))
        crops.append((e.image().crop((x0, y0, x0 + 96, y0 + 96)).resize((192, 192), Image.NEAREST), st))
        if len(crops) == 8: e.save_file('st15_bluey_cava.bin')
    if len(crops) >= 24: break
s = Image.new('RGB', (192 * 6, 192 * 4))
for k, (c, st) in enumerate(crops): s.paste(c, ((k % 6) * 192, (k // 6) * 192))
s.save(OUT + '/folha_bluey_cava%s.png' % os.environ.get('TAG','')); print([c[1] for c in crops])
