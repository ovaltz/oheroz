"""Aura em luta de chefe (revisao/11): a partir do state do chefe, espera a fala fechar, segura Y parado e tira prints;
depois abre e fecha o menu de pausa com a aura ligada.
uso: python a3_chefe.py st_xxx_boss.bin tag"""
import sys
from bot import *
import a1_aura
from a1_aura import aura_info, god, hold

st, tag = sys.argv[1], sys.argv[2]
OUT = 'shots/aura/depois'


def snap(e, n):
    e.shot('%s/%s_%s.png' % (OUT, tag, n), scale=1)


e = Emu()
e.load_file(st)
for i in range(3000):
    if e.r16('say_on') == 1:
        e.press(A, 2, 6)
        continue
    god(e); e.step(0)
    if i > 200 and e.r16('vbl_on') == 1 and e.r16('phase') == 3:
        break
print('area', e.r16('cur_area'), 'phase', e.r16('phase'), 'stage', e.r16('cur_stage'), 'b96', e.r16('b96'), 'et_hp', e.r16('et_hp'))
hold(e, 20, 0); snap(e, '0_parado')
for k in range(6):
    hold(e, 14, Y)
    snap(e, '1_aura_%d' % k)
    print('  ', aura_info(e), 'p_hurt', e.r16('p_hurt'), 'phase', e.r16('phase'))
e.step(Y | START); e.step(Y | START)
for i in range(40):
    e.step(Y)
snap(e, '2_menu'); print('menu:', aura_info(e))
e.press(B | Y, 2, 2)
for i in range(60):
    e.step(Y)
    if e.r16('vbl_on') == 1:
        break
hold(e, 30, Y)
snap(e, '3_depois_menu'); print('depois do menu:', aura_info(e), 'phase', e.r16('phase'), 'et_hp', e.r16('et_hp'))
hold(e, 40, 0)
snap(e, '4_soltou')
