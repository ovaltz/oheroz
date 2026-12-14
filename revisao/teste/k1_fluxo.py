"""13: fluxo do fim do Sahur. Parte A: vence o Sahur -> fala depois da queda -> creditos -> casa -> mapa (sem sequestro).
Parte B: com o Sahur vencido, entra na sala NAO ENTRE, ve o porta-retrato -> sequestro -> mensagem do pai -> mapa com a matrix."""
import sys, os
from bot import *
from a1_aura import god
from run_stage import BossBot
OUT = 'shots/k13'
os.makedirs(OUT, exist_ok=True)
e = Emu()
e.load_file('st_k13_boss.bin')
b = BossBot(e, print, OUT, every=0, tag='k')
# luta ate o Sahur ficar com pouca vida na 2a barra
while not (e.r16('et_bar') == 1 and e.r16('et_hp') <= 4):
    god(e); b.tick()
e.save_file('st_k13_sahur_quase.bin')
while e.r16('phase') != 14:
    god(e); b.tick()
t0 = e.frames
print('morreu em', t0)
log = []
for i in range(1200):
    s = e.r16('say_on'); tm = e.r16('timer')
    if i < 80 and i % 6 == 0: e.shot('%s/a_morte_%03d.png' % (OUT, i))
    if s == 1 and not log or (s == 1 and log and log[-1][1] != 1):
        log.append((i, 1, tm)); e.shot('%s/a_fala_%03d.png' % (OUT, i)); print('fala aberta em +%d (timer %d)' % (i, tm))
        e.press(A, 2, 4)
        continue
    if s != 1 and log and log[-1][1] == 1: log.append((i, 0, tm))
    b.tick()
    if e.r16('stage_done') == 1: print('stage_done em +%d' % i); break
# creditos, casa, mapa: fotografa a cada 90 quadros e aperta A de vez em quando
for i in range(0, 4500):
    e.step(A if (i % 40) == 0 else 0)
    if i % 150 == 0: e.shot('%s/b_pos_%05d.png' % (OUT, i))
print('depois: kid_mode', e.r16('kid_mode'), 'fin_unl', e.r16('fin_unl'), 'beaten', e.r16('beaten'))
e.save_file('st_k13_mapa_pos.bin')
