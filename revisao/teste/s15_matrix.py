"""itens 8-10: chegada na matrix, sombra do 67, pai possuido na mesma sala, Virus 2a derrota."""
from t15 import *
from run_stage import BossBot
import pwgen
c = pwgen.code(0x3F, 0x1F, 0x3F, 0x1F, 0, 1)
e = to_map(c); e.press(A, 2, 150)        # com a fase final liberada o cursor comeca na matrix
log = []
def boxes(tag, n=1):
    global e
    k = 0
    while e.r16('say_on') == 1:
        e.run(20); shot(e, 'mx_%s_%d' % (tag, k)); log.append((tag, e.r16('cur_area'), e.r16('phase'), e.r16('timer'), e.r16('et_hp'))); k += 1; e.press(A, 3, 12)
    return k
for i in range(200):
    if e.r16('say_on') == 1: break
    e.step(0)
print('chegada: area', e.r16('cur_area')); boxes('chegada')
# 67 possuido: pula para o fim da area
e.w16('px', (1536 + 120) << 4)
b = BossBot(e, None, None, every=0)
area0 = e.r16('cur_area'); sh_shot = 0
for i in range(8000):
    god(e)
    if e.r16('say_on') == 1: boxes('a%d_ph%d_t%d' % (e.r16('cur_area'), e.r16('phase'), e.r16('timer'))); continue
    if e.r16('phase') == 3 and e.r16('et_hp') > 1: e.w16('et_bar', 1); e.w16('et_hp', 1)
    if e.r16('phase') == 14 and e.r16('timer') % 30 == 5 and sh_shot < 10: shot(e, 'mx_sombra67_t%03d' % e.r16('timer')); sh_shot += 1
    b.tick()
    if e.r16('cur_area') != area0: break
print('depois do 67: area', e.r16('cur_area'))
# pula para a sala do sequestro (Sahur possuido): escreve a area 30 e vence o chefe dela
e.w16('cur_area', 30)
for i in range(30000):
    god(e)
    if e.r16('say_on') == 1: boxes('a%d_ph%d_t%d' % (e.r16('cur_area'), e.r16('phase'), e.r16('timer'))); continue
    if e.r16('phase') == 3 and e.r16('et_hp') > 1: e.w16('et_bar', 1); e.w16('et_hp', 1)
    b.tick()
    if e.r16('cur_area') == 31 and e.r16('phase') == 3: break
print('sala do Sahur', e.state('cur_area', 'phase'))
e.save_file('st15_mx_sahur.bin')
fr = 0; sw = []
for i in range(30000):
    god(e)
    if e.r16('say_on') == 1: boxes('a%d_ph%d_t%d' % (e.r16('cur_area'), e.r16('phase'), e.r16('timer'))); continue
    if e.r16('phase') == 3 and e.r16('cur_stage') == 7 and e.r16('et_hp') > 1: e.w16('et_bar', 1); e.w16('et_hp', 1)
    ar = e.r16('cur_area'); ph = e.r16('phase')
    if (ph == 14 and e.r16('timer') % 20 == 0) or (ar == 32 and ph == 2 and i % 6 == 0):
        if fr < 30: shot(e, 'mx_pai_%03d_a%d_ph%d' % (fr, ar, ph)); fr += 1
    if ar == 32 and not sw: sw.append((i, e.r16('px') >> 4, e.r16('phase'))); print('trocou para a sala vazia: px', e.r16('px') >> 4, 'phase', ph, 'brilho INIDISP', '-')
    b.tick()
    if ar == 32 and ph == 3: break
print('pai', e.state('cur_area', 'phase', 'et_hp', 'cur_stage'))
e.save_file('st15_mx_pai.bin')
# vence o pai e leva o Virus ate a 2a derrota
vf = 0
for i in range(40000):
    god(e)
    if e.r16('say_on') == 1: boxes('a%d_ph%d_t%d_hp%d' % (e.r16('cur_area'), e.r16('phase'), e.r16('timer'), e.r16('et_hp'))); continue
    if e.r16('phase') == 3 and e.r16('et_hp') > 1: e.w16('et_hp', 1)
    if e.r16('phase') == 14 and e.r16('b96') and vf < 12 and e.r16('timer') % 8 == 0: shot(e, 'mx_virus_t%03d_hp%d' % (e.r16('timer'), e.r16('et_hp'))); vf += 1
    b.tick()
    if e.r16('fin_end') == 1: break
print('fim', e.state('fin_end', 'cur_area'))
for l in log: print(l)
