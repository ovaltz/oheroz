"""item 7: porta-retrato visto ANTES do Sahur -> Sahur -> macarrao -> creditos -> casa -> sequestro + mensagem direto (fin_unl 1).
Sem ver: creditos -> casa -> mapa (fin_unl 0)."""
from t15 import *
from run_stage import BossBot
import pwgen, sys
mode = sys.argv[1]   # 'viu' ou 'nao'
e = to_map(pwgen.code(0x3B, 0x1F, 0x3F, 0x1F)); enter(e, 2); closebox(e, 120)
e.w16('px', (1792 - 60) << 4)
for i in range(300):
    e.step(RIGHT)
    if e.r16('cur_area') == 23: break
closebox(e, 100)
if mode == 'viu':
    e.w16('px', (1180 + 40 - 16) << 4); e.run(30); e.press(UP, 2, 60)
    print('sala', e.r16('cur_area'))
    for i in range(600):
        if e.r16('say_on') == 1: e.run(8); e.press(A, 3, 10); continue
        e.step(RIGHT)
        if e.r16('ph_seen'): break
    print('ph_seen', e.r16('ph_seen')); shot(e, 'fluxo_retrato_visto')
    for i in range(400):
        if e.r16('say_on') == 1: e.press(A, 3, 10); continue
        e.step(LEFT)
        if e.r16('cur_area') == 23: break
    print('voltou', e.r16('cur_area'))
e.w16('px', (1792 - 60) << 4)
for i in range(300):
    e.step(RIGHT)
    if e.r16('cur_area') == 24: break
b = BossBot(e, None, None, every=0)
for i in range(30000):
    god(e)
    if e.r16('phase') == 3 and e.r16('et_hp') > 1: e.w16('et_hp', 1)
    b.tick()
    if e.r16('stage_done') == 1: break
print('fase acabou', e.state('beaten', 'ph_seen', 'fin_unl'))
seen_kid = 0; n = 0
for i in range(9000):
    e.step(A if (i % 40) == 0 else 0)
    if e.r16('kid_mode') == 1 and not seen_kid: seen_kid = 1; print('sequestro comecou em +%d' % i)
    if i % 300 == 0: shot(e, 'fluxo_%s_%05d' % (mode, i))
print(mode, 'fim:', e.state('kid_mode', 'fin_unl', 'beaten', 'ph_seen'), 'viu sequestro', seen_kid)
